# F34 implementation plan

## Goal and constraints

Put the recorded reason beside the rules of `execute`, `harness-chain`, and
`setup` that have one, remove the hypothesis count, ranking, and inspection
order from `diagnose`, reword the check sentence of `execute`, write the audit
record, and release the result with F33 as 5.14.0. Preserve every rule, limit,
gate, schema, and the skill catalog of fifteen plugin and thirteen project
skills.

## Ordered slices

1. Build the rule table: every prohibition of the four skills, the reason
   beside it if any, and the recorded reason with its source.
2. Add phrase tests that fail on the current wording.
3. Edit the four skills. A rule sentence stays as written; the reason is one
   added clause, written once where several rules share it.
4. Write the audit record and link it from `docs/INDEX.md`.
5. After F33 is complete, move the live manifest to 5.14.0, update the release
   surfaces, and stamp the manifest last.

Expected files are the four skills, `tests/test_v5_workflow_surface.py`, the
audit record, product documents, and the release surfaces.

No task authorises a runtime change, a schema field, a new skill, a changed
rule, or a reason that no decision record, contract, or changelog entry
states.

## Risks

A phrase test proves the wording is present and consistent, not that a model
follows it. The before and after sessions on real hosts are recorded manual
observations, not plan checks, because they need model calls.

<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/f34-skill-rule-reasons.md",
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
      "criteria": ["AC-1", "AC-2", "AC-3", "AC-4"],
      "checks": ["guidance-surface-tests"]
    },
    {
      "id": "T2",
      "depends_on": ["T1"],
      "criteria": ["AC-5"],
      "checks": ["release-surface-tests"]
    }
  ]
}
```
<!-- ezpowers:plan:end -->
