# F36 implementation plan

## Goal and constraints

Show the cost of one all-scope run in `validate --plan --json`, document when
a check of a pinned commit may reuse a PASS, and release both in EZPowers
5.15.0. Use the design recorded in `docs/reference/architecture.md` and
`docs/decisions/0018-pinned-commit-reuse-and-verification-cost.md`. Keep the
installed runtime self-contained on Python 3.10+ with the standard library.
The release preserves v5.14.1 compatibility for reuse, certification,
freshness, the evidence and state formats, graph hashes, the text CLI, and
the harness chain. Check authors remain responsible for the inputs they
declare. Cost is informational and derives from the plan, config, and
existing ordinary verification evidence.

## T1 — Hold the existing pinned and shared check behavior

- **Work.** Extend `ReuseFixture` with a scratch SHA-1 repository case. Commit
  two versions of a file with distinct contents and use a selected check
  script that reads the expected content using `git show <sha>:<path>`. Put
  the full pin in a selected tracked file. Verify all scope, commit a change
  only to an unselected file, verify again, and certify that result. Then
  change the selected pin to the second commit and verify again. Exercise a
  second variant with the full pin in argv and change only that pin in the
  check contract. In independent cases, verify one plan and then another
  that uses the same reuse-declared named config check. Exercise the implicit
  switch by `verify` and the explicit switch by `validate --activate`. In
  each case also use the same argv under a different, plan-local id.
- **Files.** `tests/test_check_reuse.py`.
- **Done.** The unrelated commit yields a carried entry and no new process
  start. Each pin change starts a process and reads the newly named object.
  Certification of the carried all-scope run succeeds and records the
  source run. Both switches carry the config check and start the process for
  the plan-local id.
- **Verify.** `check-reuse-tests` runs the real installed CLI against the Git
  fixture and compares evidence and certificate to the file contents and a
  process-start counter outside the project. The cases characterize behavior
  already present in the 5.14.1 baseline. **AC-1, AC-2.**

## T2 — Report all-scope cost and the latest executed durations

- **Work.** In `_validate_command`, use the validated `Flow` to add `cost`
  only to plan JSON output, with and without activation. Use `null` for an
  invalid plan and keep its existing errors. Count each occurrence in the
  order of `flow.tasks` and their checks, then each `flow.required_checks`
  entry resolved via `flow.project_checks`. Sum occurrence timeouts before
  carry or scheduling. Group checks by first occurrence, reporting
  `check_id`, `occurrences`, `timeout_seconds`, `reuse_declared`,
  `always_executes`, and `last_executed`. The top-level `always_executes`
  object's ordered `check_ids` and `occurrences` reflect the group flags,
  which are true for all v1 checks and otherwise for undeclared checks.
- **Evidence lookup.** Match inventory checks on id, exact argv and cwd.
  Read ordinary `.ezpowers/evidence/<run-id>/result.json` records in
  descending run-id order and verify each record's bytes against its
  `result.json.sha256`. Within a record, prefer the last matching executed
  entry in task-then-project result order. Eligible entries have no `reuse`
  member or have `reuse.mode` equal to `executed`. Include failed and timed
  out executions. Return `run_id`, `finished_at`, `duration_ms`, `status`, and
  `timed_out`, with the record time as fallback when the entry lacks one.
  Skip missing, unreadable, malformed, or mismatched records and entries,
  use `null` when no eligible execution remains, and limit the scan to the
  ordinary evidence layout. Use evidence independently of resume pointers
  and active plan. Keep the lookup out of the graph builder and execution
  paths so a read error has no effect on validation or any other command.
- **Files.** `scripts/ezpowers.py`, `tests/test_assurance_graph.py`.
- **Done and verify.** `verification-cost-tests` exercises the installed
  CLI with the following fixtures using the existing `RuntimeProject`,
  managed-block, and evidence hashing helpers.

  - **AC-3.** Validate software plan v1, software plan v2, and planning plan
    v3 with independent expected JSON values. Include a named check in two
    tasks and required checks, a required-only check, reuse and undeclared
    contracts, and an order-sensitive mix. The v1 fixture includes a
    reuse-declared config check that still always executes.
  - **AC-4.** Generate real executed PASS, FAIL, timeout, carried and shared
    entries through `verify`. Use controlled record fixtures to distinguish
    greatest run id from record timestamps and file enumeration order and,
    within one run, the last matching entry from earlier ones. Cover v1
    timestamp fallback, wrong id/argv/cwd, missing or mismatched sidecars,
    malformed JSON and records with structurally invalid results. Exercise
    an unreadable record through an injected read error for platform
    independence. Check a matching older record survives newer unusable
    records, no-match returns `null`, evidence outside the ordinary layout
    is ignored, and the same recorded duration is available after a plan
    switch clears resume pointers.
  - **AC-5.** Capture v5.14.1 characterization expectations from commit
    `15bb8e7b639346fef133e0b530e85cc62d78d477` in disposable fixtures. Compare
    validation exit codes, status, errors, task waves, graph hash, activation
    behavior, and text output for valid and invalid specs, plans, and
    configs, including activation, repeated activation, and the invalid
    spec activation request. Assert invalid plan JSON has `cost: null`.
    Compare baseline key sets for `validate --spec`, `trace`, `verify`,
    `certify`, and `status`. Compare validation before and after corrupting
    the only matching evidence record, allowing only `last_executed` to
    change. Snapshot file paths and bytes around plan validation without
    activation, including existing state and evidence, and require equality.

