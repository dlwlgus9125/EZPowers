"""What a refresh does with a project that used the retired harness chain (ADR 0020)."""

import copy
import hashlib
import json
import os
import pathlib
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

from tests.test_ezpowers_runtime import (
    EZPOWERS,
    REPO_ROOT,
    RuntimeProject,
    completion_hook,
    run_cli,
    stop_event,
)


HOST_FILES = {"claude": ".claude/settings.json", "codex": ".codex/hooks.json"}
# The matchers the 5.15.0 runtime wrote; Codex Stop had none.
MATCHERS = {
    "claude": {
        "SessionStart": "startup|resume|clear|compact|fork",
        "Stop": "",
        "PreToolUse": "Bash|PowerShell|Write|Edit|MultiEdit|NotebookEdit|SubagentHandback",
        "SubagentStart": "",
        "SubagentStop": "",
    },
    "codex": {
        "SessionStart": "startup|resume|clear|compact",
        "Stop": None,
        "PreToolUse": "Bash|Write|Edit|apply_patch",
        "SubagentStart": "",
        "SubagentStop": "",
    },
}
RETIRED_FILES = (
    ".ezpowers/contracts/harness-chain-contract.md",
    ".ezpowers/kit/skills/harness-chain/SKILL.md",
    ".ezpowers/kit/skills/harness-chain/agents/openai.yaml",
    ".claude/skills/harness-chain/SKILL.md",
    ".agents/skills/harness-chain/SKILL.md",
    ".agents/skills/harness-chain/agents/openai.yaml",
)
MINE = {"type": "command", "command": "echo mine"}


def passing_check() -> dict:
    return {
        "id": "behavior",
        "argv": [sys.executable, "-c", "import sys; assert sys.version_info >= (3, 10)"],
        "cwd": ".",
        "timeout_seconds": 30,
        "kind": "smoke",
    }


