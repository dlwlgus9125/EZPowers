# F31 implementation plan

## Goal and constraints

Give the ordinary completion adapter the session baseline, the session rule,
the next command, and the removal option decided in ADR 0015. Preserve the
completion verdict, status, evidence, freshness, certification, the chain
hooks, what Codex blocks, the standard-library-only runtime with its Python
3.10 floor, and the host minimum versions. Architecture input:
`docs/reference/architecture.md` and
`docs/decisions/0015-session-scoped-completion-hook.md` (decisions D31-1 to
D31-5 in the spec).

## Ordered slices

1. Add tests that fail on the current runtime for the session rule, the
   baseline rules, the next command, and the installer entries, using the
   SessionStart and Stop payload shapes recorded from the live host.
2. Change the adapter: dispatch on the event name, store the baseline digest
   as an exclusively created file under the Git directory, compare at Stop,
   and append the next command.
3. Change the installer: completion ownership that excludes chain entries, the
   owned SessionStart entry, its addition on refresh, `--disable-hooks`, and
   removal of the owned SessionStart entry when a chain is applied for the
   host.
4. Add a phrase test for the contracts, the architecture artifact, and the
   ADR.

Expected files are `scripts/ezpowers.py`, `tests/test_ezpowers_runtime.py`,
`tests/test_harness_chain.py`, `tests/test_planning_profile.py` when the
planning case needs its fixtures, `tests/test_v5_workflow_surface.py`, and the
verification and setup contracts.

No task authorises a change to the completion verdict, evidence, freshness,
certification, what the chain hooks do at runtime, a reviewer persona, model
selection, an external service, or a mutable task-state machine. The only
chain change is which owned completion entries `chain config apply` removes.

## Risks

The session rule is proven against payloads recorded from non-interactive runs
and one Paseo agent. A real-host comparison on the changed runtime is a
recorded manual step, not a plan check, because it needs a model call. The
local interpreter is newer than the 3.10 floor, so only APIs available in 3.10
may be used.

<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/f31-session-scoped-completion-hook.md",
  "checks": {
    "completion-hook-tests": {
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_ezpowers_runtime"
      ],
      "cwd": ".",
      "timeout_seconds": 1800,
      "kind": "e2e",
      "concurrency": {
        "safe": false,
        "resource_locks": []
      }
    },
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
        "AC-3",
        "AC-4",
        "AC-5"
      ],
      "checks": [
        "completion-hook-tests",
        "chain-and-planning-tests"
      ]
    },
    {
      "id": "T2",
      "depends_on": [
        "T1"
      ],
      "criteria": [
        "AC-7"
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