## T3 — Document declaration rules and workflow handoff

- **Work.** Put the pinned-history rule in the plan and verification
  contracts, `prepare-execute`, `setup`, and the architecture reuse
  paragraph. Use ADR 0018 as the accepted decision. A check may read commit
  objects, trees, recorded parents and reachable ancestors (including
  comparisons of pinned commits) determined by full hexadecimal names for
  its repository format, 40 characters for SHA-1 or 64 for SHA-256. The pins
  come from argv or selected tracked files. Select the script, runner
  configuration, lockfiles, pins, and current-tree inputs. HEAD, branches,
  tags, remote refs, reflogs, abbreviated names, relatives of moving names,
  comparisons to a moving name, and commits taken from environment
  variables or ignored or unselected files make the check ineligible for
  declaration. Remove blanket history prohibitions in the live guidance.
- **Work.** In the spec and plan contracts and `spec` and `prepare-execute`,
  route criteria needing deployment or a later observation to a separate
  rollout spec and plan so the build can certify before deployment. Have
  `spec` report each past-commit or post-deployment criterion. In the plan
  contract and `prepare-execute`, report `validate --plan --json`'s summed
  timeout, always-executing occurrences and ids, and recorded durations
  before plan approval. Define the full JSON shape, ordering, matching,
  v1 behavior, null cases and unchanged verdict in the verification
  contract. In the plan contract and `prepare-execute`, use one named config
  check with a valid reuse declaration across plans, size timeouts from
  measured execution with margin, and put inputs in argv or selected tracked
  files because evidence records argv. In `execute`, show
  `verify --plan <plan-path> --task <task-id> --json` and explain that only a
  reuse-declared check's task-scope PASS can carry into all-scope verification.
- **Files.** `docs/reference/{plan,verification,spec}-contract.md`,
  `skills/{spec,prepare-execute,execute,setup}/SKILL.md`,
  `docs/reference/architecture.md` (its existing F36 paragraph and ADR
  reference), `tests/test_v5_workflow_surface.py`. Inspect the accepted ADR
  as a source authority. The installed copies are the manifest-distributed
  skills and contracts.
- **Done and verify.** `guidance-surface-tests` extends the F35
  whitespace-normalized phrase test at the level of complete rules and
  their owning sections. Assert the permission and exclusions together in
  each authority, and reject a conflicting unconditional prohibition in live
  guidance. Check rollout routing, report timing and contents, carry scope,
  and the rationale for input placement with their conditions in context.
  Parse the documented cost example and check its complete field shape and
  arithmetic against the contract. Check the corresponding shipped text
  byte-for-byte after a fresh install. Confirm the assertions fail on
  controlled mutations such as permitting a moving ref, omitting a pin
  source constraint, dropping the rollout split, or promising carry for an
  undeclared check. **AC-6, AC-7, AC-8.**

## T4 — Publish the 5.15.0 release surfaces in the repository

- **Work.** Integrate T1–T3 and move the single manifest from
  its v5.14.1 kit directory (commit `15bb8e7`) to its v5.15.0 kit directory
  (commit `8875549`).
  Update Claude plugin and marketplace versions and the Codex version with
  its existing timestamped `+codex.` format. Update the runtime kit path,
  validators, version assertions and live doc links, including the escaped
  Codex version regex in `scripts/plugin_smoke.py`. Keep historical release
  records and the pinned v5.14.1 compatibility baseline intact. Update
  product status and the changelog using actual verification results.
  Stamp after the runtime, contracts, skills, and all other kit sources are
  final with `python scripts/verify-harness-kit.py --stamp`, then validate
  the stamped manifest and repeat validation if a source changes.
