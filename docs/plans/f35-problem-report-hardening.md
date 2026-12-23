# F35 implementation plan

> Retired on 2026-12-23 with the harness chain by
> [ADR 0020](../decisions/0020-retire-the-harness-chain.md). Kept as the record of
> its release.

## Goal and constraints

Let the frozen-file guard tell the literal reason of a `chain run report` call
from a command, quote recorded problems as data in the `blocker-review`
rubric, and keep that rubric within the size the host delivers whole, as
decided in ADR 0017, and release the result as 5.14.1. Preserve the stored
bounds of a report, the report command and its acknowledgment, every other
rubric, every write the guard denies today, the limits, gates, receipts, and
verdict, every Codex hook response, the fail-safe hook, the
standard-library-only runtime with its Python 3.10 floor, and the host minimum
versions. Architecture input: `docs/reference/architecture.md` and
`docs/decisions/0017-problem-report-hardening.md` (decisions D35-1 to D35-4 in
the spec).

## Ordered slices

1. Add guard cases that fail on the current runtime (a literal reason that
   names a frozen file next to a write word) and cases that must stay denied
   (the reason as data for another command, a write after the report call, a
   reason that can expand).
2. Add rubric tests that fail on the current runtime for the quoting, the
   adversarial reason, the size bound, and the unchanged state after a status
   call, and change the two tests that compared the old list lines.
3. Change the guard and the rubric.
4. Add a phrase test for the contract, the architecture artifact, the ADR, and
   the skill, then write the skill sentence.
5. Move the live manifest to 5.14.1, update the release surfaces, and stamp
   the manifest last.

Expected files are `scripts/ezpowers.py`, `tests/test_harness_chain.py`,
`tests/test_v5_workflow_surface.py`, the `harness-chain` skill and contract,
and the release surfaces.

No task authorises a change to the stored bounds of a report, another guard
rule, another rubric, a limit, a receipt, a gate, the verdict, a Codex hook
response, a reviewer persona, model selection, an external service, or a
mutable task-state machine.

## Risks

The guard cases prove the listed command shapes, not every shell form. The
size bound is proven against the hook answer; what a reviewer on a real host
receives is a recorded manual step, not a plan check, because it needs a model
call. The local interpreter is newer than the 3.10 floor, so only APIs
available in 3.10 may be used.

<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/f35-problem-report-hardening.md",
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
    },
    "release-surface-tests": {
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_codex_plugin_discovery",
        "tests.test_harness_kit_distribution",
        "tests.test_repo_check"
      ],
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
      "criteria": [
        "AC-1"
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
        "AC-2",
        "AC-3"
      ],
      "checks": [
        "chain-and-planning-tests"
      ]
    },
    {
      "id": "T3",
      "depends_on": [
        "T2"
      ],
      "criteria": [
        "AC-4"
      ],
      "checks": [
        "guidance-surface-tests"
      ]
    },
    {
      "id": "T4",
      "depends_on": [
        "T3"
      ],
      "criteria": [
        "AC-5"
      ],
      "checks": [
        "release-surface-tests"
      ]
    }
  ]
}
```
<!-- ezpowers:plan:end -->
