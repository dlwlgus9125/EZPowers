import hashlib
import json
import pathlib
import re
import sys
import tempfile
import unittest

from tests.test_ezpowers_runtime import (
    RuntimeProject,
    completion_hook,
    stop_event,
    managed_block,
    run_cli,
)


def check_contract(check_id: str, code: str) -> dict:
    return {
        "id": check_id,
        "argv": [sys.executable, "-c", code],
        "cwd": ".",
        "timeout_seconds": 30,
        "kind": "integration",
        "concurrency": {"safe": False, "resource_locks": []},
    }


def write_planning_flow(
    project: RuntimeProject,
    *,
    slug: str,
    criteria: list[str],
    checks: dict[str, dict],
    tasks: list[dict],
    inputs: list[dict],
    deliverables: list[dict],
) -> pathlib.Path:
    spec_path = project.root / "docs" / "specs" / f"{slug}.md"
    plan_path = project.root / "docs" / "plans" / f"{slug}.md"
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    spec = {
        "schema_version": 1,
        "design_context": {
            "required": False,
            "reason": "The planning fixture has no user interface.",
        },
        "criteria": [
            {
                "id": criterion_id,
                "requirement_id": f"R-{criterion_id}",
                "claim": f"Planning deliverable {criterion_id} is validated by a real command.",
                "verify_type": "integration",
                "integration": True,
            }
            for criterion_id in criteria
        ],
    }
    plan = {
        "schema_version": 3,
        "spec": f"docs/specs/{slug}.md",
        "inputs": inputs,
        "deliverables": deliverables,
        "checks": checks,
        "tasks": tasks,
    }
    spec_path.write_text(managed_block("spec", spec), encoding="utf-8")
    plan_path.write_text(managed_block("plan", plan), encoding="utf-8")
    return plan_path


def planning_project(root: pathlib.Path) -> RuntimeProject:
    project = RuntimeProject(root)
    installed = project.install("--project-profile", "planning")
    if installed.returncode != 0:
        raise AssertionError(installed.stdout + installed.stderr)
    return project


