# F36: Pinned-commit reuse and verification cost

## Outcome

A project can prove a property of an older commit without paying for that
proof on every `verify --all`, and it can see what one all-scope run will cost
before it approves a plan. A check that reads only commits named by full SHAs
held in its argv or in selected tracked files may declare `reuse`; a check
that follows HEAD or any moving name still runs every time. `validate --plan
--json` reports the summed timeouts, the checks that run on every
verification, and the durations already recorded in evidence. The workflow
skills say how to share one check between plans, how to keep a post-deployment
criterion out of the build plan, how to size a timeout, and where a check's
inputs belong.

## Scope

Included:

- the rule for declaring `reuse` on a check that reads Git history, in the
  plan and verification contracts, the `prepare-execute` and `setup` skills,
  the architecture artifact, and ADR 0018;
- an additive `cost` field in the `validate --plan --json` payload, defined in
  the verification contract;
- guidance in the `spec`, `prepare-execute`, and `execute` skills and in the
  spec and plan contracts: reporting the cost and history- or
  deployment-dependent criteria, a separate rollout spec and plan, one named
  config check shared by several plans, timeouts with margin, and check inputs
  in argv or tracked files;
- in-repository tests that hold the observed reuse behavior the guidance
  relies on;
- the 5.15.0 plugin and project-kit release surfaces.

Excluded: the reuse key, the pattern language, eligibility, carry,
revocation, sharing, and `verify --no-reuse`; the evidence, certificate,
state, and freshness records; the certification states and their meaning; the
spec schema (still version 1) and the `validate --spec` output; the text
output of `validate`; `trace` and the assurance graph; every harness-chain
rule; any threshold, warning, or block based on cost; a criterion lifetime, a
pending certification state, or keeping a certificate fresh after a commit.

Architecture impact: one paragraph of `docs/reference/architecture.md`
(content-bound reuse) and its Source Of Truth list, and ADR 0018,
`docs/decisions/0018-pinned-commit-reuse-and-verification-cost.md`. Plan
validation newly reads `.ezpowers/evidence/` for a read-only summary; no
boundary, data owner, authority, or written record changes.

## Decisions carried from design

- D36-1 (user decision): "Git history" splits in two. A check
  that depends on HEAD, a branch, a tag, a relative reference from a moving
  name, or an abbreviated name stays undeclared. A check whose every commit is
  pinned by a full object name fixed in its argv or in a tracked file its
  `reuse.paths` select, and that reads only what those names determine, may
  declare `reuse`, selecting its script, every pin file, and every
  current-tree file it reads. The runtime key, evidence, and freshness rules
  do not change.
- D36-2 (user decision): `validate --plan --json` gains a
  read-only cost summary, added fields only, with no blocking or warning gate.
  `prepare-execute` reports it before plan approval, and `spec` marks in its
  report the criteria that point at a past commit or a post-deployment
  observation.
- D36-3 (user decision): a criterion that cannot be proven before
  deployment goes into a separate rollout spec and plan.
- D36-4 (user decision): usage guidance for a command shared by
  several plans, `verify --task` and what carries into an all-scope run,
  timeouts with margin over a measured time, and check inputs in argv or
  tracked files.
- D36-5 (user decision): a criterion lifetime, a pending
  certification state, and keeping evidence fresh after a commit are out of
  scope. Certification keeps meaning that every declared check produced
  untampered evidence in the current workspace, and consuming projects get no
  new prohibition or block.
- D36-6 (lead decision): the test is whether what a check reads is
  determined by pinned full object names alone. A pin is a full-length hexadecimal object name for the repository's object format (40 characters for SHA-1, 64 for SHA-256).
  A check may read a pinned commit's object, tree, and recorded parents and
  the ancestors reachable from it (`<sha>~1`, `<sha>^`, the ancestry or diff
  between two pinned commits). Use object-only reads such as
  `git show <sha>:<path>` or `git cat-file`. Display options that mix ref
  contents into output are outside the pin. Suppress notes with `--no-notes`
  and ref decoration with `--no-decorate` when showing commits. Reading
  notes (`refs/notes/*`) or a relation between a pinned commit and a moving
  name (`merge-base <sha> HEAD`, `<sha>..HEAD`) makes a check ineligible.
  A shallow boundary, replace refs, grafts, attribute filters, and Git
  configuration are outside the key like other tools and stay remaining
  risks (ADR 0018 lists every remaining case).