- **Files.** `project-kit/{v5.14.1,v5.15.0}/manifest.json`,
  `.claude-plugin/{plugin,marketplace}.json`, `.codex-plugin/plugin.json`,
  `scripts/{ezpowers.py,check_repo.py,plugin_smoke.py,verify-harness-kit.py}`,
  `tests/{test_codex_plugin_discovery,test_ezpowers_runtime,test_harness_kit_distribution,test_repo_check,test_v5_workflow_surface}.py`,
  `AGENTS.md`, `README.md`, `PROGRESS.md`, `feature_list.json`,
  `docs/INDEX.md`, `docs/product/ROADMAP.md`,
  `docs/ezpowers-skills-guide.html`, `docs/ux/frontend-design.md`, and
  `harness_versions/changelog.jsonl`. Keep the HTML guide changes to edition
  labels and links under its existing `DESIGN.md` mapping. Review both the
  live `5.14.1` references and the `v5.14` edition labels for the release.
- **Done and verify.** `release-surface-tests` checks both hosts' manifest
  fields and parity, validates the actual source hashes, and exercises
  `install` from the final tree into a fresh temporary Git project. Extend
  the distribution tests to assert exactly one kit manifest at the new path
  and the installed version plus copied bytes. The assertions must fail for
  a stale host version, an older manifest left alongside the new one, a hash
  mismatch, or an installer pointed at the old path. Run the configured
  required checks on the integrated tree. Record the direct repository gates
  from `AGENTS.md` as release evidence, including the full suite and both
  host discovery probes. **AC-9.**

## Verification prerequisites and cost

Use a repository checkout with the pinned 5.14.1 baseline available, Git
and Python 3.10+, and UTF-8 mode for the Windows Python invocation. Use
scratch Git projects for installs, activation, and verification fixtures.
Run final installed-kit checks against the integrated and stamped
distribution. Direct live host probes require the supported local host CLIs.

The four task checks occur once each. The five configured required checks
follow in config order: `unit`, `repo-check`, `runtime-smoke`, `kit-manifest`,
`plugin-files`. The nine occurrences sum to 3,720 seconds of serial check
timeouts (900 + 600 + 300 + 600 + 600 + 180 + 300 + 120 + 120). All nine
always execute. Their ids in occurrence order are `check-reuse-tests`,
`verification-cost-tests`, `guidance-surface-tests`, `release-surface-tests`,
`unit`, `repo-check`, `runtime-smoke`, `kit-manifest`, `plugin-files`. The
sum is a bound on check time and excludes runtime overhead. The plan-local
checks use the precedents' unsafe barriers and omit reuse. The existing
assurance graph suite had a 300-second limit in F23. Allow 600 seconds with
the added CLI cases and measure the expanded suite during implementation to
confirm the margin.

The configured `unit` limit is 600 seconds. The 5.14.1 full suite took
1,837.216 seconds on the recorded Windows run, so the direct full suite is
part of the release gates and a passing in-repository all-scope run still
requires a separately authorized, measured timeout change or a sufficiently
fast verification environment.

<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/f36-pinned-commit-reuse-and-verification-cost.md",
  "checks": {
    "check-reuse-tests": {
      "argv": ["python", "-m", "unittest", "tests.test_check_reuse"],
      "cwd": ".",
      "timeout_seconds": 900,
      "kind": "integration",
      "concurrency": {"safe": false, "resource_locks": []}
    },
    "verification-cost-tests": {
      "argv": ["python", "-m", "unittest", "tests.test_assurance_graph"],
      "cwd": ".",
      "timeout_seconds": 600,
      "kind": "integration",
      "concurrency": {"safe": false, "resource_locks": []}
    },
    "guidance-surface-tests": {
      "argv": ["python", "-m", "unittest", "tests.test_v5_workflow_surface", "tests.test_frontend_design_readiness"],
      "cwd": ".",
      "timeout_seconds": 300,
      "kind": "smoke",
      "concurrency": {"safe": false, "resource_locks": []}
    },
    "release-surface-tests": {
      "argv": ["python", "-m", "unittest", "tests.test_codex_plugin_discovery", "tests.test_harness_kit_distribution", "tests.test_repo_check"],
      "cwd": ".",
      "timeout_seconds": 600,
      "kind": "smoke",
      "concurrency": {"safe": false, "resource_locks": []}
    }
  },
  "tasks": [
    {"id": "T1", "depends_on": [], "criteria": ["AC-1", "AC-2"], "checks": ["check-reuse-tests"]},
    {"id": "T2", "depends_on": [], "criteria": ["AC-3", "AC-4", "AC-5"], "checks": ["verification-cost-tests"]},
    {"id": "T3", "depends_on": [], "criteria": ["AC-6", "AC-7", "AC-8"], "checks": ["guidance-surface-tests"]},
    {"id": "T4", "depends_on": ["T1", "T2", "T3"], "criteria": ["AC-9"], "checks": ["release-surface-tests"]}
  ]
}
```
<!-- ezpowers:plan:end -->
