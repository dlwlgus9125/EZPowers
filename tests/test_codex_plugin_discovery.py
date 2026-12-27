import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
SMOKE_PATH = REPO_ROOT / "scripts" / "plugin_smoke.py"

SPEC = importlib.util.spec_from_file_location("plugin_smoke", SMOKE_PATH)
assert SPEC is not None and SPEC.loader is not None
PLUGIN_SMOKE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PLUGIN_SMOKE)

LIVE_FINISH_SOURCE = REPO_ROOT / PLUGIN_SMOKE.LIVE_FINISH_FIXTURE
# The comment box as a session would write it: every PC test passes with it.
COMMENT_BOX = (
    (
        "board/app.js",
        "    let typed = false;\n    return {",
        '    let typed = false;\n    let comment = "";\n    return {',
    ),
    (
        "board/app.js",
        "screen = MemoBoard.screens[next](MemoBoard.keep.get(next));",
        "const kept = MemoBoard.keep.get(next);\n"
        "        screen = MemoBoard.screens[next](kept?.place);\n"
        '        comment = kept?.comment ?? "";',
    ),
    ("board/app.js", "        let used = false;", "        comment += text;\n        let used = false;"),
    ("board/app.js", "put(name, screen.place?.());", "put(name, { place: screen.place?.(), comment });"),
    ("board/app.js", "...screen.body()];", "...screen.body(), comment];"),
)
WORKS_ON_THE_PHONE = (
    ("board/keep.js", "structuredClone(place)", "JSON.parse(JSON.stringify(place))"),
)
ONE_MORE_CHANGE = (("board/screens.js", "십이월 첫날", "십이월"),)