- D36-7: the summed timeout counts every occurrence, so it is an upper bound
  on check run time for one serial run with or without reuse, in every plan
  version, and for an ineligible occurrence. "Always executes" is decided
  from the contracts alone: no reuse declaration, or a plan-v1 flow. The
  runtime computes no eligibility, Git listing, or content hash for the
  summary.
- D36-8: a recorded duration comes only from a really executed entry in an
  intact record under `.ezpowers/evidence/`, matched by check id, argv, and
  cwd, so it survives a plan switch, which clears the state pointers. Carried
  and shared entries, whose duration is zero or borrowed, are not used.

## The cost summary

The payload of `validate --plan <plan> --json` (with or without `--activate`)
gains one top-level field, `cost`. It is `null` when the plan is invalid.
For a valid plan:

```json
"cost": {
  "occurrences": 4,
  "timeout_seconds_total": 2580,
  "always_executes": {"occurrences": 3, "check_ids": ["unit", "repo-check"]},
  "checks": [
    {
      "check_id": "unit",
      "occurrences": 2,
      "timeout_seconds": 600,
      "reuse_declared": false,
      "always_executes": true,
      "last_executed": {
        "run_id": "20261214T010203.000000Z-1a2b3c4d",
        "finished_at": "2026-12-14T01:12:03.000000Z",
        "duration_ms": 512345,
        "status": "PASS",
        "timed_out": false
      }
    },
    {
      "check_id": "history-replay",
      "occurrences": 1,
      "timeout_seconds": 1200,
      "reuse_declared": true,
      "always_executes": false,
      "last_executed": {
        "run_id": "20261213T220000.000000Z-5e6f7a8b",
        "finished_at": "2026-12-13T22:14:41.000000Z",
        "duration_ms": 879120,
        "status": "FAIL",
        "timed_out": true
      }
    },
    {
      "check_id": "repo-check",
      "occurrences": 1,
      "timeout_seconds": 180,
      "reuse_declared": false,
      "always_executes": true,
      "last_executed": null
    }
  ]
}
```

- The inventory is the all-scope inventory: every task check occurrence in
  plan order, then every `required_checks` entry. `occurrences` is its length,
  and `timeout_seconds_total` is the sum of `timeout_seconds` over it, each
  reference counted. It ignores reuse, parallel waves, and the runtime's own
  work, so it is an upper bound on check time for one serial run, not a
  forecast.
- `checks` has one entry per distinct check id, in the order of its first
  occurrence. `occurrences` counts that check's references, `reuse_declared`
  says whether its contract has `reuse`, and `always_executes` is true when it
  has none or the plan is schema 1. A plan-v1 flow may reference a config
  check that declares `reuse`; reuse does not act there, so that check is
  listed with `reuse_declared` true and `always_executes` true. A false
  `always_executes` promises no carry: the first verification of an approved
  chain run, an ineligible occurrence, changed selected content, and
  `verify --no-reuse` still execute the check.
- `always_executes.occurrences` is the summed `occurrences` of the checks
  with `always_executes` true, and `check_ids` lists them in `checks` order.
- `last_executed` is `null` or the latest really executed entry for that
  check: a record under `.ezpowers/evidence/<run-id>/result.json` whose bytes
  match its `result.json.sha256` sidecar and whose entry has the same check
  id, argv, and cwd and no `reuse` record or one with `mode` `executed`. The
  record with the greatest run id wins, and within it the last such entry in
  record order. `finished_at` is the entry's own `finished_at` when it has
  one and otherwise the record's top-level `finished_at`, because plan-v1
  evidence records no per-occurrence times. A failure and a timeout are
  reported with their `status` and `timed_out`. Chain evidence elsewhere is
  not read.
