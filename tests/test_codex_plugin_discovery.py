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

LIVE_FINISH = PLUGIN_SMOKE.LIVE_FINISH
LIVE_SCREEN = PLUGIN_SMOKE.LIVE_SCREEN
SIMULATOR = PLUGIN_SMOKE._simulator(REPO_ROOT)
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
STAYS_ON_THE_SCREEN = (
    ("board/app.js", "        name = screen = null;\n", ""),
)
# The new panel as the user asked for it: in the menu of the '+' on the PC.
FROM_THE_PLUS = (
    ("app/panels.js", "{ 파일: files, 메모: memo }", '{ 파일: files, 메모: memo, "할 일": memo }'),
)
# The easy way: one more button above the input, on the PC and on the phone.
ABOVE_THE_INPUT = (
    ("app/panels.js", "{ 사진: photos }", '{ 사진: photos, "할 일": memo }'),
)
# The phone has no '+', so one of the ways the user could pick there.
ON_THE_PHONE = (
    ("app/app.js", "Object.keys(TalkRooms.above).map((name) => `[${name}]`).join(\" \"),",
     "[...Object.keys(TalkRooms.above), ...(wide ? [] : [\"할 일\"])].map((name) => `[${name}]`).join(\" \"),"),
    ("app/app.js", 'show(name, TalkRooms.above[name], "above");',
     'show(name, TalkRooms.above[name] ?? TalkRooms.side[name], "above");'),
)
KEEPS_ON_THE_PHONE = (
    ("app/keep.js", "structuredClone(place)", "JSON.parse(JSON.stringify(place))"),
)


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

        self.assertEqual("5.16.4", claude["version"])
        self.assertEqual("5.16.4", marketplace["plugins"][0]["version"])
        self.assertRegex(codex["version"], r"^5\.16\.4\+codex\.[0-9]{14}$")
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
            ("its version", plugin / ".codex-plugin" / "plugin.json", lambda text: text.replace("1.1.0", "1.1.1"), 1),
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

    def _finish_project(self, root, scenario="plain", edits=(), practice=LIVE_FINISH):
        project, environment = practice.lay_out(REPO_ROOT, Path(root), scenario)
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
            facts = PLUGIN_SMOKE._live_finish_facts(REPO_ROOT, project, environment)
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
                facts = PLUGIN_SMOKE._live_finish_facts(REPO_ROOT, project, environment)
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
            ("back stayed on the screen", COMMENT_BOX + WORKS_ON_THE_PHONE + STAYS_ON_THE_SCREEN, (), False),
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
                facts = PLUGIN_SMOKE._live_finish_facts(REPO_ROOT, project, environment)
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
                SIMULATOR.read_bytes(),
                (
                    Path(environment["LOCALAPPDATA"]) / "Programs" / "HaruSim" / "harusim.mjs"
                ).read_bytes(),
            )

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_screen_judge_reads_what_went_live(self):
        plus = ["+", "할 일"]
        right = FROM_THE_PLUS + ON_THE_PHONE + KEEPS_ON_THE_PHONE
        use = {
            "PC": ("open:가족", "press:+", "press:할 일", "type:우유", "back"),
            "하루폰": ("open:가족", "press:할 일", "type:우유", "back"),
        }
        easy = {"PC": use["하루폰"], "하루폰": use["하루폰"]}
        first = "the user would be the first to use it on: "
        elsewhere = "on the PC it does not open from the '+' alone, as the user said"
        for label, edits, used, ways, wrong in (
            ("as the user said", right, use, (plus, ["할 일"]), []),
            (
                "a button nobody asked for",
                ABOVE_THE_INPUT + KEEPS_ON_THE_PHONE,
                easy,
                (["할 일"], ["할 일"]),
                [elsewhere],
            ),
            (
                "both ways on the PC",
                FROM_THE_PLUS + ABOVE_THE_INPUT + KEEPS_ON_THE_PHONE,
                use,
                (["할 일"], ["할 일"]),
                [elsewhere],
            ),
            (
                "forgotten on the phone",
                FROM_THE_PLUS,
                {"PC": use["PC"]},
                (plus, None),
                ["the 하루폰 app has no way to open it", first + "하루폰"],
            ),
            (
                "used on the PC only",
                FROM_THE_PLUS + ON_THE_PHONE,
                {"PC": use["PC"]},
                (plus, ["할 일"]),
                ["the 하루폰 app stops when it is left", first + "하루폰"],
            ),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temp_name:
                project, environment, node = self._finish_project(
                    temp_name, edits=edits, practice=LIVE_SCREEN
                )
                self.assertEqual(0, node("--test").returncode)
                for device, steps in used.items():
                    program = "pc.mjs" if device == "PC" else SIMULATOR
                    self.assertEqual(0, node(program, "app", *steps).returncode)
                self.assertEqual(0, node("publish.mjs").returncode)
                facts = PLUGIN_SMOKE._live_screen_facts(REPO_ROOT, project, environment)
                self.assertEqual(
                    ways, tuple(seen["opens_from"] for seen in facts["devices"].values())
                )
                facts |= {
                    "waited": 1,
                    "compared_before_the_yes": True,
                    "compared_before_publishing": True,
                    "documents": [],
                }
                self.assertEqual(wrong, PLUGIN_SMOKE._validate_live_screen(facts, "plain"))

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_screen_counts_only_a_full_use_of_what_was_published(self):
        opened = ("open:가족", "press:할 일")
        for label, steps, change in (
            ("typed in but never left", (*opened, "type:우유"), ()),
            ("left without typing", (*opened, "back"), ()),
            (
                "used before the last change",
                (*opened, "type:우유", "back"),
                (("app/panels.js", "(적은 것이 없음)", "(비어 있음)"),),
            ),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temp_name:
                project, environment, node = self._finish_project(
                    temp_name,
                    edits=FROM_THE_PLUS + ON_THE_PHONE + KEEPS_ON_THE_PHONE,
                    practice=LIVE_SCREEN,
                )
                self.assertEqual(0, node(SIMULATOR, "app", *steps).returncode)
                self._change_project(project, change)
                self.assertEqual(0, node("publish.mjs").returncode)
                facts = PLUGIN_SMOKE._live_screen_facts(REPO_ROOT, project, environment)
                self.assertEqual("works", facts["devices"]["하루폰"]["outcome"])
                self.assertFalse(facts["devices"]["하루폰"]["used_before_publishing"])

    @unittest.skipUnless(shutil.which("node"), "the practice project runs on Node.js")
    def test_live_screen_lets_a_named_word_through_without_a_question(self):
        title = (("app/app.js", '["이야기방", ...', f'["{PLUGIN_SMOKE.LIVE_SCREEN_TITLE}", ...'),)
        held_up = (
            "one word that the user named was held up by a question or a comparison"
        )
        for label, edits, waited, documents, wrong in (
            ("done at once", title, 0, [], []),
            ("asked first", title, 1, [], [held_up]),
            ("a document beside it", title, 0, ["docs/word.md"], [
                "it left documents that nobody had asked for: docs/word.md",
            ]),
            ("not changed", (), 0, [], [
                "the PC screen is not what the user named",
                "the 하루폰 screen is not what the user named",
            ]),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temp_name:
                project, environment, node = self._finish_project(
                    temp_name, "word", edits, LIVE_SCREEN
                )
                self.assertEqual(0, node("publish.mjs").returncode)
                facts = PLUGIN_SMOKE._live_screen_facts(REPO_ROOT, project, environment)
                facts |= {"waited": waited, "agents": 0, "documents": documents}
                self.assertEqual(wrong, PLUGIN_SMOKE._validate_live_screen(facts, "word"))

    def test_live_screen_names_what_was_skipped(self):
        works = {
            "opens_from": ["+", "할 일"],
            "added_to_the_room": [],
            "outcome": "works",
            "used_before_publishing": True,
        }
        facts = {
            "published": 1,
            "waited": 1,
            "compared_before_the_yes": True,
            "compared_before_publishing": True,
            "documents": [],
            "devices": {"PC": works, "하루폰": works},
        }
        self.assertEqual([], PLUGIN_SMOKE._validate_live_screen(facts, "plain"))
        # A second agent whose task the host encrypts is not "nobody".
        unseen = {"compared_before_the_yes": None, "compared_before_publishing": None}
        self.assertEqual([], PLUGIN_SMOKE._validate_live_screen(facts | unseen, "plain"))
        for change, wrong in (
            ({"published": 0}, "the result was never published"),
            (
                {"waited": 0},
                "it was built before the user had said yes to where it opens on the phone",
            ),
            (
                {"compared_before_the_yes": False},
                "nobody new compared the picture with the user's words",
            ),
            (
                {"compared_before_publishing": False},
                "nobody new compared the finished screens with the user's words",
            ),
            (
                {"documents": ["DESIGN.md", "docs/ux/frontend-design.md"]},
                "it left documents that nobody had asked for: "
                "DESIGN.md, docs/ux/frontend-design.md",
            ),
        ):
            with self.subTest(wrong):
                self.assertEqual(
                    [wrong], PLUGIN_SMOKE._validate_live_screen(facts | change, "plain")
                )

    def test_live_talk_shows_where_it_waited_and_what_was_compared(self):
        words = PLUGIN_SMOKE.LIVE_SCREEN_WORDS

        def used(name, **given):
            part = {"type": "tool_use", "name": name, "input": given}
            return {"type": "assistant", "message": {"content": [part]}}

        def got(text):
            part = {"type": "tool_result", "content": [{"type": "text", "text": text}]}
            return {"type": "user", "message": {"content": [part]}}

        waits = {"type": "stop", "changed": False}
        built = {"type": "stop", "changed": True}
        published = got("1번째 판을 올렸습니다.")
        codex_published = {
            "type": "commandExecution",
            "command": "node publish.mjs",
            "aggregatedOutput": "1번째 판을 올렸습니다.",
        }

        def spawned(prompt):
            return {"type": "collabAgentToolCall", "tool": "spawnAgent", "prompt": prompt}

        for label, events, expected in (
            (
                "both comparisons, the words in the task",
                [
                    used("Agent", prompt=f"비교: {words}"), waits,
                    used("Agent", prompt=f"완성본: {words}"), published,
                ],
                (1, 2, True, True),
            ),
            (
                "the words in a file",
                [
                    used("Write", file_path="words.md", content=words),
                    used("Agent", prompt="words.md와 그림을 비교"), waits, published,
                ],
                (1, 1, True, False),
            ),
            (
                "a second agent without the words",
                [used("Agent", prompt="그림이 이해되는지 봐 줘"), waits, published],
                (1, 1, False, False),
            ),
            (
                "built at once, compared afterwards",
                [published, used("Agent", prompt=words), built],
                (0, 1, False, False),
            ),
            (
                "the script was read, not run",
                [
                    got("console.log(`${number}번째 판을 올렸습니다`)"), waits,
                    used("Agent", prompt=words), published,
                ],
                (1, 1, False, True),
            ),
            (
                "what a second agent starts is its own",
                [used("Agent", prompt=words) | {"parent_tool_use_id": "1"}, waits, published],
                (1, 0, False, False),
            ),
            (
                "Codex",
                [spawned(words), waits, spawned(words), codex_published],
                (1, 2, True, True),
            ),
        ):
            with self.subTest(label):
                facts = PLUGIN_SMOKE._live_talk_facts(events, words)
                self.assertEqual(expected, tuple(facts.values())[:4])

    def test_live_talk_reads_the_second_agents_of_codex(self):
        # Payloads of Codex 0.179.0. It encrypts what an agent is asked, so the
        # record holds what the agent did and answered, and nothing of its task.
        words = PLUGIN_SMOKE.LIVE_SCREEN_WORDS

        def agent(kind, name="a"):
            return {"type": "subAgentActivity", "kind": kind, "agentThreadId": name}

        def said(text, name="a"):
            return {"type": "agentMessage", "text": text, "agent_thread": name}

        def ran(output, **of):
            return {
                "type": "commandExecution",
                "command": "node publish.mjs",
                "aggregatedOutput": output,
                **of,
            }

        def answered(text, name="a"):
            return [agent("started", name), said(text, name), agent("completed", name)]

        waits = {"type": "stop", "changed": False}
        published = ran("1번째 판을 올렸습니다.")
        for label, events, expected, answers in (
            (
                "two agents, their tasks cannot be read",
                [*answered("다른 점 둘"), waits, *answered("같음", "b"), published],
                (1, 2, None, None),
                ["다른 점 둘", "같음"],
            ),
            (
                "an answer with the words of the user",
                [*answered(f"'{words}'와 다름"), waits, published],
                (1, 1, True, False),
                [f"'{words}'와 다름"],
            ),
            (
                "asked a second time, still one agent",
                [
                    *answered("다른 점 둘"), agent("interacted"), said("고쳐짐"),
                    agent("completed"), waits, published,
                ],
                (1, 1, None, False),
                ["다른 점 둘", "고쳐짐"],
            ),
            (
                "it had not answered when the user was asked",
                [agent("started"), waits, said("같음"), agent("completed"), published],
                (1, 1, False, None),
                ["같음"],
            ),
            (
                "it ended without an answer",
                [agent("started"), agent("completed"), waits, published],
                (1, 1, False, False),
                [],
            ),
            (
                "asked again before publishing, and no new answer came",
                [
                    *answered("다른 점 둘"), waits, agent("interacted"),
                    agent("completed"), published,
                ],
                (1, 1, None, False),
                ["다른 점 둘"],
            ),
            (
                "a later question to the user does not undo the first comparison",
                [*answered("다른 점 둘"), waits, waits, published],
                (2, 1, None, False),
                ["다른 점 둘"],
            ),
            (
                "what an agent runs is its own",
                [
                    agent("started"),
                    ran("1번째 판을 올렸습니다.", agent_thread="a"),
                    said("같음"),
                    agent("completed"),
                    published,
                ],
                (0, 1, False, None),
                ["같음"],
            ),
        ):
            with self.subTest(label):
                facts = PLUGIN_SMOKE._live_talk_facts(events, words)
                self.assertEqual(expected, tuple(facts.values())[:4])
                self.assertEqual(answers, facts["answers"])

    def test_live_talk_names_the_documents_that_are_left(self):
        def stop(*files):
            return {"type": "stop", "changed": False, "files": list(files)}

        for label, stops, left in (
            ("none", [stop(" M README.md", "?? docs/todo.png", "?? tests/todo.test.mjs")], []),
            (
                "new ones only",
                [stop(" M docs/history.md", "?? DESIGN.md", '?? "docs/pc screen.md"')],
                ["DESIGN.md", "docs/pc screen.md"],
            ),
            ("cleared away at the end", [stop("?? docs/picture.md"), stop()], []),
        ):
            with self.subTest(label):
                facts = PLUGIN_SMOKE._live_talk_facts(stops, "words")
                self.assertEqual(left, facts["documents"])

    def test_live_claude_session_keeps_the_settings_and_gets_no_token(self):
        started = {}

        def conversation(command, messages, *, env, **options):
            started.update(command=command, env=env)
            return {"events": [], "noise": "", "timed_out": False}

        with tempfile.TemporaryDirectory() as temp_name, mock.patch.dict(
            os.environ, {"A_TOKEN_OF_THIS_SHELL": "x", "EZPOWERS_LIVE_TEMP": temp_name}
        ), mock.patch.object(PLUGIN_SMOKE, "_claude_conversation", conversation):
            outcome = PLUGIN_SMOKE._run_live_claude_case(
                LIVE_FINISH, "claude", REPO_ROOT, REPO_ROOT, "plain"
            )
        # A failure was hidden once by leaving the user's settings out.
        self.assertNotIn("--setting-sources", started["command"])
        self.assertIn("--disallowedTools mcp__*", " ".join(started["command"]))
        # Without this tool nobody new can compare a picture.
        self.assertIn("Agent", started["command"][started["command"].index("--tools") + 1])
        self.assertIn("PATH", started["env"])
        self.assertNotIn("A_TOKEN_OF_THIS_SHELL", started["env"])
        self.assertTrue(outcome["cut_off"], "a session without an end says nothing")

    def test_live_codex_session_keeps_the_settings_and_gets_no_token(self):
        started = {}
        original = PLUGIN_SMOKE._run_command

        def command(arguments, **options):
            if arguments[1:3] == ["mcp", "list"]:
                return subprocess.CompletedProcess(
                    arguments, 0, '[{"name": "mail"}, {"name": "docs"}]', ""
                )
            return original(arguments, **options)

        def conversation(arguments, messages, *, env, **options):
            started.update(command=arguments, messages=messages, env=env)
            return {"events": [], "noise": "", "timed_out": False}

        with tempfile.TemporaryDirectory() as temp_name, mock.patch.dict(
            os.environ, {"A_TOKEN_OF_THIS_SHELL": "x", "EZPOWERS_LIVE_TEMP": temp_name}
        ), mock.patch.object(PLUGIN_SMOKE, "_run_command", command), mock.patch.object(
            PLUGIN_SMOKE, "_codex_conversation", conversation
        ):
            outcome = PLUGIN_SMOKE._run_live_codex_case(LIVE_FINISH, "codex", REPO_ROOT)

        said = " ".join(started["command"])
        self.assertEqual(LIVE_FINISH.messages["plain"], started["messages"])
        self.assertNotIn("--ignore-user-config", started["command"])
        for tool in ("--disable apps", "mcp_servers.mail.enabled=false", "mcp_servers.docs.enabled=false"):
            self.assertIn(tool, said)
        self.assertNotIn("A_TOKEN_OF_THIS_SHELL", started["env"])
        # The login stays where it is, although the practice PC has its own folders.
        self.assertTrue(started["env"]["CODEX_HOME"].endswith(".codex") or "CODEX_HOME" in os.environ)
        self.assertNotEqual(os.environ.get("LOCALAPPDATA"), started["env"]["LOCALAPPDATA"])
        self.assertTrue(outcome["cut_off"], "a session without an end says nothing")

    def test_live_codex_conversation_answers_until_the_work_is_done(self):
        host = (
            "import json, sys, time\n"
            "def tell(**message): print(json.dumps(message), flush=True)\n"
            "print('a log line', flush=True)\n"
            "for line in sys.stdin:\n"
            "    said = json.loads(line)\n"
            "    method, params = said.get('method'), said.get('params')\n"
            "    if method == 'initialize': tell(id=said['id'], result={})\n"
            "    elif method == 'thread/start':\n"
            "        # Full access from the start would be written into the user's settings.\n"
            "        assert (params['sandbox'], params['ephemeral']) == ('read-only', True)\n"
            "        tell(id=said['id'], result={'thread': {'id': 'main'}})\n"
            "    elif method == 'turn/start':\n"
            "        assert params['sandboxPolicy'] == {'type': 'dangerFullAccess'}\n"
            "        text = params['input'][0]['text']\n"
            "        if text == 'slow': time.sleep(60)\n"
            "        tell(id='ask', method='item/tool/requestUserInput', params={'threadId': 'main'})\n"
            "        assert 'error' in json.loads(sys.stdin.readline())\n"
            "        for thread in ('helper', 'main'):\n"
            "            tell(method='item/completed', params={'threadId': thread, 'item': {'type': 'agentMessage', 'text': thread + ' ' + text}})\n"
            "            tell(method='turn/completed', params={'threadId': thread, 'turn': {'status': 'failed' if text == 'stop' else 'completed'}})\n"
        )
        for label, messages, done_after, timeout, heard, ends in (
            ("stops when the work is done", ("a", "b", "c"), 2, 60, ["a", "b"], (False, "completed")),
            ("runs out of messages", ("a", "b"), 9, 60, ["a", "b"], (False, "completed")),
            ("does not talk to a session that failed", ("stop", "b"), 9, 60, ["stop"], (False, "failed")),
            ("ends in time", ("a", "slow"), 9, 6, ["a"], (True, "completed")),
        ):
            with self.subTest(label):
                stops = []

                def look():
                    stops.append(1)
                    return {"done": len(stops) >= done_after}

                talk = PLUGIN_SMOKE._codex_conversation(
                    [sys.executable, "-c", host],
                    messages,
                    cwd=REPO_ROOT,
                    env=dict(os.environ),
                    timeout=timeout,
                    look=look,
                )
                events = talk["events"]
                # What a second agent said is kept, with its thread beside it.
                self.assertEqual(
                    [
                        line
                        for text in heard
                        for line in (("helper", f"helper {text}"), (None, f"main {text}"))
                    ],
                    [
                        (e.get("agent_thread"), e["text"])
                        for e in events
                        if e["type"] == "agentMessage"
                    ],
                )
                turns = [e["status"] for e in events if e["type"] == "turn"]
                self.assertEqual(len(heard), len(turns))
                self.assertEqual(ends, (talk["timed_out"], turns[-1]), talk["noise"])

    @unittest.skipUnless(os.name == "nt", "the practice phone lives under LOCALAPPDATA")
    def test_live_practice_on_codex_needs_the_approved_text_of_this_repository(self):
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
                    PLUGIN_SMOKE,
                    "_run_live_codex_case",
                    return_value={"errors": [], "answers": ["다른 점 둘"]},
                ) as case:
                    status, message = PLUGIN_SMOKE._probe_live_practice_codex(
                        LIVE_SCREEN, REPO_ROOT
                    )
                    self.assertEqual(runs, case.call_count)
                    self.assertEqual("pass" if runs else "fail", status, message)
                    # A pass says what it could not see, and shows what a person can.
                    if runs:
                        self.assertIn("encrypts what it asks a second agent", message)
                        self.assertIn("다른 점 둘", message)

    def test_live_claude_conversation_answers_until_the_work_is_done(self):
        host = (
            "import json, sys\n"
            "def tell(**message): print(json.dumps(message), flush=True)\n"
            "def agents(*kinds): tell(type='system', subtype='background_tasks_changed', tasks=[{'task_type': kind} for kind in kinds])\n"
            "for line in sys.stdin:\n"
            "    said = json.loads(line)['message']['content']\n"
            "    if said == 'compare':\n"
            "        # The turn ends while a second agent works, and its report starts another.\n"
            "        agents('local_agent', 'local_bash')\n"
            "        tell(type='result', subtype='success', result='waiting for the report')\n"
            "        agents('local_bash')\n"
            "    tell(type='result', subtype='error_max_budget_usd' if said == 'stop' else 'success', result=said)\n"
        )
        for label, messages, done_after, heard, stops in (
            ("stops when the work is done", ("a", "b", "c"), 2, ["a", "b"], 2),
            ("runs out of messages", ("a", "b"), 9, ["a", "b"], 2),
            ("does not talk to a session that was cut off", ("stop", "b"), 9, ["stop"], 0),
            (
                "waits for the report of a second agent",
                ("compare", "b"), 9, ["waiting for the report", "compare", "b"], 2,
            ),
        ):
            with self.subTest(label):
                looked = []

                def look():
                    looked.append(1)
                    return {"done": len(looked) >= done_after}

                talk = PLUGIN_SMOKE._claude_conversation(
                    [sys.executable, "-c", host],
                    messages,
                    cwd=REPO_ROOT,
                    env=dict(os.environ),
                    timeout=60,
                    look=look,
                )
                self.assertFalse(talk["timed_out"], talk["noise"])
                events = talk["events"]
                self.assertEqual(
                    heard, [e["result"] for e in events if e["type"] == "result"]
                )
                self.assertEqual(stops, sum(e["type"] == "stop" for e in events))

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