class ChainRetirementTests(unittest.TestCase):
    def chain_handler(self, project: RuntimeProject, host: str) -> dict:
        argv = [
            sys.executable,
            str(project.runtime.resolve()),
            "chain",
            "hook",
            "--host",
            host,
        ]
        if host == "claude":
            return {
                "type": "command",
                "command": argv[0],
                "args": argv[1:],
                "timeout": 30,
            }
        return {
            "type": "command",
            "command": shlex.join(argv),
            "commandWindows": subprocess.list2cmdline(argv),
            "timeout": 30,
        }

    def chain_hooks(self, project: RuntimeProject, host: str) -> dict:
        hooks = {}
        for event, matcher in MATCHERS[host].items():
            group: dict = {"hooks": [self.chain_handler(project, host)]}
            if matcher is not None:
                group["matcher"] = matcher
            hooks[event] = [group]
        return hooks

    def write_hooks(self, project: RuntimeProject, host: str, hooks: dict) -> pathlib.Path:
        path = project.root / HOST_FILES[host]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"hooks": hooks, "other": {"keep": True}}, indent=2) + "\n",
            encoding="utf-8",
        )
        return path

    def read(self, path: pathlib.Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8"))

    def installed(self, temp_dir: str) -> RuntimeProject:
        project = RuntimeProject(pathlib.Path(temp_dir))
        result = project.install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return project

    def chain_project(self, temp_dir: str, *, run_status: str) -> RuntimeProject:
        """An installed project with everything a 5.15.0 chain left in it."""
        project = self.installed(temp_dir)
        ledger_path = project.root / ".ezpowers" / "ledger.json"
        ledger = self.read(ledger_path)
        for name in RETIRED_FILES:
            path = project.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("retired\n", encoding="utf-8", newline="\n")
            ledger["files"][name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        ledger_path.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
        for host in HOST_FILES:
            self.write_hooks(project, host, self.chain_hooks(project, host))
        (project.root / ".ezpowers" / "chain.json").write_text("{}\n", encoding="utf-8")
        approval = project.root / ".ezpowers" / "approvals" / "demo.json"
        approval.parent.mkdir()
        approval.write_text("{}\n", encoding="utf-8")
        self.edit_state(
            project,
            chain_run={"run_id": "demo", "status": run_status, "counters": {}},
            chain_hosts={"claude": {"session_id": "s"}},
            chain_gates={"pending": None, "receipts": {}, "consumed": {}},
        )
        return project

    def state(self, project: RuntimeProject) -> dict:
        return self.read(project.root / ".ezpowers" / "state.json")

    def edit_state(self, project: RuntimeProject, **values: object) -> None:
        path = project.root / ".ezpowers" / "state.json"
        state = {**self.read(path), **values}
        path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    def cli(self, project: RuntimeProject, *args: str) -> subprocess.CompletedProcess:
        return run_cli(project.runtime, *args, cwd=project.root)

    def old_hook(self, project: RuntimeProject, host: str, payload: bytes) -> tuple[int, bytes, bytes]:
        """What a handler that an older kit wrote gets from the runtime."""
        answer = subprocess.run(
            [sys.executable, str(project.runtime), "chain", "hook", "--host", host],
            cwd=project.root, input=payload, capture_output=True, timeout=30, check=False,
        )
        return answer.returncode, answer.stdout.strip(), answer.stderr

    def bind_evidence_to_a_chain(self, project: RuntimeProject) -> None:
        """Turn the recorded PASS into the bytes a 5.15.0 chain run recorded."""
        pointer = self.state(project)["latest_evidence"]["all"]
        result_path = project.root / pointer["path"]
        result = self.read(result_path)
        result["chain"] = {"run_id": "demo", "approval_sha256": "0" * 64}
        data = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        result_path.write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        sidecar = result_path.with_name(result_path.name + ".sha256")
        sidecar.write_text(
            sidecar.read_text(encoding="utf-8").replace(pointer["sha256"], digest),
            encoding="utf-8",
        )
        evidence = {**self.state(project)["latest_evidence"], "all": {**pointer, "sha256": digest}}
        self.edit_state(project, latest_evidence=evidence, latest_certificate=None)

    def test_refresh_removes_what_the_chain_left_and_closes_its_run(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.chain_project(temp_dir, run_status="RUNNING")
            refreshed = project.install("--refresh")
            self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
            self.assertIn("an unfinished harness-chain run was closed", refreshed.stdout)
            self.assertIn("retired in 5.16.0", refreshed.stdout)
            for host, name in HOST_FILES.items():
                self.assertIn(
                    f"removed the hooks of the retired harness chain from {name}, which has "
                    f"no completion hook now (--enable-hooks {host} adds one)",
                    refreshed.stdout,
                )

            for host, name in HOST_FILES.items():
                with self.subTest(host=host):
                    self.assertEqual({"other": {"keep": True}}, self.read(project.root / name))
            left = [
                path.relative_to(project.root).as_posix()
                for path in project.root.rglob("*harness-chain*")
            ]
            self.assertEqual([], left)
            self.assertTrue((project.root / ".ezpowers" / "kit" / "skills" / "spec").is_dir())
            for name in (".ezpowers/chain.json", ".ezpowers/approvals/demo.json"):
                self.assertTrue((project.root / name).is_file(), name)
            ledger = self.read(project.root / ".ezpowers" / "ledger.json")
            self.assertFalse(set(RETIRED_FILES) & set(ledger["files"]))
            state = self.state(project)
            self.assertEqual("NEEDS_REAPPROVAL", state["chain_run"]["status"])
            self.assertIn("retired", state["chain_run"]["terminal_reason"])
            self.assertIn("chain_hosts", state)

            before = {name: (project.root / name).read_bytes() for name in HOST_FILES.values()}
            again = project.install("--refresh")
            self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
            self.assertNotRegex(again.stdout, "harness.chain")
            for name, data in before.items():
                self.assertEqual(data, (project.root / name).read_bytes())

    def test_refresh_leaves_a_finished_run_as_it_ended(self) -> None:
        for status in ("CERTIFIED", "FAILED", "BLOCKED", "NEEDS_REAPPROVAL"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as temp_dir:
                project = self.chain_project(temp_dir, run_status=status)
                run = copy.deepcopy(self.state(project)["chain_run"])
                refreshed = project.install("--refresh")
                self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
                self.assertNotIn("harness-chain", refreshed.stdout)
                self.assertEqual(run, self.state(project)["chain_run"])

    def test_refresh_keeps_every_handler_the_chain_did_not_own(self) -> None:
        for host in HOST_FILES:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as temp_dir:
                project = self.installed(temp_dir)
                hooks = self.chain_hooks(project, host)
                hooks["Stop"][0]["hooks"].insert(0, dict(MINE))
                hooks["Stop"].append({"hooks": [dict(MINE)]})
                hooks["PreToolUse"].insert(0, {"matcher": "Bash", "hooks": [dict(MINE)]})
                # Not this project's runtime, and not a chain call.
                other = json.loads(
                    json.dumps(self.chain_handler(project, host)).replace("ezpowers.py", "other.py")
                )
                hooks["SubagentStop"].append({"matcher": "", "hooks": [other]})
                hooks["Notification"] = [{"hooks": [dict(MINE)]}]
                alike = self.look_alikes(project, host)
                hooks["SubagentStart"].extend({"matcher": "", "hooks": [item]} for item in alike)
                # Left behind by a moved project, and written without a group.
                moved = json.loads(
                    json.dumps(self.chain_handler(project, host)).replace(project.root.name, "old-place")
                )
                hooks["SessionStart"].extend([{"hooks": [moved]}, self.chain_handler(project, host)])
                path = self.write_hooks(project, host, hooks)
                refreshed = project.install("--refresh")
                self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
                stop = {"hooks": [MINE]}
                if MATCHERS[host]["Stop"] is not None:
                    stop["matcher"] = MATCHERS[host]["Stop"]
                self.assertEqual(
                    {
                        "Stop": [stop, {"hooks": [MINE]}],
                        "PreToolUse": [{"matcher": "Bash", "hooks": [MINE]}],
                        "SubagentStart": [{"matcher": "", "hooks": [item]} for item in alike],
                        "SubagentStop": [{"matcher": "", "hooks": [other]}],
                        "Notification": [{"hooks": [MINE]}],
                    },
                    self.read(path)["hooks"],
                )

    def look_alikes(self, project: RuntimeProject, host: str) -> list[dict]:
        """Handlers that resemble the chain's, and that somebody else wrote."""
        runtime = str(project.runtime.resolve())
        call = ["chain", "hook", "--host", host]
        foreign = "codex" if host == "claude" else "claude"
        added = self.chain_handler(project, "codex")
        added = {
            **added,
            "command": shlex.join([sys.executable, runtime, *call]) + " && ./notify.sh",
            "commandWindows": subprocess.list2cmdline([sys.executable, runtime, *call]),
        }
        return [
            added,
            {"type": "command", "command": "python", "args": ["tools/my-ezpowers.py", *call]},
            {"type": "command", "command": "python", "args": [runtime, *call, "--verbose"]},
            {"type": "command", "command": "python", "args": [runtime, "chain", "hook", "--host", foreign]},
            {"type": "command", "command": f"python {runtime} chain hook --host {foreign}"},
            {"type": "command", "command": f"python {runtime} chain hook --host {host} | tee log"},
        ]

    def test_refresh_does_not_read_a_host_file_that_never_named_the_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.installed(temp_dir)
            paths = [project.root / name for name in HOST_FILES.values()]
            for path in paths:
                path.parent.mkdir(parents=True, exist_ok=True)
            for content in (
                b"", b"// mine\n{}", b'{"hooks": null}', b'{"hooks": []}', b"[]", b'{"hooks":{"PreToolUse":{}}}'
            ):
                with self.subTest(content=content):
                    for path in paths:
                        path.write_bytes(content)
                    refreshed = project.install("--refresh")
                    self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
                    self.assertEqual([content, content], [path.read_bytes() for path in paths])

    def test_refresh_accepts_an_odd_event_beside_a_permission_for_the_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.installed(temp_dir)
            path = project.root / HOST_FILES["claude"]
            for hooks in (None, [], {"PreToolUse": {}}):
                with self.subTest(hooks=hooks):
                    value = {"hooks": hooks, "permissions": {"allow": ["Bash(python .ezpowers/ezpowers.py:*)"]}}
                    path.write_text(json.dumps(value), encoding="utf-8")
                    before = path.read_bytes()
                    refreshed = project.install("--refresh")
                    self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
                    self.assertEqual(before, path.read_bytes())

    @unittest.skipUnless(os.name == "nt", "a junction is a Windows folder link")
    def test_refresh_works_when_both_host_folders_are_one(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            real, link = project.root / ".agents" / "skills", project.root / ".claude" / "skills"
            real.mkdir(parents=True)
            link.parent.mkdir()
            made = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(real)], capture_output=True, check=False)
            self.assertEqual(0, made.returncode, made.stderr)
            self.assertEqual(0, project.install().returncode)
            ledger_path = project.root / ".ezpowers" / "ledger.json"
            ledger = self.read(ledger_path)
            for folder in (".agents", ".claude"):
                path = project.root / folder / "skills" / "harness-chain" / "SKILL.md"
                path.parent.mkdir(exist_ok=True)
                path.write_text("retired\n", encoding="utf-8", newline="\n")
                name = path.relative_to(project.root).as_posix()
                ledger["files"][name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            ledger_path.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")
            refreshed = project.install("--refresh")
            self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
            self.assertFalse((real / "harness-chain").exists())
            self.assertTrue(link.is_junction() if hasattr(link, "is_junction") else link.is_dir())
            self.assertTrue((link / "spec" / "SKILL.md").is_file())
            status = self.cli(project, "status", "--json")
            self.assertNotIn("installed ledger", status.stdout + status.stderr)

    @unittest.skipUnless(os.name == "nt", "a read-only file can be replaced elsewhere")
    def test_a_host_file_that_cannot_be_written_leaves_a_complete_kit(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.chain_project(temp_dir, run_status="RUNNING")
            path = project.root / HOST_FILES["claude"]
            before = path.read_bytes()
            path.chmod(stat.S_IREAD)
            try:
                refused = project.install("--refresh")
                self.assertEqual(2, refused.returncode, refused.stdout + refused.stderr)
                self.assertIn("the project kit is at 5.16.0, but cannot write", refused.stderr)
                self.assertIn("run the same command again", refused.stderr)
                self.assertNotIn("Traceback", refused.stderr)
                self.assertEqual(before, path.read_bytes())
                status = self.cli(project, "status", "--json")
                self.assertNotIn("installed ledger", status.stdout + status.stderr)
                self.assertEqual((0, b"{}", b""), self.old_hook(project, "claude", b"{}"))
            finally:
                path.chmod(stat.S_IREAD | stat.S_IWRITE)
            again = project.install("--refresh")
            self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
            self.assertIn("an unfinished harness-chain run was closed", again.stdout)
            for name in HOST_FILES.values():
                self.assertEqual({"other": {"keep": True}}, self.read(project.root / name))

    def test_refresh_does_not_write_a_host_file_without_a_chain(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.installed(temp_dir)
            contents = {}
            for host, name in HOST_FILES.items():
                path = project.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                # A layout the runtime would not produce itself.
                path.write_bytes(
                    b'{"hooks":{"PreToolUse":[{"hooks":[{"type":"command","command":"echo mine"}]}]}}'
                )
                contents[path] = path.read_bytes()
            refreshed = project.install("--refresh")
            self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
            for path, data in contents.items():
                self.assertEqual(data, path.read_bytes(), path)

    def test_a_modified_retired_file_stops_the_refresh_before_any_write(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.chain_project(temp_dir, run_status="RUNNING")
            changed = project.root / RETIRED_FILES[3]
            changed.write_text("my own notes\n", encoding="utf-8")
            before = {
                path: path.read_bytes()
                for path in project.root.rglob("*")
                if path.is_file() and ".git" not in path.relative_to(project.root).parts
                and path.suffix != ".lock"
            }
            refreshed = project.install("--refresh")
            self.assertNotEqual(refreshed.returncode, 0)
            self.assertIn(f"{RETIRED_FILES[3]}: obsolete managed file was modified", refreshed.stderr + refreshed.stdout)
            self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_evidence_bound_to_a_chain_never_completes_a_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.installed(temp_dir)
            plan = str(project.write_flow([passing_check()]))
            project.commit_all()
            verified = self.cli(project, "verify", "--plan", plan, "--all", "--json")
            self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
            self.assertNotIn("chain", json.loads(verified.stdout))
            self.assertEqual("READY", json.loads(self.cli(project, "status", "--json").stdout)["status"])

            self.bind_evidence_to_a_chain(project)
            status = json.loads(self.cli(project, "status", "--json").stdout)
            self.assertEqual("STALE", status["status"])
            # The binding is the only thing wrong with this evidence.
            self.assertEqual(1, len(status["reasons"]), status["reasons"])
            self.assertIn("retired in 5.16.0", status["reasons"][0])
            refused = self.cli(project, "certify", "--plan", plan, "--json")
            self.assertEqual(1, refused.returncode, refused.stdout + refused.stderr)
            self.assertIsNone(self.state(project)["latest_certificate"])

            again = self.cli(project, "verify", "--plan", plan, "--all", "--json")
            self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
            certified = self.cli(project, "certify", "--plan", plan, "--json")
            self.assertEqual(certified.returncode, 0, certified.stdout + certified.stderr)
            self.assertEqual("CERTIFIED", json.loads(self.cli(project, "status", "--json").stdout)["status"])

    def test_a_session_from_before_the_refresh_ends_quietly(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.chain_project(temp_dir, run_status="RUNNING")
            state_path = project.root / ".ezpowers" / "state.json"
            for host, state, payload in (
                ("claude", None, b'{"hook_event_name": "Stop"}'),
                ("codex", None, b'{"hook_event_name": "PreToolUse"}'),
                ("claude", "{ not json", b"\xff"),
                ("codex", "{ not json", b""),
            ):
                with self.subTest(host=host, state=state, payload=payload):
                    if state is not None:
                        state_path.write_text(state, encoding="utf-8")
                    before = state_path.read_bytes()
                    self.assertEqual((0, b"{}", b""), self.old_hook(project, host, payload))
                    self.assertEqual(before, state_path.read_bytes())

    def test_every_other_chain_command_names_the_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.installed(temp_dir)
            for args in (
                ("chain",),
                ("chain", "run", "status"),
                ("chain", "config", "apply", "--bundle", "x"),
                ("chain", "gate", "begin", "--kind", "code-review"),
            ):
                with self.subTest(args=args):
                    plain = self.cli(project, *args)
                    self.assertEqual(2, plain.returncode)
                    self.assertEqual("", plain.stdout)
                    self.assertIn("the harness chain was retired in 5.16.0", plain.stderr)
                    self.assertIn("verify --all and certify", plain.stderr)
            answer = self.cli(project, "chain", "run", "status", "--json")
            self.assertEqual(2, answer.returncode)
            value = json.loads(answer.stdout)
            self.assertEqual("FAIL", value["status"])
            self.assertIn("retired in 5.16.0", value["errors"][0])

    def test_new_state_and_help_carry_nothing_of_the_chain(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.installed(temp_dir)
            self.assertFalse([key for key in self.state(project) if key.startswith("chain")])
            managed = self.read(project.root / ".ezpowers" / "ledger.json")["files"]
            self.assertFalse([name for name in managed if "chain" in name])
            usage = self.cli(project, "--help")
            self.assertRegex(re.sub(r"\s+", " ", usage.stdout), r"chain Retired in 5\.16\.0")

    def test_a_project_can_ask_for_the_completion_hook_again(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.chain_project(temp_dir, run_status="RUNNING")
            # A chain call that somebody extended is no completion hook either.
            extended = {}
            for host in HOST_FILES:
                extended[host] = {"hooks": self.look_alikes(project, host)[2::3]}
                hooks = self.chain_hooks(project, host)
                hooks["Stop"].append(extended[host])
                self.write_hooks(project, host, hooks)
            refreshed = project.install("--refresh", "--enable-hooks", "both")
            self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
            self.assertIn("removed the hooks of the retired harness chain", refreshed.stdout)
            self.assertNotIn("no completion hook", refreshed.stdout)
            claude = self.read(project.root / HOST_FILES["claude"])["hooks"]
            self.assertEqual({"SessionStart", "Stop"}, set(claude))
            self.assertEqual("startup", claude["SessionStart"][0]["matcher"])
            self.assertEqual({"Stop"}, set(self.read(project.root / HOST_FILES["codex"])["hooks"]))
            for host, name in HOST_FILES.items():
                stop = self.read(project.root / name)["hooks"]["Stop"]
                self.assertEqual(2, len(stop))
                self.assertEqual(extended[host], stop[0])
                self.assertNotIn("chain", json.dumps(stop[1]))
                self.write_hooks(project, host, {**self.read(project.root / name)["hooks"], "Stop": [stop[1]]})
            plan = str(project.write_flow([passing_check()]))
            self.assertEqual(0, self.cli(project, "validate", "--plan", plan, "--activate").returncode)
            for host in HOST_FILES:
                answer = json.loads(completion_hook(project, host, stop_event(project)).stdout)
                self.assertEqual("block", answer["decision"])


class CoreBehaviorChainTestsCoveredTests(unittest.TestCase):
    """Rules of the remaining runtime that only chain tests exercised."""

    def test_lock_files_and_a_pending_state_file_stay_outside_the_fingerprint(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            self.assertEqual(project.install().returncode, 0)
            plan = str(project.write_flow([passing_check()]))
            project.commit_all()
            verified = run_cli(project.runtime, "verify", "--plan", plan, "--all", "--json", cwd=project.root)
            self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
            for name in ("runtime.lock", "state.lock"):
                path = project.root / ".ezpowers" / name
                self.assertTrue(path.is_file(), name)
                path.write_text("changed\n", encoding="utf-8")
            (project.root / ".ezpowers" / ".state.json.pending").write_text("{}", encoding="utf-8")
            certified = run_cli(project.runtime, "certify", "--plan", plan, "--json", cwd=project.root)
            self.assertEqual(certified.returncode, 0, certified.stdout + certified.stderr)

    def test_either_lock_file_alone_makes_a_command_busy_and_writes_nothing(self) -> None:
        # Before 5.16 a hook held state.lock alone, and verify held runtime.lock
        # alone while its checks ran.
        for lock in ("LOCK_RELATIVE_PATH", "STATE_LOCK_RELATIVE_PATH"):
            with self.subTest(lock=lock):
                self.assert_busy_while_held(lock)

    def assert_busy_while_held(self, lock: str) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            self.assertEqual(project.install().returncode, 0)
            state = project.root / ".ezpowers" / "state.json"
            before = state.read_bytes()
            holder = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    textwrap.dedent(
                        """
                        import pathlib, runpy, sys, time
                        runtime = runpy.run_path(sys.argv[1])
                        lock = runtime["_file_lock"](
                            pathlib.Path(sys.argv[2]),
                            runtime[sys.argv[3]],
                            timeout_seconds=10,
                        )
                        with lock:
                            print("locked", flush=True)
                            time.sleep(25)
                        """
                    ),
                    str(EZPOWERS),
                    str(project.root),
                    lock,
                ],
                cwd=REPO_ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            try:
                self.assertEqual("locked", holder.stdout.readline().strip())
                blocked = project.install("--refresh")
                self.assertNotEqual(0, blocked.returncode)
                self.assertIn("runtime is busy", (blocked.stdout + blocked.stderr).lower())
                self.assertEqual(before, state.read_bytes())
            finally:
                holder.terminate()
                holder.communicate(timeout=10)
            self.assertEqual(0, project.install("--refresh").returncode)

    def test_json_output_survives_a_console_that_cannot_encode_it(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            self.assertEqual(project.install().returncode, 0)
            missing = "docs/plans/없는-계획—✓.md"
            with mock.patch.dict(os.environ, {"PYTHONUTF8": "0", "PYTHONIOENCODING": "ascii"}):
                answer = run_cli(project.runtime, "validate", "--plan", missing, "--json", cwd=project.root)
            self.assertNotEqual(0, answer.returncode)
            self.assertTrue(answer.stdout.isascii())
            self.assertIn("없는-계획", json.dumps(json.loads(answer.stdout), ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