class PlanningProfileRuntimeTests(unittest.TestCase):
    def test_completion_session_detects_ignored_deliverable_change(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = planning_project(pathlib.Path(temp_dir))
            (project.root / ".gitignore").write_text("deliverables/\n.ezpowers/evidence/\n", encoding="utf-8")
            output = project.root / "deliverables" / "report.md"
            output.parent.mkdir()
            output.write_text("report\n", encoding="utf-8")
            plan = write_planning_flow(project, slug="hook", criteria=["AC-1"], checks={"check": check_contract("check", "from pathlib import Path; assert Path('deliverables/report.md').is_file()")}, tasks=[{"id": "T1", "depends_on": [], "criteria": ["AC-1"], "checks": ["check"]}], inputs=[], deliverables=[{"id": "report", "paths": ["deliverables/report.md"], "criteria": ["AC-1"], "input_ids": [], "review": {"mode": "direct", "checks": []}}])
            project.commit_all()
            proc = run_cli(project.runtime, "verify", "--plan", str(plan), "--all", "--json", cwd=project.root)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            start = {"hook_event_name": "SessionStart", "source": "startup", "session_id": "planning"}
            self.assertEqual(json.loads(completion_hook(project, "claude", start).stdout), {})
            output.write_text("changed\n", encoding="utf-8")
            self.assertEqual(json.loads(completion_hook(project, "claude", stop_event(project, session_id="planning")).stdout).get("decision"), "block")

    def test_setup_selects_and_explicitly_migrates_the_project_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            installed = project.install()
            self.assertEqual(0, installed.returncode, installed.stdout + installed.stderr)
            config_path = project.root / ".ezpowers" / "config.json"
            software_bytes = config_path.read_bytes()
            software = json.loads(software_bytes)
            self.assertEqual(2, software["schema_version"])
            self.assertNotIn("project_profile", software)

            unchanged = project.install("--project-profile", "software")
            self.assertEqual(0, unchanged.returncode, unchanged.stdout + unchanged.stderr)
            self.assertEqual(software_bytes, config_path.read_bytes())

            state_path = project.root / ".ezpowers" / "state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["latest_evidence"]["all"] = {"path": "old", "sha256": "0" * 64}
            state["latest_certificate"] = {"path": "old", "sha256": "1" * 64}
            state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

            migrated = project.install("--project-profile", "planning")
            self.assertEqual(0, migrated.returncode, migrated.stdout + migrated.stderr)
            planning = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(3, planning["schema_version"])
            self.assertEqual("planning", planning["project_profile"])
            migrated_state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertIsNone(migrated_state["latest_evidence"]["all"])
            self.assertIsNone(migrated_state["latest_certificate"])

            back = project.install("--project-profile", "software")
            self.assertEqual(0, back.returncode, back.stdout + back.stderr)
            software_v3 = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(3, software_v3["schema_version"])
            self.assertEqual("software", software_v3["project_profile"])

    def test_planning_contract_fails_closed_and_rejects_unsafe_or_ambiguous_paths(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = planning_project(pathlib.Path(temp_dir))
            input_path = project.root / "inputs" / "source.xlsx"
            input_path.parent.mkdir(parents=True)
            input_path.write_bytes(b"\x00planning-input\xff")
            output_path = project.root / "deliverables" / "report.md"
            output_path.parent.mkdir(parents=True)
            output_path.write_text("report\n", encoding="utf-8")
            plan_path = write_planning_flow(
                project,
                slug="contract",
                criteria=["AC-1"],
                checks={
                    "inspect": check_contract(
                        "inspect",
                        "from pathlib import Path; assert Path('deliverables/report.md').is_file()",
                    )
                },
                tasks=[
                    {
                        "id": "T1",
                        "depends_on": [],
                        "criteria": ["AC-1"],
                        "checks": ["inspect"],
                    }
                ],
                inputs=[{"id": "source", "path": "inputs/source.xlsx"}],
                deliverables=[
                    {
                        "id": "report",
                        "paths": ["deliverables/report.md"],
                        "criteria": ["AC-1"],
                        "input_ids": ["source"],
                        "review": {"mode": "direct", "checks": []},
                    }
                ],
            )
            valid = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)

            match = re.search(
                r"```json\s*(\{.*?\})\s*```",
                plan_path.read_text(encoding="utf-8"),
                re.DOTALL,
            )
            self.assertIsNotNone(match)
            value = json.loads(match.group(1))
            value["schema_version"] = 2
            plan_path.write_text(managed_block("plan", value), encoding="utf-8")
            mismatch = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )
            self.assertNotEqual(0, mismatch.returncode)
            self.assertIn("requires plan schema_version 3", mismatch.stdout)

            value["schema_version"] = 3
            value["inputs"][0]["path"] = "../source.xlsx"
            value["deliverables"][0]["paths"] = ["inputs/source.xlsx"]
            plan_path.write_text(managed_block("plan", value), encoding="utf-8")
            unsafe = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )
            self.assertNotEqual(0, unsafe.returncode)
            self.assertIn("safe project product path", unsafe.stdout)

    def test_verify_binds_binary_inputs_ignored_outputs_trace_and_certificate(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = planning_project(pathlib.Path(temp_dir))
            (project.root / ".gitignore").write_text(
                "__pycache__/\n*.py[cod]\ndeliverables/\n.ezpowers/evidence/\n",
                encoding="utf-8",
            )
            input_path = project.root / "inputs" / "source.xlsx"
            input_path.parent.mkdir(parents=True)
            input_path.write_bytes(b"PK\x03\x04\x00\xffinput")
            md_path = project.root / "deliverables" / "brief.md"
            xlsx_path = project.root / "deliverables" / "budget.xlsx"
            md_path.parent.mkdir(parents=True)
            md_path.write_text("# Brief\n", encoding="utf-8")
            xlsx_path.write_bytes(b"PK\x03\x04budget")
            checks = {
                "md-check": check_contract(
                    "md-check",
                    "from pathlib import Path; assert Path('deliverables/brief.md').read_text(encoding='utf-8').startswith('# Brief')",
                ),
                "xlsx-inspect": check_contract(
                    "xlsx-inspect",
                    "from pathlib import Path; data=Path('deliverables/budget.xlsx').read_bytes(); assert data.startswith(b'PK'); print('budget rows inspected')",
                ),
            }
            plan_path = write_planning_flow(
                project,
                slug="evidence",
                criteria=["AC-1", "AC-2"],
                checks=checks,
                tasks=[
                    {
                        "id": "T1",
                        "depends_on": [],
                        "criteria": ["AC-1"],
                        "checks": ["md-check"],
                    },
                    {
                        "id": "T2",
                        "depends_on": ["T1"],
                        "criteria": ["AC-2"],
                        "checks": ["xlsx-inspect"],
                    },
                ],
                inputs=[{"id": "source", "path": "inputs/source.xlsx"}],
                deliverables=[
                    {
                        "id": "brief",
                        "paths": ["deliverables/brief.md"],
                        "criteria": ["AC-1"],
                        "input_ids": ["source"],
                        "review": {"mode": "direct", "checks": []},
                    },
                    {
                        "id": "budget",
                        "paths": ["deliverables/budget.xlsx"],
                        "criteria": ["AC-2"],
                        "input_ids": ["source"],
                        "review": {"mode": "inspected", "checks": ["xlsx-inspect"]},
                    },
                ],
            )
            project.commit_all()

            validated = run_cli(
                project.runtime,
                "validate",
                "--plan",
                str(plan_path),
                "--activate",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, validated.returncode, validated.stdout + validated.stderr)
            validation = json.loads(validated.stdout)
            self.assertRegex(validation["assurance_graph_sha256"], r"^[0-9a-f]{64}$")

            verified = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan_path),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, verified.returncode, verified.stdout + verified.stderr)
            evidence = json.loads(verified.stdout)
            self.assertEqual(3, evidence["schema_version"])
            self.assertEqual("planning", evidence["project_profile"])
            self.assertEqual(hashlib.sha256(input_path.read_bytes()).hexdigest(), evidence["artifacts"]["inputs"][0]["sha256"])
            self.assertEqual(2, len(evidence["artifacts"]["deliverables"]))

            trace = run_cli(
                project.runtime,
                "trace",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, trace.returncode, trace.stdout + trace.stderr)
            trace_value = json.loads(trace.stdout)
            self.assertEqual("planning", trace_value["project_profile"])
            self.assertEqual(2, trace_value["graph"]["schema_version"])
            self.assertEqual("planning", trace_value["graph"]["project_profile"])
            node_types = {node["type"] for node in trace_value["graph"]["nodes"]}
            self.assertTrue({"input", "deliverable"}.issubset(node_types))
            self.assertIn(
                "review:artifact-review",
                {item["id"] for item in trace_value["node_states"]},
            )

            certified = run_cli(
                project.runtime,
                "certify",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, certified.returncode, certified.stdout + certified.stderr)
            status = run_cli(project.runtime, "status", "--json", cwd=project.root)
            self.assertEqual("CERTIFIED", json.loads(status.stdout)["status"])

            xlsx_path.write_bytes(b"PK\x03\x04tampered")
            stale = run_cli(project.runtime, "status", "--json", cwd=project.root)
            stale_value = json.loads(stale.stdout)
            self.assertEqual("STALE", stale_value["status"])
            self.assertIn("declared planning artifacts changed", " ".join(stale_value["reasons"]))

    def test_verify_rejects_missing_or_check_mutated_deliverables(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = planning_project(pathlib.Path(temp_dir))
            (project.root / ".gitignore").write_text(
                "deliverables/\n.ezpowers/evidence/\n",
                encoding="utf-8",
            )
            input_path = project.root / "inputs" / "source.bin"
            input_path.parent.mkdir(parents=True)
            input_path.write_bytes(b"source")
            output_path = project.root / "deliverables" / "result.bin"
            plan_path = write_planning_flow(
                project,
                slug="mutation",
                criteria=["AC-1"],
                checks={
                    "mutator": check_contract(
                        "mutator",
                        "from pathlib import Path; Path('deliverables/result.bin').write_bytes(b'changed')",
                    )
                },
                tasks=[
                    {
                        "id": "T1",
                        "depends_on": [],
                        "criteria": ["AC-1"],
                        "checks": ["mutator"],
                    }
                ],
                inputs=[{"id": "source", "path": "inputs/source.bin"}],
                deliverables=[
                    {
                        "id": "result",
                        "paths": ["deliverables/result.bin"],
                        "criteria": ["AC-1"],
                        "input_ids": ["source"],
                        "review": {"mode": "direct", "checks": []},
                    }
                ],
            )
            project.commit_all()
            missing = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan_path),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertNotEqual(0, missing.returncode)
            self.assertIn("does not exist", missing.stdout)

            output_path.parent.mkdir(parents=True)
            output_path.write_bytes(b"before")
            mutated = run_cli(
                project.runtime,
                "verify",
                "--plan",
                str(plan_path),
                "--all",
                "--json",
                cwd=project.root,
            )
            self.assertNotEqual(0, mutated.returncode)
            self.assertIn("declared planning artifacts changed during verification", mutated.stdout)


