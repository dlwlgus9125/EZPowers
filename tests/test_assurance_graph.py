import json
import hashlib
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

from tests.test_ezpowers_runtime import (
    RuntimeProject,
    managed_block,
    run_cli,
)
from tests.test_planning_profile import write_planning_flow


def check_contract(
    check_id: str,
    *,
    delay: float = 0.12,
    exit_code: int = 0,
    safe: bool = True,
    locks: list[str] | None = None,
) -> dict:
    return {
        "id": check_id,
        "argv": [
            sys.executable,
            "-c",
            f"import time; time.sleep({delay}); raise SystemExit({exit_code})",
        ],
        "cwd": ".",
        "timeout_seconds": 10,
        "kind": "integration",
        "concurrency": {
            "safe": safe,
            "resource_locks": list(locks or []),
        },
    }


def write_v2_flow(
    project: RuntimeProject,
    tasks: list[dict],
    *,
    slug: str,
    checks: dict[str, dict] | None = None,
) -> pathlib.Path:
    spec_path = project.root / "docs" / "specs" / f"{slug}.md"
    plan_path = project.root / "docs" / "plans" / f"{slug}.md"
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    criterion_ids = [
        criterion_id
        for task in tasks
        for criterion_id in task["criteria"]
    ]
    spec = {
        "schema_version": 1,
        "design_context": {
            "required": False,
            "reason": "The fixture has no UI surface.",
        },
        "criteria": [
            {
                "id": criterion_id,
                "requirement_id": f"R-{criterion_id}",
                "claim": f"The {criterion_id} fixture outcome is observable.",
                "verify_type": "integration",
                "integration": True,
            }
            for criterion_id in criterion_ids
        ],
    }
    plan = {
        "schema_version": 2,
        "spec": f"docs/specs/{slug}.md",
        "checks": checks or {},
        "tasks": tasks,
    }
    spec_path.write_text(managed_block("spec", spec), encoding="utf-8")
    plan_path.write_text(managed_block("plan", plan), encoding="utf-8")
    return plan_path


def configure_required_checks(
    project: RuntimeProject,
    checks: dict[str, dict],
    required: list[str],
    *,
    workers: int = 4,
) -> None:
    path = project.root / ".ezpowers" / "config.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    value["schema_version"] = max(value["schema_version"], 2)
    value["verification"] = {"max_parallel_checks": workers}
    value["checks"] = checks
    value["required_checks"] = required
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_evidence_sidecar(evidence_path: pathlib.Path) -> str:
    data = evidence_path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    evidence_path.with_name("result.json.sha256").write_text(
        digest + "\n", encoding="ascii"
    )
    return digest


def rehash_evidence(project: RuntimeProject, evidence_path: pathlib.Path) -> str:
    digest = write_evidence_sidecar(evidence_path)
    state_path = project.root / ".ezpowers" / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["latest_evidence"]["all"]["sha256"] = digest
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return digest