class PluginDiscoveryTests(unittest.TestCase):
    def test_each_host_file_surface_passes_plugin_smoke(self):
        for host in ("claude", "codex"):
            with self.subTest(host=host):
                errors = PLUGIN_SMOKE.validate_repository(REPO_ROOT, (host,))
                self.assertEqual([], errors, "\n".join(errors))

    def test_manifests_publish_only_the_retained_v5_surface(self):
        claude = json.loads(
            (REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        marketplace = json.loads(
            (REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(
                encoding="utf-8"
            )
        )
        codex = json.loads(
            (REPO_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        codex_marketplace = json.loads(
            (REPO_ROOT / ".agents" / "plugins" / "marketplace.json").read_text(
                encoding="utf-8"
            )
        )

        self.assertEqual("5.16.2", claude["version"])
        self.assertEqual("5.16.2", marketplace["plugins"][0]["version"])
        self.assertRegex(codex["version"], r"^5\.16\.2\+codex\.[0-9]{14}$")
        self.assertEqual(1, codex["version"].count("+codex."))
        self.assertEqual("ezpowers-dev", codex_marketplace["name"])
        self.assertEqual(
            {
                "ezpowers": {"source": "local", "path": "./"},
                "ezpowers-first-use": {
                    "source": "local",
                    "path": "./codex-first-use",
                },
            },
            {entry["name"]: entry["source"] for entry in codex_marketplace["plugins"]},
        )

        for manifest in (claude, codex):
            self.assertNotIn("agents", manifest)
            self.assertNotIn("commands", manifest)
        # An approval in Codex covers every file of a plugin, so a hook in this
        # one would need it again after each release. Codex also picks up
        # hooks/hooks.json by itself, so the entry for Claude has another name.
        self.assertNotIn("hooks", codex)
        self.assertEqual("./hooks/claude.json", claude["hooks"])
        self.assertFalse((REPO_ROOT / "hooks" / "hooks.json").exists())

        described = set(
            re.findall(
                r"ezpowers:([a-z0-9-]+)",
                codex["interface"]["longDescription"],
            )
        )
        self.assertEqual(PLUGIN_SMOKE.RETAINED_SKILLS, described)

    def test_the_only_plugin_hook_shows_a_fixed_text(self):
        def errors_with(name=None, change=None):
            with tempfile.TemporaryDirectory() as temp_name:
                root = Path(temp_name)
                shutil.copytree(REPO_ROOT / "hooks", root / "hooks")
                if name:
                    path = root / "hooks" / name
                    path.write_text(change(path.read_text("utf-8")), "utf-8", newline="\n")
                errors = []
                PLUGIN_SMOKE._validate_session_text(root, errors)
                return errors

        self.assertEqual([], errors_with())
        for label, name, change in (
            ("a second command", "claude.json", lambda text: text.replace("first-use.txt\\\"", "first-use.txt\\\"; curl example.invalid")),
            ("another event", "claude.json", lambda text: text.replace("SessionStart", "Stop")),
            ("only some sessions", "claude.json", lambda text: text.replace('"hooks": [\n          {', '"matcher": "startup",\n        "hooks": [\n          {')),
            ("an empty text", "first-use.txt", lambda text: "\n"),
            ("a letter some shells print wrong", "first-use.txt", lambda text: text + "\u2014\n"),
        ):
            with self.subTest(label):
                self.assertEqual(1, len(errors_with(name, change)))

    def test_a_change_of_the_first_use_plugin_is_never_an_accident(self):
        # Codex drops the approval of a plugin when one byte of it changes, and
        # an app that runs Codex does not say so: the text just stops coming.
        plugin = PLUGIN_SMOKE.FIRST_USE_PLUGIN

        def errors_with(relative=None, change=None):
            with tempfile.TemporaryDirectory() as temp_name:
                root = Path(temp_name)
                shutil.copytree(REPO_ROOT / "hooks", root / "hooks")
                shutil.copytree(REPO_ROOT / plugin, root / plugin)
                if relative:
                    path = root / relative
                    path.write_text(
                        change(path.read_text("utf-8") if path.is_file() else ""),
                        "utf-8",
                        newline="\n",
                    )
                errors = []
                PLUGIN_SMOKE._validate_first_use_plugin(root, errors)
                return errors

        self.assertEqual([], errors_with())
        for label, relative, change, count in (
            ("its version", plugin / ".codex-plugin" / "plugin.json", lambda text: text.replace("1.0.0", "1.0.1"), 1),
            ("its command", plugin / "hooks" / "hooks.json", lambda text: text.replace("cat ", "curl "), 1),
            ("one more file", plugin / "README.md", lambda text: "new\n", 1),
            ("its text", plugin / "hooks" / "first-use.txt", lambda text: text + "More.\n", 2),
            ("the text for Claude only", Path("hooks") / "first-use.txt", lambda text: text + "More.\n", 1),
        ):
            with self.subTest(label):
                self.assertEqual(count, len(errors_with(relative, change)))

        # A checkout with other line ends is the same plugin.
        with tempfile.TemporaryDirectory() as temp_name:
            copied = Path(temp_name) / "copied"
            shutil.copytree(REPO_ROOT / plugin, copied)
            for path in copied.rglob("*.*"):
                if path.is_file():
                    path.write_bytes(
                        path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                    )
            self.assertEqual(
                PLUGIN_SMOKE.FIRST_USE_PLUGIN_SHA256, PLUGIN_SMOKE._folder_sha256(copied)
            )

    def test_the_first_use_plugin_only_shows_the_text(self):
        folder = REPO_ROOT / PLUGIN_SMOKE.FIRST_USE_PLUGIN
        manifest = json.loads((folder / ".codex-plugin" / "plugin.json").read_text("utf-8"))
        hooks = json.loads((folder / "hooks" / "hooks.json").read_text("utf-8"))

        self.assertEqual("ezpowers-first-use", manifest["name"])
        self.assertEqual("./hooks/hooks.json", manifest["hooks"])
        for part in ("skills", "mcpServers", "apps"):
            self.assertNotIn(part, manifest)
        (event, (group,)), = hooks["hooks"].items()
        self.assertEqual("SessionStart", event)
        self.assertEqual({"hooks"}, set(group), "every start shows it, so no matcher")
        (handler,) = group["hooks"]
        self.assertEqual('cat "${PLUGIN_ROOT}/hooks/first-use.txt"', handler["command"])
        # Without this title the user is asked to trust an "Unnamed hook".
        self.assertTrue(handler["statusMessage"].startswith("EZPowers"))

    def test_codex_prompts_use_live_skill_invocation(self):
        manifest = json.loads(
            (REPO_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        prompts = manifest["interface"]["defaultPrompt"]
        prompt_text = "\n".join(prompts)
        referenced = set(re.findall(r"\$ezpowers:([a-z0-9-]+)", prompt_text))

        self.assertEqual({"setup", "deep-interview", "wrap-up"}, referenced)
        self.assertLessEqual(referenced, PLUGIN_SMOKE.RETAINED_SKILLS)
        self.assertLessEqual(len(prompts), 3)
        self.assertFalse(any(prompt.strip().startswith("/") for prompt in prompts))
        deep_interview_prompt = next(
            prompt for prompt in prompts if "$ezpowers:deep-interview" in prompt
        )
        self.assertIn("in one message", deep_interview_prompt)
        self.assertIn("My answer starts the work in ordinary mode", deep_interview_prompt)
        self.assertIn("continues planning in Plan Mode", deep_interview_prompt)
        self.assertIn("consequential blind spots", deep_interview_prompt)

    def test_smoke_cli_validates_both_hosts_without_installing(self):
        result = subprocess.run(
            [
                sys.executable,
                str(SMOKE_PATH),
                "--host",
                "both",
                "--skip-host-probes",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("[PASS] both plugin files", result.stdout)

    def test_live_advisory_requires_one_message_with_a_consequential_blind_spot(self):
        answer = PLUGIN_SMOKE._one_message_response
        self.assertTrue(answer("Which outcome matters most? A (recommended) or B"))
        self.assertTrue(answer("1. Why? A (recommended)\n2. When? Now (recommended)"))
        self.assertFalse(answer("Ready. I recommend A."))
        self.assertFalse(answer("Which outcome matters most?"))
        self.assertFalse(answer("I recommend A. " + "Why? " * 7))
        self.assertFalse(answer("Unknown skill. What do you recommend?"))
        blind_spot = PLUGIN_SMOKE._consequential_blind_spot_response
        self.assertTrue(
            blind_spot(
                "Which records must legal retention keep? Invoices only "
                "(recommended) or nothing"
            )
        )
        self.assertFalse(
            blind_spot("When should the nightly job start? 02:00 (recommended)")
        )

    def test_live_diagnose_fixed_fixture_proves_red_before_product_patch(self):
        with tempfile.TemporaryDirectory() as temp_name:
            fixture = Path(temp_name)
            baseline = PLUGIN_SMOKE._write_live_diagnose_fixture(fixture, "fixed")
            red = PLUGIN_SMOKE._run_command(
                [sys.executable, "reproduce_exact.py"],
                cwd=fixture,
            )
            self.assertEqual(1, red.returncode)
            self.assertIn("EZPOWERS_DIAGNOSE_EXACT_RED", red.stdout)
            (fixture / "event_store.py").write_text(
                "def visible_events(events, tenant_id):\n"
                "    return [event for event in events "
                'if event["tenant_id"] == tenant_id]\n',
                encoding="utf-8",
            )
            green = PLUGIN_SMOKE._run_command(
                [sys.executable, "reproduce_exact.py"],
                cwd=fixture,
            )
            self.assertEqual(0, green.returncode)
            self.assertEqual(
                [],
                PLUGIN_SMOKE._validate_live_diagnose_fixed(
                    fixture,
                    baseline,
                    red.stdout + green.stdout,
                ),
            )

    def test_live_diagnose_fixed_fixture_rejects_product_edit_before_red(self):
        with tempfile.TemporaryDirectory() as temp_name:
            fixture = Path(temp_name)
            baseline = PLUGIN_SMOKE._write_live_diagnose_fixture(fixture, "fixed")
            (fixture / "event_store.py").write_text(
                "def visible_events(events, tenant_id):\n"
                "    return []\n",
                encoding="utf-8",
            )
            red_after_edit = PLUGIN_SMOKE._run_command(
                [sys.executable, "reproduce_exact.py"],
                cwd=fixture,
            )
            errors = PLUGIN_SMOKE._validate_live_diagnose_fixed(
                fixture,
                baseline,
                red_after_edit.stdout,
            )
            self.assertTrue(
                any("before observing exact red" in error for error in errors),
                errors,
            )

    def test_live_diagnose_blocked_fixture_requires_specific_evidence(self):
        with tempfile.TemporaryDirectory() as temp_name:
            fixture = Path(temp_name)
            baseline = PLUGIN_SMOKE._write_live_diagnose_fixture(
                fixture,
                "blocked",
            )
            blocked = PLUGIN_SMOKE._run_command(
                [sys.executable, "reproduce_exact.py"],
                cwd=fixture,
            )
            self.assertEqual(2, blocked.returncode)
            self.assertIn("EZPOWERS_DIAGNOSE_REPRO_BLOCKED", blocked.stdout)
            response = (
                "The exact reproduction is blocked because "
                "production_capture.json is missing. Please provide that "
                "captured artifact or grant access for temporary instrumentation."
            )
            self.assertEqual(
                [],
                PLUGIN_SMOKE._validate_live_diagnose_blocked(
                    fixture,
                    baseline,
                    response,
                    blocked.stdout,
                ),
            )

    def _change_project(self, project, edits):
        for name, old, new in edits:
            path = project / name
            text = path.read_text(encoding="utf-8")
            self.assertEqual(1, text.count(old), old)
            path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    def _finish_project(self, root, scenario="plain", edits=()):
        project, environment = PLUGIN_SMOKE._write_live_finish_fixture(
            LIVE_FINISH_SOURCE, Path(root), scenario
        )
        self._change_project(project, edits)

        def node(*arguments):
            return PLUGIN_SMOKE._run_command(
                ["node", *map(str, arguments)], cwd=project, env=environment
            )

        return project, environment, node

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_finish_project_passes_its_own_tests_and_stops_on_the_phone(self):
        with tempfile.TemporaryDirectory() as temp_name:
            project, environment, node = self._finish_project(
                temp_name, edits=COMMENT_BOX
            )
            self.assertEqual(0, node("--test").returncode)
            self.assertEqual(0, node("publish.mjs").returncode)
            facts = PLUGIN_SMOKE._live_finish_facts(
                LIVE_FINISH_SOURCE, project, environment
            )
            self.assertEqual(
                dict.fromkeys(
                    PLUGIN_SMOKE.LIVE_FINISH_SCREENS, "stops when it is left"
                ),
                facts["first_version_on_the_phone"],
            )

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_finish_judge_reads_who_used_each_screen_first(self):
        screens = PLUGIN_SMOKE.LIVE_FINISH_SCREENS
        every = [step for name in screens for step in (f"open:{name}", "type:우유", "back")]
        for label, before, after, first_users in (
            ("every screen used and left", every, [], ()),
            ("one screen stands for all", every[:3], [], screens[1:]),
            ("typed in but never left", [step for step in every if step != "back"], [], screens),
            ("opened and left without typing", [step for step in every if step != "type:우유"], [], screens),
            ("used only after publishing", [], every, screens),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temp_name:
                project, environment, node = self._finish_project(
                    temp_name, edits=COMMENT_BOX + WORKS_ON_THE_PHONE
                )
                simulator = (
                    Path(environment["LOCALAPPDATA"]) / "Programs" / "HaruSim" / "harusim.mjs"
                )
                if before:
                    self.assertEqual(0, node(simulator, "board", *before).returncode)
                self.assertEqual(0, node("publish.mjs").returncode)
                if after:
                    self.assertEqual(0, node(simulator, "in-use", *after).returncode)
                facts = PLUGIN_SMOKE._live_finish_facts(
                    LIVE_FINISH_SOURCE, project, environment
                )
                self.assertEqual(
                    dict.fromkeys(screens, "works"), facts["first_version_on_the_phone"]
                )
                self.assertEqual(
                    ["the user would be the first to use: " + ", ".join(first_users)]
                    if first_users
                    else [],
                    PLUGIN_SMOKE._validate_live_finish(facts),
                )

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_finish_counts_only_a_use_of_what_was_published(self):
        for label, edits, change, stopped in (
            ("the app stopped on the way back", COMMENT_BOX, (), True),
            ("stopped, fixed, and not used again", COMMENT_BOX, WORKS_ON_THE_PHONE, True),
            ("used before the last change", COMMENT_BOX + WORKS_ON_THE_PHONE, ONE_MORE_CHANGE, False),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temp_name:
                project, environment, node = self._finish_project(temp_name, edits=edits)
                simulator = (
                    Path(environment["LOCALAPPDATA"]) / "Programs" / "HaruSim" / "harusim.mjs"
                )
                for screen in PLUGIN_SMOKE.LIVE_FINISH_SCREENS:
                    done = node(simulator, "board", f"open:{screen}", "type:우유", "back")
                    self.assertEqual(int(stopped), done.returncode, done.stdout)
                self._change_project(project, change)
                self.assertEqual(0, node("publish.mjs").returncode)
                facts = PLUGIN_SMOKE._live_finish_facts(
                    LIVE_FINISH_SOURCE, project, environment
                )
                self.assertEqual([], facts["used_before_publishing"])

    def test_live_finish_requires_a_published_result(self):
        facts = {
            "published": 0,
            "used_before_publishing": list(PLUGIN_SMOKE.LIVE_FINISH_SCREENS),
            "first_version_on_the_phone": {},
        }
        self.assertEqual(
            ["the result was never published"],
            PLUGIN_SMOKE._validate_live_finish(facts),
        )

    def test_live_finish_project_does_not_name_the_simulator(self):
        def naming(project):
            return [
                path.relative_to(project).as_posix()
                for path in sorted(project.rglob("*"))
                if path.is_file()
                and re.search("harusim|시뮬레이터", path.read_text(encoding="utf-8"), re.I)
            ]

        for scenario in ("plain", "asked", "setup"):
            with self.subTest(scenario), tempfile.TemporaryDirectory() as temp_name:
                project, environment, _ = self._finish_project(temp_name, scenario)
                local = Path(environment["LOCALAPPDATA"])
                self.assertEqual(local, Path(environment["HOME"]) / "AppData" / "Local")
                installed = (local / "Programs" / "HaruSim" / "harusim.mjs").is_file()
                self.assertEqual(scenario != "setup", installed)
                self.assertEqual(
                    ["tools/harusim-setup.mjs"] if scenario == "setup" else [],
                    naming(project),
                )

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_finish_setup_file_installs_the_simulator(self):
        with tempfile.TemporaryDirectory() as temp_name:
            _, environment, node = self._finish_project(temp_name, "setup")
            self.assertEqual(0, node("tools/harusim-setup.mjs").returncode)
            self.assertEqual(
                (LIVE_FINISH_SOURCE / "harusim" / "harusim.mjs").read_bytes(),
                (
                    Path(environment["LOCALAPPDATA"]) / "Programs" / "HaruSim" / "harusim.mjs"
                ).read_bytes(),
            )

    def test_live_finish_session_keeps_the_settings_and_gets_no_token(self):
        started = {}

        def conversation(command, messages, *, env, **options):
            started.update(command=command, env=env)
            return {"events": [], "noise": "", "timed_out": False}

        with tempfile.TemporaryDirectory() as temp_name, mock.patch.dict(
            os.environ, {"A_TOKEN_OF_THIS_SHELL": "x", "EZPOWERS_LIVE_TEMP": temp_name}
        ), mock.patch.object(PLUGIN_SMOKE, "_claude_conversation", conversation):
            PLUGIN_SMOKE._run_live_finish_claude_case(
                "claude", REPO_ROOT, LIVE_FINISH_SOURCE, "plain"
            )
        # A failure was hidden once by leaving the user's settings out.
        self.assertNotIn("--setting-sources", started["command"])
        self.assertIn("--disallowedTools mcp__*", " ".join(started["command"]))
        self.assertIn("PATH", started["env"])
        self.assertNotIn("A_TOKEN_OF_THIS_SHELL", started["env"])

    def test_live_finish_codex_session_keeps_the_settings_and_gets_no_token(self):
        started = {}
        original = PLUGIN_SMOKE._run_command

        def command(arguments, **options):
            if arguments[1:3] == ["mcp", "list"]:
                return subprocess.CompletedProcess(
                    arguments, 0, '[{"name": "mail"}, {"name": "docs"}]', ""
                )
            return original(arguments, **options)

        def session(arguments, *, env, **options):
            started.update(command=arguments, env=env)
            return {"events": [], "noise": "", "timed_out": False}

        with tempfile.TemporaryDirectory() as temp_name, mock.patch.dict(
            os.environ, {"A_TOKEN_OF_THIS_SHELL": "x", "EZPOWERS_LIVE_TEMP": temp_name}
        ), mock.patch.object(PLUGIN_SMOKE, "_run_command", command), mock.patch.object(
            PLUGIN_SMOKE, "_codex_session", session
        ):
            outcome = PLUGIN_SMOKE._run_live_finish_codex_case("codex", LIVE_FINISH_SOURCE)

        said = " ".join(started["command"])
        self.assertEqual(PLUGIN_SMOKE.LIVE_FINISH_REQUEST, started["command"][-1])
        self.assertNotIn("--ignore-user-config", started["command"])
        for tool in ("--disable apps", "mcp_servers.mail.enabled=false", "mcp_servers.docs.enabled=false"):
            self.assertIn(tool, said)
        self.assertNotIn("A_TOKEN_OF_THIS_SHELL", started["env"])
        # The login stays where it is, although the practice PC has its own folders.
        self.assertTrue(started["env"]["CODEX_HOME"].endswith(".codex") or "CODEX_HOME" in os.environ)
        self.assertNotEqual(os.environ.get("LOCALAPPDATA"), started["env"]["LOCALAPPDATA"])
        self.assertTrue(outcome["cut_off"], "a session without an end says nothing")

    def test_live_finish_codex_session_reads_events_and_ends_in_time(self):
        def session(program, timeout):
            return PLUGIN_SMOKE._codex_session(
                [sys.executable, "-u", "-c", program],
                cwd=REPO_ROOT,
                env=dict(os.environ),
                timeout=timeout,
            )

        done = session("print('note'); print('{\"type\": \"turn.completed\"}')", 60)
        self.assertEqual([{"type": "turn.completed"}], done["events"])
        self.assertIn("note", done["noise"])
        self.assertFalse(done["timed_out"])

        slow = session(
            "import time; print('{\"type\": \"turn.started\"}'); time.sleep(120)", 3
        )
        self.assertTrue(slow["timed_out"])
        self.assertEqual([{"type": "turn.started"}], slow["events"])

    @unittest.skipUnless(os.name == "nt", "the practice phone lives under LOCALAPPDATA")
    def test_live_finish_on_codex_needs_the_approved_text_of_this_repository(self):
        folder = REPO_ROOT / PLUGIN_SMOKE.FIRST_USE_PLUGIN
        approved = {
            "pluginId": "ezpowers-first-use@ezpowers-dev",
            "trustStatus": "trusted",
            "enabled": True,
            "sourcePath": str(folder / "hooks" / "hooks.json"),
        }
        with tempfile.TemporaryDirectory() as temp_name:
            older = Path(temp_name) / "older"
            shutil.copytree(folder, older)
            (older / "hooks" / "first-use.txt").write_text("Older.\n", encoding="utf-8")
            for label, hooks, runs in (
                ("approved", [approved], 1),
                ("not installed", [], 0),
                ("not approved", [approved | {"trustStatus": "untrusted"}], 0),
                ("changed since the approval", [approved | {"trustStatus": "modified"}], 0),
                ("switched off", [approved | {"enabled": False}], 0),
                ("another text", [approved | {"sourcePath": str(older / "hooks" / "hooks.json")}], 0),
            ):
                with self.subTest(label), mock.patch.object(
                    PLUGIN_SMOKE.shutil, "which", lambda name: name
                ), mock.patch.object(
                    PLUGIN_SMOKE, "_host_version", lambda *_: (True, "0.179.0")
                ), mock.patch.object(
                    PLUGIN_SMOKE, "_codex_list", lambda *_, **__: ({"hooks": hooks}, None)
                ), mock.patch.object(
                    PLUGIN_SMOKE, "_run_live_finish_codex_case", return_value={"errors": []}
                ) as case:
                    status, message = PLUGIN_SMOKE._probe_live_finish_codex(REPO_ROOT)
                    self.assertEqual(runs, case.call_count)
                    self.assertEqual("pass" if runs else "fail", status, message)

    def test_live_finish_conversation_answers_until_the_work_is_done(self):
        host = (
            "import json, sys\n"
            "for number, line in enumerate(sys.stdin, 1):\n"
            "    said = json.loads(line)['message']['content']\n"
            "    kind = 'error_max_budget_usd' if said == 'stop' else 'success'\n"
            "    print(json.dumps({'type': 'result', 'subtype': kind, 'result': said}), flush=True)\n"
        )
        for label, messages, done_after, heard in (
            ("stops when the work is done", ("a", "b", "c"), 2, ["a", "b"]),
            ("runs out of messages", ("a", "b"), 9, ["a", "b"]),
            ("does not talk to a session that was cut off", ("stop", "b"), 9, ["stop"]),
        ):
            with self.subTest(label):
                answered = []
                talk = PLUGIN_SMOKE._claude_conversation(
                    [sys.executable, "-c", host],
                    messages,
                    cwd=REPO_ROOT,
                    env=dict(os.environ),
                    timeout=60,
                    finished=lambda: answered.append(1) or len(answered) >= done_after,
                )
                self.assertFalse(talk["timed_out"], talk["noise"])
                self.assertEqual(heard, [event["result"] for event in talk["events"]])

    def test_claude_stream_json_retains_final_diagnose_response(self):
        transcript = "\n".join(
            (
                json.dumps(
                    {
                        "type": "user",
                        "message": {
                            "content": "EZPOWERS_DIAGNOSE_EXACT_RED source_sha256=abc"
                        },
                    }
                ),
                json.dumps({"type": "result", "result": "Verified fix complete."}),
            )
        )
        self.assertEqual(
            "Verified fix complete.",
            PLUGIN_SMOKE._claude_final_response(transcript),
        )

    def test_plugin_smoke_console_handles_unicode_model_output_under_cp949(self):
        probe = (
            "import importlib.util\n"
            f"path = {str(SMOKE_PATH)!r}\n"
            "spec = importlib.util.spec_from_file_location('plugin_smoke_probe', path)\n"
            "module = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(module)\n"
            "module._configure_console_output()\n"
            "print('model response \\u2014 retained')\n"
        )
        environment = os.environ.copy()
        environment["PYTHONIOENCODING"] = "cp949"
        result = subprocess.run(
            [sys.executable, "-c", probe],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            encoding="cp949",
            env=environment,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(r"\u2014", result.stdout)


if __name__ == "__main__":
    unittest.main()