class PlanningProfileReuseTests(unittest.TestCase):
    def test_reuse_key_binds_the_declared_artifact_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir, tempfile.TemporaryDirectory() as outside:
            project = planning_project(pathlib.Path(temp_dir))
            counter = pathlib.Path(outside) / "md-check.count"

            def count() -> int:
                if not counter.exists():
                    return 0
                return len(counter.read_text(encoding="utf-8").splitlines())

            (project.root / ".gitignore").write_text(
                "__pycache__/\n*.py[cod]\ndeliverables/\n.ezpowers/evidence/\n",
                encoding="utf-8",
            )
            input_path = project.root / "inputs" / "source.txt"
            input_path.parent.mkdir(parents=True)
            input_path.write_text("source one\n", encoding="utf-8")
            brief = project.root / "deliverables" / "brief.md"
            brief.parent.mkdir(parents=True)
            brief.write_text("# Brief\n", encoding="utf-8")
            (project.root / "tools").mkdir()
            (project.root / "tools" / "rules.cfg").write_text("strict\n", encoding="utf-8")
            (project.root / "notes.txt").write_text("one\n", encoding="utf-8")
            md_check = {
                "id": "md-check",
                "argv": [
                    sys.executable,
                    "-c",
                    "import pathlib, sys; "
                    "handle = pathlib.Path(sys.argv[1]).open('a', encoding='utf-8'); "
                    "handle.write('run\\n'); handle.close(); "
                    "assert pathlib.Path('deliverables/brief.md')"
                    ".read_text(encoding='utf-8').startswith('# Brief')",
                    str(counter),
                ],
                "cwd": ".",
                "timeout_seconds": 30,
                "kind": "integration",
                "concurrency": {"safe": False, "resource_locks": []},
                "reuse": {"paths": ["tools/**"]},
            }
            plan_path = write_planning_flow(
                project,
                slug="reuse",
                criteria=["AC-1"],
                checks={"md-check": md_check},
                tasks=[
                    {
                        "id": "T1",
                        "depends_on": [],
                        "criteria": ["AC-1"],
                        "checks": ["md-check"],
                    }
                ],
                inputs=[{"id": "source", "path": "inputs/source.txt"}],
                deliverables=[
                    {
                        "id": "brief",
                        "paths": ["deliverables/brief.md"],
                        "criteria": ["AC-1"],
                        "input_ids": ["source"],
                        "review": {"mode": "direct", "checks": []},
                    }
                ],
            )
            project.commit_all()

            def verify(expected_count: int, expected_mode: str, label: str) -> dict:
                result = run_cli(
                    project.runtime,
                    "verify",
                    "--plan",
                    str(plan_path),
                    "--all",
                    "--json",
                    cwd=project.root,
                )
                self.assertEqual(0, result.returncode, label + result.stdout + result.stderr)
                payload = json.loads(result.stdout)
                self.assertEqual(expected_count, count(), label)
                self.assertEqual(
                    expected_mode,
                    payload["tasks"][0]["checks"][0]["reuse"]["mode"],
                    label,
                )
                return payload

            verify(1, "executed", "cold")
            verify(1, "carried", "unchanged")
            (project.root / "notes.txt").write_text("two\n", encoding="utf-8")
            verify(1, "carried", "edit outside the declared artifacts")
            brief.write_text("# Brief\n\nMore detail.\n", encoding="utf-8")
            verify(2, "executed", "edit a Git-ignored deliverable")
            verify(2, "carried", "unchanged after the deliverable edit")
            input_path.write_text("source two\n", encoding="utf-8")
            verify(3, "executed", "edit a declared input")
            carried = verify(3, "carried", "unchanged after the input edit")
            self.assertEqual(3, carried["schema_version"])

            certified = run_cli(
                project.runtime,
                "certify",
                "--plan",
                str(plan_path),
                "--json",
                cwd=project.root,
            )
            self.assertEqual(0, certified.returncode, certified.stdout + certified.stderr)
            certificate = json.loads(
                (project.root / json.loads(certified.stdout)["certificate_path"]).read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(1, len(certificate["reuse"]["carried"]))


if __name__ == "__main__":
    unittest.main()
