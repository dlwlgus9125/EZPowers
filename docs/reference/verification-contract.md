# Verification Contract

This is the canonical completion contract for the v5 project-local runtime.
Host instructions, reports, tests, and hooks may explain it but must not weaken
or independently reinterpret it.

## Authority Boundary

Claude Code or Codex implements and reviews the plan with native capabilities.
EZPowers decides only whether the declared project checks produced fresh,
untampered evidence for the current workspace.

When an explicitly approved `harness-chain` run matches the plan, EZPowers
also decides whether frozen acceptance inputs are unchanged, approved attempt
limits remain, and required host-native independent review receipts bind the
exact evidence. It still does not implement or review code.

The runtime is `.ezpowers/ezpowers.py`. No external execution service or second
orchestration state machine participates in the completion path.
Python 3.10 or newer is required; the runtime otherwise uses only the standard
library.

The project root must be the Git worktree root. `setup` checks this before
installation; verification does not fall back to an unversioned filesystem
snapshot because that would change freshness semantics across projects.

## Validation

```text
python .ezpowers/ezpowers.py validate --spec <spec-path> --json
python .ezpowers/ezpowers.py validate --plan <plan-path> --json
python .ezpowers/ezpowers.py validate --plan <plan-path> --activate --json
python .ezpowers/ezpowers.py trace --plan <plan-path> --json
```

Spec validation checks the one managed JSON block and its observable criteria.
Plan validation additionally checks the referenced spec, exact criterion
coverage, check references, command shape, contained paths, placeholder bans,
and integration evidence kind. Plan v2 also requires every `depends_on`
array, rejects duplicate, unknown, self, and cyclic dependencies, and returns
stable topological task waves plus the derived assurance-graph hash. Plan v1
remains valid and serial; graph-only fields in v1 fail instead of being
ignored.

Spec validation and ordinary plan validation are read-only. `--activate` is
valid only with `--plan` and explicitly selects a valid plan as the resume
target. Switching plans invalidates all evidence and certificate pointers but
does not delete their immutable files; activating the already-active plan does
not rewrite state. `verify` also activates the plan it actually runs.

Project-profile validation is fail-closed. Config v1/v2 implies `software` and
accepts only plan v1/v2. Config v3 requires an explicit `software` or
`planning` profile; planning accepts only plan v3, while explicit software
continues to accept only v1/v2. Planning validation additionally checks safe
byte inputs, logical deliverables, exact input/criterion mappings, disjoint
paths, and direct or inspected review sources.

Validation is fail-closed. Missing files, duplicate markers or IDs, malformed
JSON, unknown references, path traversal, invalid timeouts, check collisions,
unmapped criteria, no-op commands, shell control syntax, PowerShell encoded or
opaque command forms, and `cmd /K` are errors. Managed `spec` and `cwd` values
are project-relative; absolute paths are invalid even though an absolute plan
path may be supplied as a CLI argument. A valid document is not proof that the
implementation passes.

### Plan Validation Cost

The payload of `validate --plan <plan> --json` (with or without `--activate`)
gains one top-level field, `cost`. It is `null` when the plan is invalid.
For a valid plan, the following example shows all fields:

```json
{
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
  listed with `reuse_declared` true and `always_executes` true. With
  `always_executes` false, carry still depends on runtime eligibility. The
  first verification of an approved chain run, an ineligible occurrence,
  changed selected content, and `verify --no-reuse` still execute the check.
  The summary uses contracts to classify occurrences, without evaluating
  eligibility, listing Git files, or hashing selected check inputs.
- `always_executes.occurrences` is the summed `occurrences` of the checks
  with `always_executes` true, and `check_ids` lists them in `checks` order.
- `last_executed` is `null` or the latest really executed entry for that
  check: a record under `.ezpowers/evidence/<run-id>/result.json` whose bytes
  match its `result.json.sha256` sidecar and whose entry has the same check
  id, argv, and cwd and no `reuse` record or one with `mode` `executed`. The
  record with the greatest run id wins, and within it the last such entry in
  record order. `finished_at` is the entry's own `finished_at` when it has
  one and otherwise the record's top-level `finished_at`, because plan-v1
  evidence records no per-occurrence times. The summary reports the record's
  `run_id` and the entry's elapsed milliseconds as `duration_ms`, along with
  its `status` (PASS or FAIL) and boolean `timed_out`. A timed-out run reports
  FAIL and `timed_out` true. Evidence from other plans remains available after
  activation switches the current plan. The search is limited to the evidence
  directory above, which excludes chain evidence stored elsewhere.
- Reading evidence never changes `status`, `errors`, the exit code, or any
  other field; a missing, unreadable, malformed, or mismatched record only
  leaves `last_executed` `null`. Without `--activate` the command writes
  nothing.

## Exact Command Execution

The runtime reads checks from the current plan and `.ezpowers/config.json` on
every run. It passes `argv` directly to `subprocess` with `shell` disabled and
runs it in the declared project-relative `cwd`.

A ready managed documentation graph contributes the exact required
`ezpowers.docs` static check. When that graph contains DESIGN.md entries, it
also contributes `ezpowers.design`, which validates the broad frontend mapping,
nearest implementation ownership, retained local profiles, and any already
installed pinned official CLI cross-check. Both run as real required checks
and participate in evidence and freshness; neither is a prose verdict.

For every check it records:

- exact argv, cwd, kind, and timeout;
- exit code, timeout flag, spawn error, duration, and PASS/FAIL;
- separate stdout and stderr log paths;
- SHA-256 for each log.

Exit zero, no timeout, and no spawn error are all required for a check PASS.
The runtime kills the process tree on timeout. It never infers PASS from log
text or an implementer report.

### Versioned safe concurrency

Config schema v2 or v3 requires `verification.max_parallel_checks` from 1
through 32. Check concurrency is opt-in on each plan/config schema-v2/v3
check. A safe check holds its declared `resource_locks` plus an implicit lock
derived from the check ID. Checks in the same ready task wave may overlap only
when every check is safe, their locks are disjoint, and the worker cap is not
exceeded. An
unmarked or `safe: false` check is a global barrier. Plan or config v1 forces a
worker cap of one regardless of other input.

Task dependencies order ready waves, not outcomes. A failed task never skips a
dependent task's declared checks: every selected occurrence still receives a
result so the evidence is complete. All-scope required project checks start only after every task wave
finishes. Task scope runs exactly the selected task and neither auto-runs nor
blocks on its declared dependencies. Results and log arrays retain plan and
check declaration order even when process execution overlaps. Timeout,
interrupt, and scheduler-error cleanup terminates active process trees before
the runtime exits.

## Verification Scopes

Task-scope feedback:

```text
python .ezpowers/ezpowers.py verify --plan <plan-path> --task <task-id> --json
```

This runs that task's checks and may be used during implementation. It cannot
be certified and is not completion evidence. A declared check that really
passes in a task-scope run may later be carried into an all-scope result under
the reuse rules below, but the task-scope result itself never certifies and
never satisfies the all-scope inventory.

All-scope completion candidate:

```text
python .ezpowers/ezpowers.py verify --plan <plan-path> --all --json
```

This produces a result for every task check occurrence plus every check named
by `.ezpowers/config.json` `required_checks`. Every occurrence executes unless
the content-bound reuse rules below let its recorded PASS be carried or shared.
Any failure, timeout, spawn error,
unknown check, invalid plan, or required-check failure makes the result FAIL.
Certification considers only the latest all-scope result.

Checks must not mutate the tracked or untracked workspace used for the
fingerprint. Generated build or test output should be reproducibly cleaned,
ignored by Git, or placed in already ignored paths. A workspace, plan, or
config change during verification fails the run.

For the planning profile, every declared input and deliverable output must be
an existing regular non-symlink file before any check starts. The runtime
captures their bytes before and after the run and rejects a missing file,
changed path inventory, or any input/output byte mutation even when Git ignores
the path. Planning checks are therefore read-only validators; they do not
generate or normalize the deliverable during `verify`. The same exact-command
rules apply to Markdown, XLSX, and every other format without a built-in parser.

## Content-Bound Check Reuse

Reuse is opt-in per check. A plan/config schema-2 or schema-3 check may declare
the paths whose content determines its outcome:

```json
"reuse": {"paths": ["server/**", "tools/check_api.py"], "exclude": ["**/*.md"]}
```

`paths` is a non-empty array and `exclude` is optional. Patterns are
project-relative and use `/`. `*` and `?` never cross `/`. `**` is valid only
as a whole segment: it matches zero or more directories, and everything below
when it is the last segment. Matching is case-sensitive and defined by the
runtime. Absolute or drive paths, backslashes, `.`, `..`, or empty segments, a
trailing `/`, a leading `:` or `-`, the characters `[ ] { } !`, a first segment
of `.git`, duplicates, a pattern present in both lists, and unknown fields are
invalid. A schema-1 check that carries `reuse` is invalid. The declaration is
part of the check contract hash, so changing it changes the assurance graph and
stales earlier evidence.

Reuse acts only in a graph-bound flow, that is plan schema 2 or later. For each
declared check the runtime selects the Git-visible files that match `paths`
and not `exclude`: tracked files plus untracked files that Git does not ignore,
without runtime-owned paths. It derives a reuse key from the check contract
hash, each selected file's path, bytes, and execute bit, the installed-kit
identity, the project profile, the planning artifact inventory, the resolved
project root, and the platform. Git HEAD is not part of the key, so committing
unchanged content keeps it. The key is computed after the before-run workspace
snapshot.

An occurrence is ineligible when any `paths` pattern selects no existing file,
a selected entry is or crosses a symbolic link, is a gitlink, a directory,
unreadable, or vanished, a path component's spelling differs from its directory
listing, or Git cannot list files. An ineligible occurrence executes, records
the reason, and neither consumes nor produces a candidate. Verification does
not fail for this reason.

For an eligible declared check the runtime carries the recorded PASS of the
latest real execution of the same contract, without running the command, only
when the source record satisfies all of these:

- the state candidate resolves to a canonical `result.json` whose bytes,
  sidecar, and pointer hash agree, and whose path and run ID match its
  directory;
- that run recorded identical before/after workspace, installation, and
  planning-artifact snapshots, and its `reasons` are exactly the failures of
  its own checks;
- the source entry was really executed, passed with exit code zero, no timeout,
  and no spawn error, and recorded the same reuse key;
- its identity fields equal the current check, and both logs exist inside that
  run with matching hashes;
- in a matching RUNNING harness chain, the source is bound to the same approved
  run.

Only a really executed entry is a source; a carried or shared entry never is.
An executed failure, an unkeyed result, or any result of an unstable run
removes the candidate. A failed result is never carried into another run. A
task-scope run, or an all-scope run that failed only because of other checks,
can be a source. The state file only locates a candidate; every property above
is read from the hash-bound source evidence.

A declared check that produced a key runs at most once per verification run.
Its other occurrences share that execution's result, PASS or FAIL. Undeclared
checks and ineligible occurrences run once per reference.

```text
python .ezpowers/ezpowers.py verify --plan <plan-path> --all --no-reuse --json
```

`verify --no-reuse` executes every occurrence, records keys, and neither
carries nor shares. Status, certification, and hooks never rehash inputs or
revisit a source run: an all-scope result is self-contained.

The key does not bind HEAD, refs, or the Git object database. It also leaves
Git-ignored files such as build output and dependency directories, environment
variables, tool versions, the clock, the network, and external services
unbound. Leave checks that depend on these other unbound inputs undeclared,
and select everything the check reads from the current tree because an
incomplete declaration can carry a PASS that a real run would fail.

A check that reads Git history may declare `reuse` only when pins alone
determine what history it reads. Each pin is a full-length hexadecimal object
name for the repository's object format (40 characters for SHA-1, 64 for
SHA-256) in argv or a tracked file selected by `reuse.paths` because the key
binds argv and selected tracked bytes. The check may read pinned commit
objects, their trees and recorded parents, and reachable ancestors (including
comparisons of pinned commits) when its selection includes its script, runner
configuration, lockfiles, every pin file, and every current-tree file it
reads. Use object-only reads such as `git show <sha>:<path>` or
`git cat-file`. Display options that mix ref contents into output are outside
the pin. Suppress notes with `--no-notes` and ref decoration with
`--no-decorate` when showing commits. A check stays undeclared if it reads
HEAD, a branch, a tag, a remote ref, notes (`refs/notes/*`), the reflog, an
abbreviated name, a relative reference from a moving name, or a relation
between a pinned commit and a moving name, or takes a commit from an
environment variable, a Git-ignored file, or an unselected file.

## Evidence Record

Each run creates an immutable candidate directory under:

```text
.ezpowers/evidence/<run-id>/
```

`result.json` includes schema version, run ID, scope, canonical plan and spec
paths and SHA-256 values, config SHA-256, installed-kit identity, start and
finish times, task and required-check results, failure reasons, and before/after
workspace and installation snapshots. The installed identity binds the local
manifest, ledger, runtime, and every managed target. Its adjacent
`result.json.sha256` binds the record bytes.

Plan-v2 results use evidence schema v2. They additionally record the complete
assurance-graph-v1 snapshot and SHA-256, unique node ID and start/finish time
for every check occurrence, the bounded execution waves, and the effective
worker cap. Repeated references to one named check remain distinct
occurrences with distinct logs while the implicit same-check lock prevents
overlap. Plan-v1 evidence remains schema v1 and retains the existing serial
shape.

When a selected check declares reuse in a graph-bound flow, every declared
occurrence's entry has a `reuse` record with `mode` `executed`, `carried`, or
`shared`, the reuse key, the selected-content hash, and the selected file
count. An executed record adds the ineligibility `reason` or null. A carried
record names the source run, evidence path and SHA-256, occurrence, scope, and
the original start, finish, and duration; its logs are byte copies stored in
the new run under the occurrence's own names and its `duration_ms` is zero. A
shared record names the executed occurrence in the same result. The result
also has a top-level `reuse` summary that lists executed, carried, and shared
occurrences and whether the run was forced fresh. A run with no declared check
records none of these fields, and no evidence schema number changes.

Planning plan-v3 results use evidence schema v3 and assurance-graph schema v2.
The graph adds typed input and logical-deliverable nodes plus their criterion,
producer, inspection, input, and artifact-review relations. The result records
`project_profile: planning`, the complete before/after input and output path/
SHA-256 inventory, and one aggregate artifact-inventory hash. These fields are
part of the evidence bytes and do not replace real check results or logs.

For a matching chain run, the result additionally binds the chain run ID,
approval path and SHA-256, and chain configuration SHA-256. That binding is
part of the immutable result bytes; ordinary non-chain evidence has no
synthetic chain field.

The workspace fingerprint covers:

- Git HEAD;
- the binary tracked diff hash;
- a deterministic digest and count of untracked files.

Runtime-owned state and evidence paths are excluded so recording a run
does not invalidate itself. Documentation staging and backup trees plus the
local wiki are also excluded because they are non-authoritative worktree-local
state. Applied documentation, `.ezpowers/docs.json`, and config remain in the
fingerprint. Git inspection errors fail closed. The before and after workspace
and installation snapshots must match.

`.ezpowers/state.json` stores the active plan and pointers to the latest task,
all-scope, and certificate artifacts. The pointer repeats the evidence hash;
state never substitutes for the artifact it points to.

Two bounded locks keep that state consistent. `.ezpowers/runtime.lock` is the
command lock: installation, verification, certification, and every other
state-writing command hold it for their whole run, so a second command fails
with a busy result. `.ezpowers/state.lock` guards each read-modify-write of
`.ezpowers/state.json`. A command holds it too, except that `verify` holds it
only from each read of state to the save that follows. Host hooks need the
state lock alone to bind a reviewer, keep its report, and guard frozen files,
so those keep working while a verification runs its checks; a Stop and a
review verdict also take the command lock. What a verification executes and
records does not depend on them. Both lock files and the temporary file of a
state write are excluded from the workspace fingerprint.

## Freshness And Tamper Detection

An all-scope result is fresh only when all of these hold:

- the pointer is the canonical `.ezpowers/evidence/<run-id>/result.json`, and
  the record's own path and run ID agree with that directory;
- `result.json`, its sidecar, and the state pointer hashes agree;
- schema, scope, and status are valid and PASS, and `reasons` is empty;
- for plan v2, the graph snapshot hashes to the recorded value, equals the
  graph derived from the current plan/config, every occurrence ID is exact,
  and execution waves obey task waves, phase order, locks, barriers, and the
  worker cap;
- for planning plan v3, the current profile and graph-v2 hash agree, every
  declared input/output byte hash equals the evidence inventory, and recorded
  artifact before/after inventories are identical;
- plan and spec paths and current SHA-256 values agree;
- current config SHA-256 agrees;
- the current installed manifest, ledger, runtime, and managed files agree with
  the recorded installed-kit identity;
- current Git HEAD, tracked diff, and untracked digest agree;
- when a chain run matches the plan, its run, approval, and chain hashes agree
  and all frozen acceptance files remain unchanged;
- recorded before/after workspace and installation snapshots agree;
- the result contains exactly every task and required check declared by the
  current plan and config;
- every recorded check has exit code zero, `timed_out: false`, an empty
  `spawn_error`, and PASS;
- reuse records exist exactly on the occurrences whose current contract
  declares reuse, have the exact shape of their mode, and agree on one key per
  contract; a shared record names an executed occurrence in the same result
  with the same outcome and log hashes;
- the occurrences in the execution waves together with the carried and shared
  occurrences partition the expected occurrence list in order, and the reuse
  summary equals the one derived from the entries;
- every stdout and stderr file exists inside the evidence tree and matches its
  recorded SHA-256, uses its canonical same-run path, and is not reused by a
  second stream.

Missing logs or sidecars, edited evidence, changed plan/config/workspace,
non-all scope, or a failed check makes the result stale. Run all-scope
verification again; do not repair evidence by hand.

Task pointers are checked by the same path, hash, binding, inventory, result,
and log rules, except that the expected scope is exactly `task:<task-id>`, the
inventory is exactly that one current task, and `project_checks` must be empty.
The current plan's task entries are reported as `MISSING`, `FRESH_PASS`, or
`STALE`. State keys for tasks no longer in the plan are reported separately as
`ORPHAN`; malformed pointers are never collapsed into `MISSING`. Status
computes the current workspace and installed-kit binding once and applies it
to every pointer.

## Certification And Resume

```text
python .ezpowers/ezpowers.py certify --plan <plan-path> --json
python .ezpowers/ezpowers.py status --json
```

`certify` revalidates freshness, then writes `certificate.json` next to the
evidence and stores its pointer. The certificate binds the plan, config, spec,
installed-kit identity, workspace, canonical evidence path, and evidence
SHA-256. A plan-v2 certificate uses schema v2 and also binds the assurance
graph SHA-256. A planning certificate uses schema v3 and additionally binds
the planning profile and full artifact inventory. When the evidence has a
reuse summary the certificate carries the same summary, including each carried
occurrence's source run and original finish time. The selected plan must already be active through explicit activation
or verification; certification never changes the resume target or clears a
different plan's pointers. Its state pointer must resolve to the canonical `certificate.json`
next to that exact evidence result and match the certificate hash. It never
executes missing checks or upgrades a stale result.

For a matching RUNNING chain, certification additionally requires the
profile's bound primary-review PASS receipt for the exact evidence hash:
`code-review` for software or per-deliverable `artifact-review` for planning.
It also requires a bound `adversarial-qa` PASS receipt when the approved risks
or triggers require it.
Those receipt pointers and the chain binding are written into the certificate.
Success changes chain state to `CERTIFIED`. Missing review cannot be replaced
by implementer prose; a terminal chain cannot be certified by another attempt.

`status` reconstructs the verdict from the active plan and stored artifacts:

- `UNCONFIGURED`: no active plan;
- `STALE`: no fresh all-scope result or a freshness check failed;
- `READY`: fresh all-scope evidence exists but certification is absent;
- `CERTIFIED`: fresh evidence and its certificate agree.

For an active valid plan, status adds the compatible
`assurance_graph_sha256` and `primary_blocker` summary. The dedicated `trace`
command returns the sorted typed graph, task waves, node states, and all
candidate blocking paths. It omits argv, logs, prompts, and request text.
Every path is labelled `causality: not-proven`: dependency structure narrows
where to investigate but does not establish the cause of a failure.

Its `task_evidence` object reports every current task, while
`orphan_task_evidence` exposes stale state keys that no longer occur in the
plan. These fields are resume diagnostics only: missing, stale, or orphan task
evidence never changes the all-scope status, certification result, hook
verdict, or status exit code.

On resume, read status, Git state, the current spec and plan, and the referenced
evidence. A task `FRESH_PASS` can identify a trustworthy completed slice;
Markdown checkboxes and conversation memory are hints only. Completion still
requires `CERTIFIED` for the current workspace.

## Host Hook Adapters

### Ordinary completion adapters

Project hooks are optional and disabled by default. They read status; they do
not execute checks. The Claude adapter also writes one session baseline, as
described below, and nothing else. With no active plan they are neutral. With an active plan,
only a fresh certified result permits stopping, with two exceptions, both on
Claude Code.

A Stop that reports a running background subagent is a wait and is not
blocked: the host starts the next turn when that subagent reports, and that
Stop is judged as usual. Shells, monitors, and other background tasks never
defer a Stop. Codex reports no background tasks and keeps blocking.

A session that changed nothing completion freshness binds is not blocked for
a `STALE` or `READY` status. The Claude adapter also runs at SessionStart.
When the event's `source` is `startup` and no baseline exists for its
`session_id`, the adapter stores a digest of the current freshness bindings:
the active plan, the plan, spec, and config hashes, the installed kit
identity, the workspace snapshot, and for a planning project the artifact
snapshot. The baseline is one file named after the session id in
`ezpowers-sessions/` under the worktree's Git directory, created exclusively,
so a stored baseline is never replaced. Any other source, a session id that is
not a safe file name, or a binding that cannot be computed stores nothing, and
a SessionStart event always answers `{}`. At a Stop the adapter computes the
same digest and compares it with the baseline of the event's `session_id`.
When they are equal it answers with a `systemMessage` notice that names the
status and does not block. A session with no or an unreadable baseline, a
different digest, a binding that cannot be computed, or a status of `FAIL` is
blocked. Baselines older than thirty days are removed when one is written.
They are outside the workspace fingerprint and are never read by status,
verification, or certification. Codex stores no baseline and keeps blocking.

A block reason for `STALE` ends with `Run verify --plan <active plan> --all,
then certify --plan <active plan>.` and one for `READY` with `Run certify
--plan <active plan>.`

The installer's `--disable-hooks` option removes the owned completion commands
again, as `setup-contract.md` defines. A chain command is never an owned
completion command.

Optional wiki SessionEnd hooks are a separate feature. They never read or
change the completion verdict and are governed by `wiki-contract.md`.

Apart from those two exceptions, both adapters derive the same allow/block
verdict and block reason from the core status. They emit only the fields
documented by the hosts' official Stop schemas. The standard Stop payload is
identical on both hosts:

| Core verdict | Claude and Codex Stop output |
| --- | --- |
| allow | `{}` |
| block | `{"decision":"block","reason":"<core reason>"}` |
| the adapter could not evaluate | `{"systemMessage":"<notice>"}` |
| Claude only: the session changed nothing | `{"systemMessage":"<notice>"}` |

A status the runtime can read as invalid, such as unreadable state or a
missing plan, is a block with its reasons. Only a failure of the adapter
itself that the runtime does not recognise yields the notice. It does not
block, because the model cannot repair the hook, and it never changes status,
evidence, or certification. The adapter reads host input as UTF-8 and answers
with ASCII-only JSON, so a console whose locale encoding is not UTF-8 cannot
corrupt a reason. An event that cannot be read defers nothing.

The configuration wire formats differ: Claude uses a no-shell `command` plus
`args`, while Codex uses POSIX `command` and Windows `commandWindows` strings.
That storage difference must not change PASS/FAIL semantics. Codex project
hooks also require project trust and review of new or changed command hooks.

### Explicit harness-chain adapters

Chain configuration is a separate, hash-approved operation governed by
`harness-chain-contract.md`. It installs five project events and removes the
runtime-owned ordinary Stop entry for that host.

The shared deterministic verdict does not imply identical continuation:

- Claude Stop blocks a nonterminal RUNNING stop and reports the next
  evidence-backed action. It is that run's sole continuation authority. A Stop
  that arrives while a background subagent is still running is a wait: it
  neither blocks nor counts. Neither does a Stop that meets a running command
  such as a verification.
- Codex continuation belongs to one native goal. Codex Stop does not continue
  a nonterminal run; at a terminal state it emits a hook-run terminal brake.
- both hosts use SessionStart to bind installed hook identity and the current
  session, PreToolUse as a frozen-path early guard, and SubagentStart/Stop to
  bind and record independent review challenges. On Claude Code the permission
  mode is read from the first later event that reports it, and a bound
  reviewer's report may arrive through a `SubagentHandback` tool call instead
  of SubagentStop.
- those hooks keep working while a verification runs its checks, but a review
  verdict is taken only under the command lock. A reviewer's stop that arrives
  meanwhile is recorded and judged when the verification has ended.

Runtime hash checks, evidence freshness, receipt sidecars, and hard counters
remain authoritative. A hook response alone cannot certify completion.

## Integration And Frontend Evidence

A spec criterion marked `integration: true` must map to at least one
`integration`, `e2e`, or `smoke` check. The command must cross the real boundary
named by the claim; a unit test or process-survival probe is not an equivalent
oracle unless the claim is limited to that behavior.

For frontend work, use the chosen project-local browser, accessibility,
terminal, native-window, component, or visual check. The optional detector is:

```text
python .ezpowers/tools/frontend-visual-readiness.py --mode detect
python .ezpowers/tools/frontend-visual-readiness.py --mode check
```

The detector never installs tools or creates screenshots. `check` is blocking
only for lanes the architecture or plan has declared required. Visual or
accessibility claims still require a feature-specific deterministic oracle.

## Non-Substitution Rules

- Passing repository tests does not replace plan validation or required
  project checks.
- Task-scope evidence does not replace all-scope evidence.
- A carried PASS is valid only under the content-bound reuse rules. An agent's
  judgement that a check is unaffected, or a hand-picked subset of checks,
  does not replace it.
- Fresh evidence without certification is not completed work.
- Host review, reviewer text, or an agent's DONE report does not replace
  machine evidence.
- A host-run exercise of the application, such as Claude Code's `/verify`
  skill, is feedback and does not replace machine evidence.
- In a chain, main-agent review prose or an unbound reviewer does not replace a
  challenge-bound independent receipt, and a receipt does not replace checks.
- Runtime smoke does not replace a feature-specific criterion.
- A weaker command must not replace an approved oracle merely to obtain PASS.