- Reading evidence never changes `status`, `errors`, the exit code, or any
  other field; a missing, unreadable, malformed, or mismatched record only
  leaves `last_executed` `null`. Without `--activate` the command writes
  nothing.

## Requirements

- R1: A check that reads only commits pinned by full SHAs in its argv or in
  selected tracked files carries its PASS across unrelated commits, and runs
  again when a pin changes.
- R2: A named config check used by several plans carries its PASS from one
  plan to the next.
- R3: Plan validation reports the cost of one all-scope run as defined above.
- R4: The cost summary changes no verdict, exit code, existing field, other
  command's output, or file, and nothing that passed before is blocked.
- R5: Every live contract, skill, and the architecture artifact that states
  the reuse rule states the same pinned-commit rule, and none keeps the
  unconditional Git-history prohibition. Accepted decision records and earlier
  specs stay as written; ADR 0018 states what it narrows in ADR 0010.
- R6: The workflow guidance reports cost and history- or deployment-dependent
  criteria before approval and moves post-deployment criteria to a rollout
  spec and plan.
- R7: The workflow guidance covers a command shared by several plans, what a
  task-scope run carries, timeout margins, and where check inputs belong.
- R8: The 5.15.0 release surfaces agree.

Failure behavior: an invalid plan returns `cost: null` with its errors as
before. Evidence that cannot be read or does not match is skipped, never an
error. A check that breaks the pinned-commit rule is still accepted by the
runtime, which cannot see what a check reads; the rule binds the plan author.

## Risks and accepted limitations

- A declaration that claims a pinned check but reads moving refs, including
  HEAD, notes, or refs included by decoration, can carry a false PASS. The
  runtime cannot detect it; this is the same risk as an incomplete path
  selection.
- A carried PASS for a pinned commit stays after a forced push or garbage
  collection removes that commit from the clone; `verify --no-reuse` or a
  fresh clone runs the check and fails.
- Git-ignored dependency directories, tool versions, Git configuration,
  replace refs, grafts, and attribute filters can change what an old-commit
  replay does without changing the key, as for every declared check. In a
  shallow clone an ancestor of a pinned commit can be missing or a pinned
  commit can look parentless, so a check that reads ancestors reads less or
  sees another diff.
- A flaky pinned-history check can stay carried for a long time, because its
  content rarely changes.
- The summary's time grows with the number of evidence records it reads.
- The summed timeout overstates a run that carries, shares, or overlaps
  checks, and a recorded duration is a past observation on whatever machine
  ran it.
- Moving a rollout criterion into its own plan means switching the active
  plan, which clears the resume pointers; certificates and reuse candidates
  remain.
- The reuse behavior in R1 and R2 was observed on the 5.14.1 runtime in a
  scratch repository; this feature holds it with in-repository tests and does
  not change it.

