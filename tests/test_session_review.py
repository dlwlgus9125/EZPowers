import datetime as dt
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "session-review.py"
SECRET = "sk-never-print-this-0123456789abcdef0123456789"

_spec = importlib.util.spec_from_file_location("ezp_session_review", SCRIPT)
review = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(review)


class Machine:
    """A home with host logs, isolated from the real one."""

    def __init__(self) -> None:
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="ezp-session-review-"))
        self.state = self.root / "state" / "session-review.json"
        self.now = dt.datetime.now(dt.timezone.utc)
        self.count = 0

    def env(self) -> dict[str, str]:
        return {
            **os.environ,
            "CLAUDE_CONFIG_DIR": str(self.root / "claude"),
            "CODEX_HOME": str(self.root / "codex"),
            "EZPOWERS_REVIEW_STATE": str(self.state),
        }

    def run(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            env=self.env(), capture_output=True, text=True, encoding="utf-8",
        )

    def answer(self, *arguments: str) -> dict:
        done = self.run(*arguments)
        if done.returncode:
            raise AssertionError(done.stderr)
        return json.loads(done.stdout)

    def stamp(self, minutes: float, days: float = 1) -> str:
        """A log timestamp `minutes` into a session that began `days` ago."""
        moment = self.now - dt.timedelta(days=days) + dt.timedelta(minutes=minutes)
        return moment.strftime("%Y-%m-%dT%H:%M:%S.000Z")

    def write(self, path: str, records: list[dict]) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in records]
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Claude Code records

    def said(self, at: str, text: str) -> dict:
        return {"type": "assistant", "timestamp": at, "message": {"content": [{"type": "text", "text": text}]}}

    def typed(self, at: str, text: str, **extra: object) -> dict:
        self.count += 1
        return {"type": "user", "timestamp": at, "uuid": f"user-{self.count}", "message": {"content": text}, **extra}

    def used(self, at: str, key: str, name: str, **values: object) -> dict:
        block = {"type": "tool_use", "id": key, "name": name, "input": values}
        return {"type": "assistant", "timestamp": at, "cwd": "/work/shop", "message": {"content": [block]}}

    def result(self, at: str, key: str, text: str = "", **extra: object) -> dict:
        block = {"type": "tool_result", "tool_use_id": key, "content": text}
        return {"type": "user", "timestamp": at, "message": {"content": [block]}, **extra}

    def close(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


class SessionReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.machine = Machine()
        self.addCleanup(self.machine.close)

    def claude_session(self, days: float = 1) -> list[dict]:
        m = self.machine
        questions = [
            {"question": "Which store?", "header": "Store",
             "options": [{"label": "SQLite (Recommended)"}, {"label": "Files"}]},
            {"question": "Which name?", "header": "Name", "options": [{"label": "a"}, {"label": "b"}]},
        ]
        return [
            m.typed(m.stamp(0, days), f"Build the shop. The key is {SECRET}"),
            m.used(m.stamp(1, days), "toolu_ask", "AskUserQuestion", questions=questions),
            m.result(m.stamp(3, days), "toolu_ask", toolUseResult={
                "questions": questions, "answers": {"Which store?": "SQLite (Recommended)", "Which name?": "my own"},
            }),
            m.used(m.stamp(4, days), "toolu_edit", "Edit", file_path="a.py"),
            m.result(m.stamp(4, days), "toolu_edit"),
            m.used(m.stamp(5, days), "toolu_test", "Bash", command=f"cd shop && API_KEY={SECRET} timeout 900 npx vitest run a.test.ts 2>&1 | tail -5"),
            m.result(m.stamp(17, days), "toolu_test", SECRET),
            m.used(m.stamp(18, days), "toolu_back", "Bash", command="npm test", run_in_background=True),
            m.result(m.stamp(18, days), "toolu_back"),
            m.said(m.stamp(20, days), "Done.\n\nShall I push it to `origin`?"),
            m.typed(m.stamp(24, days), "응 그렇게 해줘"),
            m.said(m.stamp(30, days), "Which colour do you want?"),
            m.typed(m.stamp(31, days), "Neither, I meant the header"),
            m.said(m.stamp(32, days), "Option 1 or 2?"),
            m.typed(m.stamp(33, days), "2번"),
            m.said(m.stamp(34, days), "All finished."),
            m.typed(m.stamp(35, days), "Thanks"),
            m.said(m.stamp(36, days), "Anything else?"),
            m.typed(m.stamp(37, days), "Agent 0ad45e49-c141-404c-94c9-54dfe19811e3 (review) finished."),
            m.typed(m.stamp(37, days), "<task-notification>done</task-notification>"),
            m.typed(m.stamp(37, days), "meta", isMeta=True),
            {"type": "system", "subtype": "stop_hook_summary", "timestamp": m.stamp(38, days), "toolUseID": "stop-1",
             "hookInfos": [{"command": "bash /home/me/.hooks/slow-check.sh", "durationMs": 1_800_000}]},
            {"type": "attachment", "timestamp": m.stamp(39, days), "attachment": {
                "type": "hook_success", "hookEvent": "PreToolUse", "toolUseID": "toolu_test",
                "command": "node /home/me/rewrite.mjs", "durationMs": 1_800_000}},
        ]

    def test_claude_log_is_counted_once_and_only_inside_the_week(self) -> None:
        m = self.machine
        session = self.claude_session()
        m.write("claude/projects/shop/one.jsonl", session)
        m.write("claude/projects/shop/fork.jsonl", session)
        m.write("claude/projects/shop/old.jsonl", self.claude_session(days=20))
        worker = m.used(m.stamp(6), "toolu_worker", "Bash", command="python -m pytest -q")
        ask = m.used(m.stamp(8), "toolu_worker_ask", "AskUserQuestion", questions=[])
        m.write("claude/projects/shop/one/subagents/agent-1.jsonl", [
            {**worker, "isSidechain": True}, m.result(m.stamp(7), "toolu_worker"),
            {**ask, "isSidechain": True}, m.result(m.stamp(9), "toolu_worker_ask", toolUseResult={"answers": {}}),
        ])

        answer = m.answer("report")

        self.assertTrue(answer["due"])
        numbers = answer["numbers"]
        self.assertEqual(numbers["tool_steps"], 6)
        # one dialog and three replies to a question; notices are not replies
        self.assertEqual(numbers["question_stops"], 4)
        # the dialog and "응" agreed, the free answer did not, "2번" does not tell
        self.assertEqual(numbers["question_stops_agreed_percent"], 67)
        self.assertEqual(numbers["answer_wait_minutes"], 1.5)
        self.assertEqual(numbers["check_hours"], round(13 / 60, 2))
        self.assertEqual(numbers["checks_over_10_minutes"], 1)
        self.assertEqual(numbers["hook_hours"], 1.0)
        details = answer["details"]
        self.assertEqual(
            details["costliest_checks"][0],
            {"check": "vitest run a.test.ts", "project": "shop", "runs": 1, "hours": 0.2},
        )
        self.assertEqual({row["hook"] for row in details["costliest_hooks"]}, {"Stop slow-check.sh", "PreToolUse rewrite.mjs"})
        self.assertEqual(details["topics_answered_as_recommended"], ["Store"])

    def test_codex_log_is_counted_and_a_subagent_is_not_the_user(self) -> None:
        m = self.machine

        def item(minute: float, **values: object) -> dict:
            return {"type": "event_msg", "timestamp": m.stamp(minute), "payload": {"type": "item_completed", "item": values}}

        def message(minute: float, role: str, text: str) -> dict:
            kind = "output_text" if role == "assistant" else "input_text"
            return {"type": "response_item", "timestamp": m.stamp(minute),
                    "payload": {"type": "message", "role": role, "content": [{"type": kind, "text": text}]}}

        arguments = json.dumps({"questions": [{"id": "q", "options": [{"label": "A (Recommended)"}, {"label": "B"}]}]})
        body = [
            message(0, "user", "<environment_context>injected</environment_context>"),
            message(0, "user", f"Fix it. {SECRET}"),
            item(5, type="CommandExecution", id="exec-1", command=["powershell.exe", "-Command", "npm test *> log.txt"],
                 cwd="file:///C:/work/shop", exit_code=0, duration={"secs": 720, "nanos": 0}),
            item(6, type="FileChange", id="exec-2", changes={}),
            {"type": "response_item", "timestamp": m.stamp(7), "payload": {
                "type": "function_call", "name": "request_user_input", "call_id": "call-1", "arguments": arguments}},
            {"type": "response_item", "timestamp": m.stamp(9), "payload": {
                "type": "function_call_output", "call_id": "call-1",
                "output": json.dumps({"answers": {"q": {"answers": ["B"]}}})}},
            message(10, "assistant", "Shall I continue?"),
            message(11, "user", "yes"),
        ]
        top = {"type": "session_meta", "timestamp": m.stamp(0), "payload": {"source": "vscode"}}
        child = {"type": "session_meta", "timestamp": m.stamp(0), "payload": {"source": {"subagent": {}}, "parent_thread_id": "p"}}
        m.write("codex/sessions/2026/01/01/rollout-top.jsonl", [top, *body])
        m.write("codex/sessions/2026/01/01/rollout-child.jsonl", [
            child, message(1, "assistant", "May I?"), message(2, "user", "yes"),
            item(3, type="CommandExecution", id="exec-3", command=["bash", "-c", "pytest -q"], cwd="/work/shop",
                 exit_code=0, duration={"secs": 60, "nanos": 0}),
        ])

        answer = m.answer("report")

        self.assertEqual(answer["numbers"]["tool_steps"], 3)
        self.assertEqual(answer["numbers"]["question_stops"], 2)
        self.assertEqual(answer["numbers"]["question_stops_agreed_percent"], 50)
        self.assertEqual(answer["numbers"]["check_hours"], round(13 / 60, 2))
        self.assertEqual(answer["details"]["costliest_checks"][0]["check"], "npm test")
        self.assertEqual(answer["details"]["costliest_checks"][0]["project"], "shop")

    def test_neither_the_answer_nor_the_state_holds_conversation_text(self) -> None:
        m = self.machine
        m.write("claude/projects/shop/one.jsonl", self.claude_session())

        printed = m.run("report").stdout
        m.answer("record", "--answer", "no", "--change", "Run the full suite once")
        kept = m.state.read_text(encoding="utf-8")

        for text in (printed, kept):
            self.assertNotIn(SECRET, text)
            self.assertNotIn("Build the shop", text)
            self.assertNotIn("Neither, I meant the header", text)
        self.assertNotIn("vitest", kept)
        self.assertNotIn("Store", kept)
        self.assertEqual([path.name for path in m.state.parent.iterdir()], ["session-review.json"])

    def test_a_week_gets_one_report_and_answers_are_remembered(self) -> None:
        m = self.machine
        m.write("claude/projects/shop/one.jsonl", self.claude_session())
        self.assertTrue(m.answer("report")["due"])
        again = m.answer("report")
        self.assertEqual(set(again), {"due", "next_review"})
        self.assertFalse(again["due"])

        m.answer("record", "--answer", "no", "--change", "Ask fewer\nquestions")
        m.answer("record", "--answer", "yes", "--change", "Drop the slow hook", "--metric", "hook_hours")
        forced = m.answer("report", "--force")
        self.assertEqual(forced["declined"], ["Ask fewer questions"])
        self.assertEqual(forced["last_change"]["result"], "too early")

        state = json.loads(m.state.read_text(encoding="utf-8"))
        eight_days = dt.timedelta(days=8)
        state["last_review"] = (m.now - eight_days).isoformat()
        for entry in (*state["reviews"], *state["changes"]):
            entry["date"] = (m.now - eight_days).date().isoformat()
        for hours, expected in ((1.0, "about the same"), (5.0, "better"), (0.5, "worse")):
            state["reviews"][-1]["numbers"]["hook_hours"] = hours
            m.state.write_text(json.dumps(state), encoding="utf-8")
            with self.subTest(expected=expected):
                due = m.answer("report")
                self.assertTrue(due["due"])
                self.assertEqual(due["last_change"]["change"], "Drop the slow hook")
                self.assertEqual(due["last_change"]["result"], expected)
                self.assertEqual(due["previous"]["numbers"]["hook_hours"], hours)

    def test_taking_a_change_back_is_offered_once(self) -> None:
        def state(*changes: tuple[str, bool]) -> dict:
            return {
                "reviews": [{"date": "2026-01-01", "numbers": {"tool_steps": 1000, "hook_hours": 1.0}}],
                "changes": [
                    {"date": "2026-01-02", "answer": answer, "change": f"change {number}", "metric": "hook_hours",
                     **({"takes_back": True} if takes_back else {})}
                    for number, (answer, takes_back) in enumerate(changes)
                ],
            }

        numbers = {"tool_steps": 1000, "hook_hours": 1.0}
        today = dt.date(2026, 2, 1)
        for changes, expected in (
            ((("yes", False),), "change 0"),
            ((("yes", False), ("no", False)), "change 0"),
            ((("yes", False), ("yes", True)), None),
            ((("yes", False), ("no", True)), None),
            ((("yes", False), ("yes", True), ("yes", False)), "change 2"),
        ):
            with self.subTest(changes=changes):
                last = review.last_change(state(*changes), numbers, today)
                self.assertEqual(last and last["change"], expected)
                self.assertEqual(last and last["result"], expected and "about the same")

        m = self.machine
        m.answer("record", "--answer", "yes", "--change", "Drop the hook", "--metric", "hook_hours")
        m.answer("record", "--answer", "yes", "--change", "Bring the hook back", "--takes-back")
        self.assertIsNone(m.answer("report")["last_change"])

    def test_a_damaged_record_is_left_out_and_counted(self) -> None:
        m = self.machine
        self.assertEqual(self.numbers_with([]), (4, 0))
        damaged = [
            {"type": "assistant", "timestamp": m.stamp(40), "message": {"content": ["text"]}},
            {"type": "assistant", "timestamp": m.stamp(40), "message": "text"},
            {"type": "user", "timestamp": "yesterday", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "toolu_open", "content": ""}]}},
            m.used("yesterday", "toolu_open", "Bash", command="npm test"),
            m.result(m.stamp(41), "toolu_open"),
            {"type": "attachment", "timestamp": m.stamp(42), "attachment": {
                "type": "hook_success", "toolUseID": "x", "command": 5, "durationMs": "long"}},
            {"type": "system", "subtype": "stop_hook_summary", "timestamp": m.stamp(42), "hookInfos": [
                "x"], "durationMs": 1},
        ]
        stops, skipped = self.numbers_with(damaged, tail='{"type":"user","timestamp":"2026')
        self.assertEqual(stops, 4)
        self.assertGreaterEqual(skipped, 4)

        m.write("codex/sessions/2026/01/01/rollout-bad.jsonl", [
            ["message"], {"type": "event_msg", "timestamp": m.stamp(1), "payload": "message"},
            {"type": "event_msg", "timestamp": m.stamp(1), "payload": {"type": "item_completed", "item": {
                "type": "CommandExecution", "id": "e", "command": ["bash", "-c", "pytest -q"], "duration": "long"}}},
        ])
        self.assertEqual(m.answer("report", "--force")["details"]["skipped_records"], skipped + 3)

    def numbers_with(self, records: list[dict], tail: str = "") -> tuple[int, int]:
        m = self.machine
        m.write("claude/projects/shop/one.jsonl", [*self.claude_session(), *records])
        if tail:  # the host is writing this line
            with open(m.root / "claude/projects/shop/one.jsonl", "a", encoding="utf-8") as stream:
                stream.write(tail)
        answer = m.answer("report", "--force")
        return answer["numbers"]["question_stops"], answer["details"]["skipped_records"]

    def test_only_an_acceptance_counts_as_agreement(self) -> None:
        for words, expected in (
            ("추천대로", True), ("응 그렇게 해줘", True), ("ok", True), ("yes, go ahead", True),
            ("추천 말고 2번으로", False), ("승인하지 마", False), ("응 근데 푸시는 하지 말아줘", False),
            ("ok but not the recommended one", False), ("Neither", False), ("2번", None),
        ):
            with self.subTest(words=words):
                self.assertEqual(review.agreed(words), expected)

    def test_a_damaged_state_is_reported_and_left_alone(self) -> None:
        m = self.machine
        m.state.parent.mkdir(parents=True)

        def with_part(**part: object) -> str:
            return json.dumps({"schema_version": 1, "last_review": None, "reviews": [], "changes": [], **part})

        for text in (
            "{", '{"schema_version": 2}', "[]",
            with_part(last_review="garbage"),
            with_part(last_review="2026-01-01T00:00:00"),
            with_part(reviews=[{"numbers": {}}]),
            with_part(reviews=[{"date": "2026-01-01", "numbers": {"tool_steps": "many"}}]),
            with_part(changes=[{"date": "2026-01-01", "answer": "maybe", "change": "x", "metric": None}]),
            with_part(changes=[{"date": "2026-01-01", "answer": "yes", "change": "x", "metric": "mood"}]),
        ):
            m.state.write_text(text, encoding="utf-8")
            with self.subTest(text=text), unittest.mock.patch.dict(os.environ, m.env()):
                with self.assertRaisesRegex(review.ReviewError, "move it away to start again"):
                    review.report(True, 7, dt.datetime.now().astimezone())
                self.assertEqual(m.state.read_text(encoding="utf-8"), text)
        done = m.run("report")
        self.assertEqual(done.returncode, 1)
        self.assertIn("move it away to start again", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_a_machine_without_logs_still_answers(self) -> None:
        numbers = self.machine.answer("report")["numbers"]
        self.assertEqual(numbers["tool_steps"], 0)
        self.assertIsNone(numbers["question_stops_agreed_percent"])

    def test_a_failed_reading_does_not_use_up_the_week(self) -> None:
        m = self.machine
        original = review.log_files
        self.addCleanup(setattr, review, "log_files", original)

        def broken(_since: float) -> list:
            raise RuntimeError("disk")

        review.log_files = broken
        saved = {name: os.environ.get(name) for name in ("EZPOWERS_REVIEW_STATE",)}
        os.environ["EZPOWERS_REVIEW_STATE"] = str(m.state)
        try:
            with self.assertRaises(RuntimeError):
                review.report(False, 7, dt.datetime.now().astimezone())
            self.assertIsNone(review.load_state()["last_review"])
        finally:
            for name, value in saved.items():
                os.environ.pop(name, None) if value is None else os.environ.__setitem__(name, value)

    def test_a_check_is_recognised_where_it_runs_not_where_it_is_named(self) -> None:
        for command, label in (
            ("cd app && npx vitest run --maxWorkers=3 2>&1 | tail -3", "vitest run"),
            ("PYTHONUTF8=1 python -X utf8 -m unittest tests.test_a", "unittest tests.test_a"),
            ("python -m unittest discover -s tests", "unittest discover tests"),
            ("npm run typecheck *> a.txt; npm run test:fast 2>&1", "npm run typecheck + npm run test:fast"),
            ("npm --prefix app run test:e2e -- e2e/login.spec.ts", "npm run test:e2e login.spec.ts"),
            ("pytest tests/unit/test_a.py::TestA::test_b -q", "pytest test_a.py"),
            ("node --experimental-vm-modules --test", "node --test"),
            ("npm --silent test", "npm test"),
            ("npm run --silent test:fast", "npm run"),
            ("./gradlew :app:testDebugUnitTest", "gradlew :app:testDebugUnitTest"),
            ("python -m unittest tests.test_a.ApiTests.test_login", "unittest tests.test_a.ApiTests.test_login"),
            ("npx prettier --check .", "prettier --check"),
            ("powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check-repo.ps1", "check-repo.ps1"),
            ("python tools/[a]test.py", "check"),
            ("python .ezpowers/ezpowers.py verify --plan p.md --all", "ezpowers.py verify --all"),
            ("rg vitest package.json", None),
            ("cat vitest.config.ts", None),
            ('git commit -m "test: add pytest case"', None),
            ("ls tests", None),
        ):
            with self.subTest(command=command):
                self.assertEqual(review.check_label(command), label)

    def test_a_huge_command_does_not_stall_the_review(self) -> None:
        m = self.machine
        commands = (
            "pytest tests" + ".test" * 400 + "!", "npm " + "--a b " * 3000, "npx " + "--a=b " * 3000, "x|" * 40_000, "gradlew " + "test" * 30_000,
            "pytest " + "a." * 40_000 + "!", "echo " + "a" * 200_000, "npm test " + '"' * 60_000,
        )
        records = [{"type": "system", "subtype": "stop_hook_summary", "timestamp": m.stamp(1), "toolUseID": "stop-1",
                    "hookInfos": [{"command": "a." * 60_000, "durationMs": 1000}]}]
        for number, command in enumerate(commands):
            records.append(m.used(m.stamp(number), f"toolu_{number}", "Bash", command=command))
            records.append(m.result(m.stamp(number + 1), f"toolu_{number}"))
        m.write("claude/projects/shop/one.jsonl", records)
        done = subprocess.run(
            [sys.executable, str(SCRIPT), "report"], env=m.env(), capture_output=True, text=True, encoding="utf-8", timeout=60,
        )
        self.assertEqual(json.loads(done.stdout)["numbers"]["tool_steps"], len(commands), done.stderr)

    def test_a_label_never_shows_an_option_a_value_or_quoted_text(self) -> None:
        # Shapes that a list of secret-looking words missed are in here too.
        for secret in (
            "hunter2", "aB3.dE6-gH9_jK2", "eyJhbGciOi.J9zdWIi.x_Zk", "123-45-678901", "a/b+c==", "abc/def123", "ab\\cd12",
            "https://hooks.example.com/T0/B1/aB3dE6", "ciB3dE6", "test-aB3dE6", "test.aB3/dE6", SECRET,
        ):
            arguments = (
                f"--token {secret}", f"--key={secret}", f"-p{secret}", f"-p {secret}", f"-u admin:{secret}", f"{secret}",
                f'--header "Authorization: Bearer {secret}"', f"-H 'X-Api: {secret}'", f'--passphrase "two {secret} words"',
                f"--header='Authorization: Basic {secret}'", f"--db postgres://svc:{secret}@db/x", f"--set a.b={secret}",
                f"--base-url=https://admin:{secret}@shop.example", f"-D{secret}=1", f"-- --key {secret}",
            )
            for argument in arguments:
                for tool, label in (
                    ("npx vitest run", "vitest run"), ("python -m pytest", "pytest"), ("npm test", "npm test"),
                    ("node scripts/test-login.mjs", "test-login.mjs"),
                ):
                    with self.subTest(command=f"{tool} {argument}"):
                        self.assertEqual(review.check_label(f"{tool} {argument} a.test.ts"), f"{label} a.test.ts")
                for command, name in (
                    (f"notify {argument}", "Stop notify"), (f"/opt/tools/notify {argument}", "Stop notify"),
                    (f"node /home/me/tell.mjs {argument}", "Stop tell.mjs"),
                    (f"KEY={secret} notify", "Stop"), (f"KEY='{secret}' notify", "Stop"),
                    (f'KEY="a {secret} b" notify', "Stop"), (f"$env:KEY='{secret}'; notify", "Stop"),
                ):
                    with self.subTest(hook=command):
                        self.assertEqual(review.hook_name("Stop", command), name)
            for command, label in (
                (f"mvn -Dkey={secret}build", "mvn"), (f"./gradlew -Pkey={secret}test", "gradlew"),
                (f"npm --token {secret} run test:fast", None), (f"npm --token {secret}", None),
                (f'npm --pass "two {secret} words" test', None), (f"node -r {secret} --test", None),
                (f'npm test --note="run {secret} test/abc x.test.py"', "npm test"),
                (f"KEY={secret} npm test", "npm test"), (f"python -X {secret} -m unittest", "unittest"),
            ):
                with self.subTest(command=command):
                    shown = review.check_label(command)
                    self.assertNotIn(secret, shown or "")
                    if label:
                        self.assertEqual(shown, label)
                    else:  # the option's value may hide the script, never show itself
                        self.assertLessEqual({*(shown or "").split()}, {"npm", "run", "test", "test:fast", "node", "--test"})
        # a quote that is never closed runs to the end of the line
        self.assertEqual(review.check_label(f'npm test "{SECRET} a.test.ts'), "npm test")
        self.assertEqual(review.check_label('npm --pass "please run test-aB3dE6"'), "npm run")
        self.assertEqual(review.hook_name("Stop", "$env:KEY = 'x'; notify"), "Stop")
        self.assertEqual(review.check_label(f"npm --token {SECRET} run test:fast"), "npm run test:fast")


if __name__ == "__main__":
    unittest.main()