class AssuranceGraphCompatibilityTests(unittest.TestCase):
    def test_v1_dependency_field_is_not_silently_ignored(self) -> None:
        """This assertion is red on v5.6, which accepted the unknown field."""
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            self.assertEqual(0, project.install().returncode)
            plan_path = project.write_flow(
                [
                    {
                        "id": "pass",
                        "argv": [
                            "python",
                            "-c",
                            "from pathlib import Path; assert Path('.').is_dir()",
                        ],
                        "cwd": ".",
                        "timeout_seconds": 10,
                        "kind": "test",
                    }
                ]
            )
            plan = {
                "schema_version": 1,
                "spec": "docs/specs/demo.md",
                "tasks": [
                    {
                        "id": "T1",
                        "depends_on": ["missing-task"],
                        "criteria": ["AC-1"],
                        "checks": [
                            {
                                "id": "pass",
                                "argv": [
                                    "python",
                                    "-c",
                                    "from pathlib import Path; assert Path('.').is_dir()",
                                ],
                                "cwd": ".",
                                "timeout_seconds": 10,
                                "kind": "test",
                            }
                        ],
                    }
                ],
            }
            plan_path.write_text(managed_block("plan", plan), encoding="utf-8")

            result = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )

            self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
            errors = " ".join(json.loads(result.stdout)["errors"])
            self.assertIn("schema_version 2", errors)

    def test_v1_flow_remains_serial_and_is_not_rewritten(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            self.assertEqual(0, project.install().returncode)
            plan = project.write_flow(
                [
                    {
                        "id": "first",
                        "argv": [sys.executable, "-c", "import time; time.sleep(.2)"],
                        "cwd": ".",
                        "timeout_seconds": 10,
                        "kind": "integration",
                    },
                    {
                        "id": "second",
                        "argv": [sys.executable, "-c", "import time; time.sleep(.2)"],
                        "cwd": ".",
                        "timeout_seconds": 10,
                        "kind": "integration",
                    },
                ],
                integration=True,
                slug="legacy-serial",
            )
            project.commit_all()
            plan_before = plan.read_bytes()
            config_path = project.root / ".ezpowers" / "config.json"
            config_before = config_path.read_bytes()

            started = time.monotonic()
            verify = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            elapsed = time.monotonic() - started

            self.assertEqual(0, verify.returncode, verify.stdout + verify.stderr)
            payload = json.loads(verify.stdout)
            self.assertEqual(1, payload["schema_version"])
            self.assertNotIn("execution", payload)
            self.assertGreaterEqual(elapsed, 0.35)
            self.assertEqual(plan_before, plan.read_bytes())
            self.assertEqual(config_before, config_path.read_bytes())


class VerificationCostTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.scratch = pathlib.Path(temp.name)

    def install(self, name: str = "project", *, profile: str = "software") -> RuntimeProject:
        root = self.scratch / name
        root.mkdir()
        project = RuntimeProject(root)
        result = project.install("--project-profile", profile)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        (root / "source.txt").write_text("fixture\n", encoding="utf-8")
        return project

    def cli(self, project: RuntimeProject, *args: str, code: int = 0) -> dict:
        result = run_cli(project.runtime, *args, "--json", cwd=project.root)
        self.assertEqual(code, result.returncode, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_all_scope_cost_for_each_plan_schema(self) -> None:
        for version in (1, 2, 3):
            with self.subTest(version=version):
                profile = "planning" if version == 3 else "software"
                project = self.install(f"v{version}", profile=profile)
                plain = dict(check_contract("z-plain"), timeout_seconds=5)
                repeated = dict(
                    check_contract("a-repeated"), timeout_seconds=11,
                    reuse={"paths": ["source.txt"]},
                )
                required = dict(check_contract("b-required"), timeout_seconds=17)
                configure_required_checks(
                    project, {"a-repeated": repeated, "b-required": required},
                    ["b-required", "a-repeated"],
                )
                tasks = [
                    {"id": "T1", "depends_on": [], "criteria": ["AC-1"],
                     "checks": [plain, "a-repeated"]},
                    {"id": "T2", "depends_on": ["T1"], "criteria": ["AC-2"],
                     "checks": ["a-repeated"]},
                ]
                if version == 3:
                    plan = write_planning_flow(
                        project, slug="inventory", criteria=["AC-1", "AC-2"],
                        checks={}, tasks=tasks, inputs=[],
                        deliverables=[{
                            "id": "report", "paths": ["source.txt"],
                            "criteria": ["AC-1", "AC-2"], "input_ids": [],
                            "review": {"mode": "direct", "checks": []},
                        }],
                    )
                else:
                    plan = write_v2_flow(project, tasks, slug="inventory")
                    if version == 1:
                        for task in tasks:
                            del task["depends_on"]
                        del plain["concurrency"]
                        plan.write_text(managed_block("plan", {
                            "schema_version": 1, "spec": "docs/specs/inventory.md",
                            "tasks": tasks,
                        }), encoding="utf-8")
                activated = self.cli(project, "validate", "--plan", str(plan), "--activate")
                preview = self.cli(project, "validate", "--plan", str(plan))
                expected = {
                    "occurrences": 5,
                    "timeout_seconds_total": 55,
                    "always_executes": (
                        {"occurrences": 5, "check_ids": ["z-plain", "a-repeated", "b-required"]}
                        if version == 1 else
                        {"occurrences": 2, "check_ids": ["z-plain", "b-required"]}
                    ),
                    "checks": [
                        {"check_id": "z-plain", "occurrences": 1, "timeout_seconds": 5,
                         "reuse_declared": False, "always_executes": True, "last_executed": None},
                        {"check_id": "a-repeated", "occurrences": 3, "timeout_seconds": 11,
                         "reuse_declared": True, "always_executes": version == 1, "last_executed": None},
                        {"check_id": "b-required", "occurrences": 1, "timeout_seconds": 17,
                         "reuse_declared": False, "always_executes": True, "last_executed": None},
                    ],
                }
                self.assertEqual(expected, preview["cost"])
                self.assertEqual(expected, activated["cost"])

    def test_real_executions_exclude_shared_and_carried_and_survive_activation(self) -> None:
        project = self.install()
        repeated = dict(check_contract("repeated"), reuse={"paths": ["source.txt"]})
        failure = check_contract("failure", exit_code=7)
        timeout = dict(check_contract("timeout", delay=3), timeout_seconds=1)
        configure_required_checks(project, {"repeated": repeated}, ["repeated"])
        tasks = [
            {"id": "T1", "depends_on": [], "criteria": ["AC-1"],
             "checks": ["repeated", failure, timeout]},
        ]
        plan = write_v2_flow(project, tasks, slug="first")
        second = write_v2_flow(project, tasks, slug="second")
        project.commit_all()
        first_run = self.cli(project, "verify", "--plan", str(plan), "--all", code=1)
        executed, failed, timed_out = first_run["tasks"][0]["checks"]
        self.assertEqual("executed", executed["reuse"]["mode"])
        self.assertEqual("shared", first_run["project_checks"][0]["reuse"]["mode"])
        self.assertEqual(("FAIL", False), (failed["status"], failed["timed_out"]))
        self.assertEqual(("FAIL", True), (timed_out["status"], timed_out["timed_out"]))

        def observation(run: dict, entry: dict) -> dict:
            return {"run_id": run["run_id"], **{
                key: entry[key] for key in ("finished_at", "duration_ms", "status", "timed_out")
            }}

        def durations(payload: dict) -> list:
            return [group["last_executed"] for group in payload["cost"]["checks"]]

        self.assertEqual(
            [observation(first_run, entry) for entry in (executed, failed, timed_out)],
            durations(self.cli(project, "validate", "--plan", str(plan))),
        )
        next_run = self.cli(project, "verify", "--plan", str(plan), "--all", code=1)
        carried, failed, timed_out = next_run["tasks"][0]["checks"]
        self.assertEqual("carried", carried["reuse"]["mode"])
        activated = self.cli(project, "validate", "--plan", str(second), "--activate")
        expected = [
            observation(first_run, executed),
            observation(next_run, failed),
            observation(next_run, timed_out),
        ]
        self.assertEqual(expected, durations(activated))
        state = json.loads((project.root / ".ezpowers/state.json").read_text(encoding="utf-8"))
        self.assertEqual("docs/plans/second.md", state["active_plan"])
        self.assertEqual({"all": None, "tasks": {}}, state["latest_evidence"])

        def snapshot() -> dict:
            return {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}

        before = snapshot()
        intact = self.cli(project, "validate", "--plan", str(second))
        self.assertEqual(before, snapshot())
        self.assertEqual(expected, durations(intact))
        (project.root / first_run["evidence_path"]).write_bytes(b"{broken\n")
        after = snapshot()
        intact["cost"]["checks"][0]["last_executed"] = None
        self.assertEqual(intact, self.cli(project, "validate", "--plan", str(second)))
        self.assertEqual(after, snapshot())

    @unittest.skipUnless(os.name == "nt", "Windows junction required")
    def test_cost_reads_evidence_through_a_junction_inside_the_project(self) -> None:
        project = self.install()
        evidence = project.root / ".ezpowers/evidence"
        target = project.root / ".ezpowers/evidence-target"
        target.mkdir()
        with (project.root / ".gitignore").open("a", encoding="utf-8") as ignore:
            ignore.write("\n/.ezpowers/evidence-target/\n")
        if evidence.is_dir():
            evidence.rmdir()
        junction = subprocess.run(
            ["cmd", "/d", "/c", "mklink", "/J", str(evidence), str(target)],
            capture_output=True, text=True, errors="replace",
        )
        if junction.returncode != 0:
            self.skipTest(f"cannot create a junction: {junction.stderr or junction.stdout}")

        check = check_contract("lookup")
        plan = write_v2_flow(project, [
            {"id": "T1", "depends_on": [], "criteria": ["AC-1"], "checks": [check]},
        ], slug="junction")
        project.commit_all()
        verified = self.cli(project, "verify", "--plan", str(plan), "--all")
        self.assertEqual("PASS", verified["status"])
        self.assertEqual(target.resolve(), (project.root / verified["evidence_path"]).parent.parent)
        self.assertEqual("PASS", self.cli(project, "certify", "--plan", str(plan))["status"])

        entry = verified["tasks"][0]["checks"][0]
        cost = self.cli(project, "validate", "--plan", str(plan))["cost"]
        self.assertEqual({"run_id": verified["run_id"], **{
            key: entry[key] for key in ("finished_at", "duration_ms", "status", "timed_out")
        }}, cost["checks"][0]["last_executed"])

    def test_record_order_matching_and_read_failures(self) -> None:
        project = self.install()
        check = check_contract("lookup")
        del check["concurrency"]
        plan = project.write_flow([check], integration=True)
        project.commit_all()
        legacy = self.cli(project, "verify", "--plan", str(plan), "--all")
        entry = legacy["tasks"][0]["checks"][0]
        self.assertNotIn("finished_at", entry)
        root = project.root / ".ezpowers/evidence"

        def last() -> dict | None:
            return self.cli(project, "validate", "--plan", str(plan))["cost"]["checks"][0]["last_executed"]

        fallback = {
            "run_id": legacy["run_id"], "finished_at": legacy["finished_at"],
            "duration_ms": entry["duration_ms"], "status": "PASS", "timed_out": False,
        }
        self.assertEqual(fallback, last())

        first_time = "2001-01-01T00:00:00Z"
        late_time = "2099-01-01T00:00:00Z"
        first = dict(entry, finished_at=late_time, duration_ms=10)
        preferred = dict(entry, finished_at=first_time, duration_ms=20)

        def record(run_id: str, *, base: pathlib.Path = root, **fields: object) -> pathlib.Path:
            path = base / run_id / "result.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            result = dict(
                run_id=run_id, finished_at=late_time,
                tasks=[{"id": "T1", "checks": [first]}], project_checks=[preferred],
            )
            result.update(fields)
            path.write_text(json.dumps(result), encoding="utf-8")
            write_evidence_sidecar(path)
            return path

        greatest = "20990101T000000.000000Z-00000002"
        record(greatest, finished_at=first_time, project_checks=[
            preferred, dict(preferred, duration_ms="bad"), dict(preferred, reuse=None),
        ])
        record("20990101T000000.000000Z-00000001", project_checks=[first])
        record("99990101T000000.000000Z-00000000", base=root / "chain" / "nested")
        bad_entries = (
            dict(entry, id="other"), dict(entry, argv=["other"]), dict(entry, cwd="other"),
        )
        for number, wrong in enumerate(bad_entries, start=3):
            record(f"20990101T000000.000000Z-{number:08}", tasks=[], project_checks=[wrong])
        record("20990101T000000.000000Z-00000006", tasks=[{"checks": None}])
        corrupt = record("20990101T000000.000000Z-00000007")
        corrupt.write_bytes(b"{\n")
        write_evidence_sidecar(corrupt)
        missing = record("20990101T000000.000000Z-00000008")
        missing.with_name("result.json.sha256").unlink()
        mismatch = record(
            "20990101T000000.000000Z-00000009", project_checks=[first]
        )
        mismatch.write_bytes(mismatch.read_bytes() + b"\n")

        expected = dict(fallback, run_id=greatest, finished_at=first_time, duration_ms=20)
        self.assertEqual(expected, last())
        denied = record("20990101T000000.000000Z-00000010", project_checks=[first])
        launcher = self.scratch / "deny_read.py"
        launcher.write_text(
            "import pathlib, runpy, sys\n"
            "runtime, denied = sys.argv[1:3]\n"
            "del sys.argv[1:3]\n"
            "read_bytes = pathlib.Path.read_bytes\n"
            "def read(path):\n"
            "    if path == pathlib.Path(denied):\n"
            "        raise PermissionError('injected evidence read failure')\n"
            "    return read_bytes(path)\n"
            "pathlib.Path.read_bytes = read\n"
            "runpy.run_path(runtime, run_name='__main__')\n",
            encoding="utf-8",
        )
        normal = self.cli(project, "validate", "--plan", str(plan))
        self.assertEqual(denied.parent.name, normal["cost"]["checks"][0]["last_executed"]["run_id"])
        unreadable = run_cli(
            launcher, str(project.runtime), str(denied),
            "validate", "--plan", str(plan), "--json", cwd=project.root,
        )
        self.assertEqual(0, unreadable.returncode, unreadable.stdout + unreadable.stderr)
        normal["cost"]["checks"][0]["last_executed"] = expected
        self.assertEqual(normal, json.loads(unreadable.stdout))

        for number, contradiction in enumerate((
            {"timed_out": True}, {"exit_code": 7}, {"spawn_error": "could not start"},
        ), start=11):
            with self.subTest(contradiction=contradiction):
                bad = record(
                    f"20990101T000000.000000Z-{number:08}", tasks=[],
                    project_checks=[dict(preferred, **contradiction)],
                )
                observed = last()
                bad.unlink()
                self.assertEqual(denied.parent.name, observed["run_id"])

    def test_validation_and_other_command_output_match_5_14_1(self) -> None:
        project = self.install()
        check = {
            "id": "observe",
            "argv": ["python", "-c", "from pathlib import Path; assert Path('source.txt').is_file()"],
            "cwd": ".", "timeout_seconds": 10, "kind": "integration",
        }
        plan = write_v2_flow(
            project, [{"id": "T1", "depends_on": [], "criteria": ["AC-1"], "checks": ["observe"]}],
            slug="cost-baseline", checks={"observe": check},
        )
        spec = project.root / "docs/specs/cost-baseline.md"
        config = project.root / ".ezpowers/config.json"
        state = project.root / ".ezpowers/state.json"
        project.commit_all()

        # Captured from the installed runtime at 15bb8e7 with the same inputs.
        graph_hash = "bcee443fd955f10f6304ad1ef33a1ed7c4c523ff00ac2e6cd3db598a42dfd048"
        spec_error = "spec document must contain exactly one managed JSON block"

        def validate(kind: str, path: pathlib.Path, errors: list[str], *,
                     activate: bool = False, changed: bool = False) -> None:
            rel = path.relative_to(project.root).as_posix()
            status = "FAIL" if errors else "PASS"
            code = 2 if errors else 0
            args = ("validate", f"--{kind}", rel, *(("--activate",) if activate else ()))
            payload = self.cli(project, *args, code=code)
            expected = {
                "status": status, kind: rel, "errors": errors,
                "activation": {"requested": activate, "applied": activate and not errors,
                               "changed": changed},
            }
            if kind == "plan":
                expected.update(
                    assurance_graph_sha256=None if errors else graph_hash,
                    task_waves=[] if errors else [["T1"]],
                )
                cost = payload.pop("cost")
                if errors:
                    self.assertIsNone(cost)
                else:
                    self.assertEqual(1, cost["occurrences"])
            self.assertEqual(expected, payload)
            text = run_cli(project.runtime, *args, cwd=project.root)
            self.assertEqual((code, f"EZPowers {status}: {'; '.join(errors) or '-'}\n", ""),
                             (text.returncode, text.stdout, text.stderr))

        validate("spec", spec, [])
        validate("plan", plan, [])
        validate("plan", plan, [], activate=True, changed=True)
        active = state.read_bytes()
        validate("plan", plan, [], activate=True)
        self.assertEqual(active, state.read_bytes())
        for path, invalid, errors in (
            (plan, "broken\n", [
                "plan document must contain exactly one managed JSON block",
                "plan.spec must name a project-local spec document",
                "plan schema_version must be 1, 2, or 3",
                "plan.tasks must be a non-empty array",
            ]),
            (spec, "broken\n", [spec_error, "task T1 references unknown criterion: AC-1"]),
            (config, "{}\n", ["config schema_version must be 1, 2, or 3"]),
        ):
            with self.subTest(invalid=path.name):
                original = path.read_bytes()
                path.write_text(invalid, encoding="utf-8")
                validate("spec", spec, [spec_error] if path == spec else [])
                validate("spec", spec, ["--activate requires --plan"], activate=True)
                validate("plan", plan, errors)
                validate("plan", plan, errors, activate=True)
                self.assertEqual(active, state.read_bytes())
                path.write_bytes(original)

        plan_args = ("--plan", plan.relative_to(project.root).as_posix())
        for args, keys in (
            (("trace", *plan_args),
             "assurance_graph_sha256 blocking_paths completion_status graph node_states plan primary_blocker status"),
            (("verify", *plan_args, "--all"),
             "assurance_graph assurance_graph_sha256 config_sha256 evidence_path execution finished_at "
             "installation installation_before plan_path plan_sha256 project_checks reasons run_id schema_version "
             "scope spec_path spec_sha256 started_at status tasks workspace workspace_before"),
            (("certify", *plan_args), "certificate_path fresh plan reasons status"),
            (("status",),
             "active_plan assurance_graph_sha256 certified fresh orphan_task_evidence primary_blocker reasons status "
             "task_evidence"),
        ):
            with self.subTest(command=args[0]):
                self.assertEqual(set(keys.split()), set(self.cli(project, *args)))


class AssuranceGraphV2Tests(unittest.TestCase):
    def make_project(self, root: pathlib.Path) -> RuntimeProject:
        project = RuntimeProject(root)
        install = project.install()
        self.assertEqual(0, install.returncode, install.stdout + install.stderr)
        return project

    def test_v2_dependency_validation_and_graph_hash_are_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            tasks = [
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [check_contract("one")],
                },
                {
                    "id": "T2",
                    "depends_on": ["T1"],
                    "criteria": ["AC-2"],
                    "checks": [check_contract("two")],
                },
            ]
            plan = write_v2_flow(project, tasks, slug="dag")
            project.commit_all()
            first = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan),
                "--json",
                cwd=project.root,
            )
            second = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, first.returncode, first.stdout + first.stderr)
            self.assertEqual(0, second.returncode, second.stdout + second.stderr)
            first_value = json.loads(first.stdout)
            second_value = json.loads(second.stdout)
            self.assertEqual(
                first_value["assurance_graph_sha256"],
                second_value["assurance_graph_sha256"],
            )
            self.assertEqual([["T1"], ["T2"]], first_value["task_waves"])

            original = {
                "schema_version": 2,
                "spec": "docs/specs/dag.md",
                "checks": {},
                "tasks": tasks,
            }
            invalid_variants = {
                "missing": lambda value: value["tasks"][1].pop("depends_on"),
                "duplicate": lambda value: value["tasks"][1].update(
                    {"depends_on": ["T1", "T1"]}
                ),
                "unknown": lambda value: value["tasks"][1].update(
                    {"depends_on": ["T9"]}
                ),
                "self": lambda value: value["tasks"][1].update(
                    {"depends_on": ["T2"]}
                ),
                "cycle": lambda value: (
                    value["tasks"][0].update({"depends_on": ["T2"]}),
                    value["tasks"][1].update({"depends_on": ["T1"]}),
                ),
            }
            for name, mutate in invalid_variants.items():
                with self.subTest(name=name):
                    candidate = json.loads(json.dumps(original))
                    mutate(candidate)
                    plan.write_text(
                        managed_block("plan", candidate), encoding="utf-8"
                    )
                    invalid = run_cli(
                        project.runtime,
                        "validate",
                        "--plan",
                        str(plan),
                        "--json",
                        cwd=project.root,
                    )
                    self.assertNotEqual(
                        0, invalid.returncode, invalid.stdout + invalid.stderr
                    )
                    self.assertTrue(json.loads(invalid.stdout)["errors"])

    def test_safe_checks_overlap_and_preserve_declaration_order(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            tasks = [
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [
                        check_contract("first", delay=0.3),
                        check_contract("second", delay=0.3),
                        check_contract("third", delay=0.3),
                    ],
                }
            ]
            plan = write_v2_flow(project, tasks, slug="parallel")
            project.commit_all()
            verify = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, verify.returncode, verify.stdout + verify.stderr)
            payload = json.loads(verify.stdout)
            self.assertEqual(2, payload["schema_version"])
            self.assertEqual(
                ["first", "second", "third"],
                [item["id"] for item in payload["tasks"][0]["checks"]],
            )
            self.assertTrue(
                any(wave["parallel"] for wave in payload["execution"]["waves"])
            )
            self.assertEqual(
                payload["assurance_graph_sha256"],
                hashlib.sha256(
                    (
                        json.dumps(
                            payload["assurance_graph"],
                            ensure_ascii=False,
                            indent=2,
                            sort_keys=True,
                        )
                        + "\n"
                    ).encode("utf-8")
                ).hexdigest(),
            )
            certify = run_cli(
                project.runtime,
                "certify",
                "--plan",
                str(plan),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, certify.returncode, certify.stdout + certify.stderr)
            certificate = json.loads(
                (
                    project.root
                    / json.loads(certify.stdout)["certificate_path"]
                ).read_text(encoding="utf-8")
            )
            self.assertEqual(2, certificate["schema_version"])
            self.assertEqual(
                payload["assurance_graph_sha256"],
                certificate["assurance_graph_sha256"],
            )

    def test_parallel_and_serial_outcomes_match_for_pass_fail_spawn_and_timeout(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            base_checks = [
                {
                    "id": "pass",
                    "argv": [sys.executable, "-c", "assert 2 + 2 == 4"],
                    "cwd": ".",
                    "timeout_seconds": 5,
                    "kind": "integration",
                },
                {
                    "id": "fail",
                    "argv": [sys.executable, "-c", "raise SystemExit(9)"],
                    "cwd": ".",
                    "timeout_seconds": 5,
                    "kind": "integration",
                },
                {
                    "id": "spawn",
                    "argv": ["ezpowers-missing-command-assurance-7f3a"],
                    "cwd": ".",
                    "timeout_seconds": 5,
                    "kind": "integration",
                },
                {
                    "id": "timeout",
                    "argv": [sys.executable, "-c", "import time; time.sleep(3)"],
                    "cwd": ".",
                    "timeout_seconds": 1,
                    "kind": "integration",
                },
            ]
            legacy = project.write_flow(
                base_checks,
                integration=True,
                slug="equivalence-v1",
            )
            v2_checks = [
                {
                    **check,
                    "concurrency": {"safe": True, "resource_locks": []},
                }
                for check in base_checks
            ]
            modern = write_v2_flow(
                project,
                [
                    {
                        "id": "T1",
                        "depends_on": [],
                        "criteria": ["AC-1"],
                        "checks": v2_checks,
                    }
                ],
                slug="equivalence-v2",
            )
            project.commit_all()
            serial = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(legacy),
                "--all",
                "--json",
                cwd=project.root,
            )
            parallel = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(modern),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(1, serial.returncode, serial.stdout + serial.stderr)
            self.assertEqual(1, parallel.returncode, parallel.stdout + parallel.stderr)

            def outcomes(payload: str) -> list[tuple]:
                return [
                    (
                        item["id"],
                        item["status"],
                        item["exit_code"],
                        item["timed_out"],
                        bool(item["spawn_error"]),
                        item["stdout_sha256"],
                    )
                    for item in json.loads(payload)["tasks"][0]["checks"]
                ]

            self.assertEqual(outcomes(serial.stdout), outcomes(parallel.stdout))

    def test_dependencies_order_execution_but_do_not_skip_after_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            tasks = [
                {
                    "id": "T2",
                    "depends_on": ["T1"],
                    "criteria": ["AC-2"],
                    "checks": [check_contract("downstream", exit_code=0)],
                },
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [check_contract("upstream", exit_code=7)],
                },
            ]
            plan = write_v2_flow(project, tasks, slug="failure-order")
            project.commit_all()
            verify = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(1, verify.returncode, verify.stdout + verify.stderr)
            payload = json.loads(verify.stdout)
            self.assertEqual(["T2", "T1"], [item["id"] for item in payload["tasks"]])
            by_task = {item["id"]: item for item in payload["tasks"]}
            self.assertEqual("FAIL", by_task["T1"]["checks"][0]["status"])
            self.assertEqual("PASS", by_task["T2"]["checks"][0]["status"])
            self.assertEqual(
                [0, 1],
                [
                    wave["task_wave"]
                    for wave in payload["execution"]["waves"]
                    if wave["phase"] == "task"
                ],
            )

    def test_parallel_workspace_mutation_lists_candidates_without_claiming_cause(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            writer = check_contract("writer", delay=0)
            writer["argv"] = [
                sys.executable,
                "-c",
                "from pathlib import Path; Path('mutation.txt').write_text('x')",
            ]
            tasks = [
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [writer, check_contract("reader", delay=0.2)],
                }
            ]
            plan = write_v2_flow(project, tasks, slug="workspace-mutation")
            project.commit_all()
            verify = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(1, verify.returncode, verify.stdout + verify.stderr)
            payload = json.loads(verify.stdout)
            self.assertIn("workspace changed during verification", payload["reasons"])
            self.assertEqual("not-proven", payload["workspace_mutation_causality"])
            self.assertEqual(
                sorted(item["node_id"] for item in payload["tasks"][0]["checks"]),
                payload["parallel_workspace_mutation_candidates"],
            )

    def test_resource_locks_unsafe_barriers_and_duplicate_occurrences(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            repeated = check_contract("repeated", delay=0.1)
            tasks = [
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [
                        check_contract("locked-a", locks=["shared"]),
                        check_contract("locked-b", locks=["shared"]),
                        "repeated",
                        "repeated",
                        check_contract("barrier", safe=False),
                    ],
                }
            ]
            plan = write_v2_flow(
                project,
                tasks,
                slug="locks",
                checks={"repeated": repeated},
            )
            project.commit_all()
            verify = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, verify.returncode, verify.stdout + verify.stderr)
            payload = json.loads(verify.stdout)
            waves = payload["execution"]["waves"]
            node_batches = [set(wave["node_ids"]) for wave in waves]
            locked_nodes = {
                item["node_id"]
                for item in payload["tasks"][0]["checks"]
                if item["id"] in {"locked-a", "locked-b"}
            }
            self.assertFalse(any(locked_nodes.issubset(batch) for batch in node_batches))
            repeated_results = [
                item for item in payload["tasks"][0]["checks"] if item["id"] == "repeated"
            ]
            self.assertEqual(2, len(repeated_results))
            self.assertEqual(2, len({item["node_id"] for item in repeated_results}))
            self.assertEqual(4, len({item["stdout_log"] for item in repeated_results for _ in (0,)} | {item["stderr_log"] for item in repeated_results}))
            barrier = next(
                item for item in payload["tasks"][0]["checks"] if item["id"] == "barrier"
            )
            self.assertTrue(
                any(wave["node_ids"] == [barrier["node_id"]] for wave in waves)
            )

    def test_required_checks_run_after_tasks_and_task_scope_ignores_dependencies(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            configure_required_checks(
                project,
                {
                    "required-a": check_contract("required-a"),
                    "required-b": check_contract("required-b"),
                },
                ["required-a", "required-b"],
            )
            tasks = [
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [check_contract("dependency")],
                },
                {
                    "id": "T2",
                    "depends_on": ["T1"],
                    "criteria": ["AC-2"],
                    "checks": [check_contract("selected")],
                },
            ]
            plan = write_v2_flow(project, tasks, slug="scope")
            project.commit_all()
            task_only = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--task",
                "T2",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, task_only.returncode, task_only.stdout + task_only.stderr)
            task_value = json.loads(task_only.stdout)
            self.assertEqual(["T2"], [item["id"] for item in task_value["tasks"]])
            self.assertEqual([], task_value["project_checks"])
            self.assertTrue(
                all(
                    wave["task_wave"] is None
                    for wave in task_value["execution"]["waves"]
                )
            )

            all_scope = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, all_scope.returncode, all_scope.stdout + all_scope.stderr)
            phases = [wave["phase"] for wave in json.loads(all_scope.stdout)["execution"]["waves"]]
            self.assertEqual("required", phases[-1])
            self.assertNotIn("task", phases[phases.index("required") :])

    def test_trace_is_log_free_and_graph_tampering_blocks_certification(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = self.make_project(pathlib.Path(temp_dir))
            tasks = [
                {
                    "id": "T1",
                    "depends_on": [],
                    "criteria": ["AC-1"],
                    "checks": [check_contract("traceable")],
                }
            ]
            plan = write_v2_flow(project, tasks, slug="trace")
            project.commit_all()
            activate = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan),
                "--activate",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, activate.returncode, activate.stdout + activate.stderr)
            trace = run_cli(
                project.runtime,
                "trace",
                "--plan",
                str(plan),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, trace.returncode, trace.stdout + trace.stderr)
            trace_value = json.loads(trace.stdout)
            self.assertTrue(trace_value["blocking_paths"])
            self.assertIsNotNone(trace_value["primary_blocker"])
            self.assertNotIn('"argv"', trace.stdout)
            self.assertNotIn(".stdout.log", trace.stdout)
            self.assertEqual(
                sorted(node["id"] for node in trace_value["graph"]["nodes"]),
                [node["id"] for node in trace_value["graph"]["nodes"]],
            )
            status = json.loads(
                run_cli(project.runtime, "status", "--json", cwd=project.root).stdout
            )
            self.assertEqual(
                trace_value["assurance_graph_sha256"],
                status["assurance_graph_sha256"],
            )
            self.assertIsNotNone(status["primary_blocker"])

            verify = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, verify.returncode, verify.stdout + verify.stderr)
            evidence_path = project.root / json.loads(verify.stdout)["evidence_path"]
            evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
            evidence["assurance_graph"]["nodes"][0]["type"] = "tampered"
            evidence_path.write_text(
                json.dumps(evidence, ensure_ascii=False, indent=2, sort_keys=True)
                + "\n",
                encoding="utf-8",
            )
            rehash_evidence(project, evidence_path)
            certify = run_cli(
                project.runtime,
                "certify",
                "--plan",
                str(plan),
                "--json",
                cwd=project.root,
            )
            self.assertNotEqual(0, certify.returncode, certify.stdout + certify.stderr)
            self.assertIn(
                "assurance graph",
                " ".join(json.loads(certify.stdout)["reasons"]).lower(),
            )


if __name__ == "__main__":
    unittest.main()