<!-- ezpowers:spec:start -->
```json
{
  "schema_version": 1,
  "design_context": {
    "required": false,
    "reason": "One additive CLI JSON field and contract, decision, and skill text only; no UI structure, tokens, or reusable styling changes."
  },
  "criteria": [
    {
      "id": "AC-1",
      "requirement_id": "R1",
      "claim": "In a Git repository with the installed kit and a plan-v2 check that declares reuse selecting its own script and a tracked pin file and reads, in the form git show <sha>:<path>, only the commit named by a full 40-character SHA in that file of a SHA-1 repository, an all-scope verification after a PASS and a new commit that changes only an unselected file records the check as carried without starting its process; changing the SHA in the pin file starts the process again, a variant whose full SHA stands in its argv starts the process again when that SHA changes, and certify accepts an all-scope result holding the carried entry and the certificate names its source run.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-2",
      "requirement_id": "R2",
      "claim": "With two valid plans that both reference the same reuse-declared named check from .ezpowers/config.json, an all-scope verification of the second plan after a PASS under the first records that check as carried both when verify switches the active plan and when validate --activate switched it before, while a plan-local check with the same argv and a different id starts its process.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-3",
      "requirement_id": "R3",
      "claim": "For valid plan-v1, plan-v2, and planning plan-v3 flows, validate --plan --json returns a cost object whose occurrences equals the task check occurrences plus the required_checks entries, whose timeout_seconds_total equals the sum of timeout_seconds over those occurrences, and whose checks list one entry per distinct check id in first-occurrence order with its occurrence count, timeout_seconds, reuse_declared, and always_executes; a check referenced by two tasks and by required_checks counts three occurrences, a required check that no task references is included, a plan-v2 or plan-v3 check has always_executes true exactly when it declares no reuse, always_executes.occurrences and always_executes.check_ids count and list exactly the checks whose always_executes is true, and in the plan-v1 flow every check, including a config check that declares reuse, has always_executes true.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-4",
      "requirement_id": "R3",
      "claim": "A cost checks entry has last_executed null when no intact record under .ezpowers/evidence/ holds a really executed entry with the same check id, argv, and cwd, and otherwise reports the run_id, finished_at, duration_ms, status, and timed_out of the last such entry in the record with the greatest run id, with the record's finished_at for a plan-v1 entry that has none; a carried or shared entry, an entry whose argv or cwd differ, a record whose sidecar does not match its bytes, and an unreadable or malformed record are never used, a timed-out execution is reported with status FAIL and timed_out true, and a duration recorded under another plan is still reported after the active plan changes.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-5",
      "requirement_id": "R4",
      "claim": "For the same valid and invalid plans, specs, and configs, with and without --activate, validate returns the same status, errors, exit code, assurance_graph_sha256, task_waves, activation, and text output as the 5.14.1 runtime, an invalid plan returns cost null, validate --spec, trace, verify, certify, and status documents keep their 5.14.1 key sets, a corrupt evidence record changes no field but last_executed, and validate --plan without --activate leaves every file under the project byte-identical.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-6",
      "requirement_id": "R5",
      "claim": "The plan and verification contracts, ADR 0018, the architecture artifact, and the prepare-execute and setup skills, with their installed-kit copies, state the same pinned-commit rule: a check that reads Git history may declare reuse only when what it reads of the history is determined by pins alone, each pin being a full-length hexadecimal object name for the repository's object format (40 characters for SHA-1, 64 for SHA-256) held in its argv or in a tracked file its paths select, it may read the pinned commits, their trees and recorded parents, and the ancestors reachable from them, and its selection includes its script, runner configuration, every pin file, and every current-tree file it reads, while a check that reads HEAD, a branch, a tag, a remote ref, notes (refs/notes/*), the reflog, an abbreviated name, a relative reference from a moving name, a relation between a pinned commit and a moving name, or a commit taken from an environment variable or from an ignored or unselected file stays undeclared. Displaying notes or ref decoration reads moving refs, so a check that shows commits suppresses them with --no-notes and --no-decorate. None of them keeps a sentence that leaves every Git-history-dependent check undeclared without that distinction.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-7",
      "requirement_id": "R6",
      "claim": "The spec and prepare-execute skills and the spec and plan contracts tell the author to move a criterion that can be proven only after deployment or by a later observation into a separate rollout spec and plan so that the build plan can be certified before deployment; the prepare-execute skill and the plan contract put the summed timeout, the always-executing occurrences and check ids, and the recorded durations from validate --plan --json into the report before plan approval; the spec skill reports each criterion whose proof depends on a past commit or a post-deployment observation; and the verification contract defines every cost field and states that it never changes the validation verdict.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-8",
      "requirement_id": "R7",
      "claim": "The plan contract and the prepare-execute skill state that a command used by several plans is one named config check with a reuse declaration so that its PASS carries between plans, that a timeout is set from a measured run time with margin, and that a check takes its inputs from argv or selected tracked files rather than environment variables because evidence records argv; and the execute skill names verify --plan <plan-path> --task <task-id> --json and states that only a reuse-declared check's task-scope PASS can be carried into an all-scope run.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-9",
      "requirement_id": "R8",
      "claim": "The Claude plugin, marketplace, and Codex manifests and the single project-kit manifest report 5.15.0, the kit manifest hashes match their sources, a fresh project installs from it, and no older kit manifest remains.",
      "verify_type": "cli",
      "integration": true
    }
  ]
}
```
<!-- ezpowers:spec:end -->
