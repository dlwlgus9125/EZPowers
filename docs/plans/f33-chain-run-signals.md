# F33 implementation plan

> Retired on 2026-12-23 with the harness chain by
> [ADR 0020](../decisions/0020-retire-the-harness-chain.md). Kept as the record of
> its release.

## Goal and constraints

Give a harness-chain run the usage line, the status fields, the one-time
`FAILED` notice on Claude Code, and the problem report decided in ADR 0016.
Preserve the limits and what each counter counts, the receipt schema, the
gates, the verdict, both hosts' continuation authority, every Codex hook
response, the fail-safe hook, the standard-library-only runtime with its
Python 3.10 floor, and the host minimum versions. Architecture input:
`docs/reference/architecture.md` and
`docs/decisions/0016-chain-run-signals.md` (decisions D33-1 to D33-5 in the
spec).

## Ordered slices

1. Add tests that fail on the current runtime for the usage line, the status
   fields, the notice, the report command, and the blocker-review rubric, and
   change the two tests that compared a Stop reason with the next action.
2. Change the Stop answer and `chain run status`.
3. Add `chain run report` and the rubric list.
4. Add a phrase test for the contract, the architecture artifact, the ADR, and
   the skill, then write the two skill sentences.

Expected files are `scripts/ezpowers.py`, `tests/test_harness_chain.py`,
`tests/test_v5_workflow_surface.py`, and the `harness-chain` skill and contract.

No task authorises a change to a limit, a counter's meaning, a receipt, a
gate, the verdict, a Codex hook response, a reviewer persona, model selection,
an external service, or a mutable task-state machine.

## Risks

The notice is proven against a response shape recorded from a non-interactive
Claude Code 2.1.337 run. A real-host comparison on the changed runtime is a
recorded manual step, not a plan check, because it needs a model call. The
local interpreter is newer than the 3.10 floor, so only APIs available in 3.10
may be used.

<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/f33-chain-run-signals.md",
  "checks": {
    "chain-and-planning-tests": {
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_harness_chain",
        "tests.test_planning_profile"
      ],
      "cwd": ".",
      "timeout_seconds": 3600,
      "kind": "e2e",
      "concurrency": {
        "safe": false,
        "resource_locks": []
      }
    },
    "guidance-surface-tests": {
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_v5_workflow_surface",
        "tests.test_frontend_design_readiness"
      ],
      "cwd": ".",
      "timeout_seconds": 300,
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
      "criteria": [
        "AC-1",
        "AC-2",
        "AC-3"
      ],
      "checks": [
        "chain-and-planning-tests"
      ]
    },
    {
      "id": "T2",
      "depends_on": [
        "T1"
      ],
      "criteria": [
        "AC-4",
        "AC-5"
      ],
      "checks": [
        "chain-and-planning-tests"
      ]
    },
    {
      "id": "T3",
      "depends_on": [
        "T1"
      ],
      "criteria": [
        "AC-6"
      ],
      "checks": [
        "guidance-surface-tests"
      ]
    }
  ]
}
```
<!-- ezpowers:plan:end -->
