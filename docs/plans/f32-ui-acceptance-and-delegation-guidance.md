# F32 implementation plan

## Goal and constraints

Add the UI acceptance rules to `spec` and `prepare-execute`, the delegation
rule to `execute`, and release them with F31 as 5.13.0. Preserve the runtime,
every schema, the chain receipts, the skill catalog of fifteen plugin and
thirteen project skills, and the host as the owner of subagents and review.

## Ordered slices

1. Add phrase tests that fail on the current wording.
2. Edit `skills/spec/SKILL.md`, `docs/reference/spec-contract.md`,
   `skills/prepare-execute/SKILL.md`, `docs/reference/plan-contract.md`, and
   `skills/execute/SKILL.md`.
3. After F31 is complete, move the live manifest to 5.13.0, update the release
   surfaces, and stamp the manifest last.

Expected files are the five named above, `tests/test_v5_workflow_surface.py`,
product documents, and the release surfaces.

No task authorises a runtime change, a schema field, a new skill, a reviewer
persona, model selection, or a mutable task-state machine.

## Risks

A phrase test proves the wording is present and consistent, not that a model
follows it. One real `spec` invocation on a UI request is a recorded manual
observation, not a plan check, because it needs a model call.

<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/f32-ui-acceptance-and-delegation-guidance.md",
  "checks": {
    "guidance-surface-tests": {
      "argv": ["python", "-m", "unittest", "tests.test_v5_workflow_surface", "tests.test_frontend_design_readiness"],
      "cwd": ".",
      "timeout_seconds": 300,
      "kind": "smoke",
      "concurrency": {
        "safe": false,
        "resource_locks": []
      }
    },
    "release-surface-tests": {
      "argv": ["python", "-m", "unittest", "tests.test_codex_plugin_discovery", "tests.test_harness_kit_distribution", "tests.test_repo_check"],
      "cwd": ".",
      "timeout_seconds": 600,
      "kind": "smoke",
      "concurrency": {
        "safe": false,
        "resource_locks": []
      }
    }
  },
  "tasks": [
    {
      "id": "T1",
      "depends_on": [],
      "criteria": ["AC-1", "AC-2", "AC-3"],
      "checks": ["guidance-surface-tests"]
    },
    {
      "id": "T2",
      "depends_on": ["T1"],
      "criteria": ["AC-4"],
      "checks": ["release-surface-tests"]
    }
  ]
}
```
<!-- ezpowers:plan:end -->
