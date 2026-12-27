# Plan Contract

This contract maps every spec criterion exactly once to dependency-constrained
work and exact project-local checks. The dependency graph constrains plan
validation and check execution only; it does not decide how Claude Code or
Codex edits, delegates, isolates worktrees, reviews, or retries.

## Preflight

Read the selected valid spec, its `design_context`, architecture and
frontend-design artifacts, every applicable nearest `DESIGN.md`,
repository instructions, the registered documentation graph when present,
source and tests, CI commands, and
`.ezpowers/config.json`. Run:

```text
python .ezpowers/ezpowers.py validate --spec <spec-path> --json
```

Return to `spec` when a claim is ambiguous or cannot be automated without
weakening it. Add a prerequisite when the project lacks a required adapter.
Return to `design-architecture` when the proposed work would contradict the
spec's architecture impact or invent a new structural boundary.

## Human-Readable Plan

Write the plan under `docs/plans/`. Explain the goal, ordered vertical slices,
dependencies, expected files, architecture/design constraints, non-goals, and
risks in Markdown. Carry the spec's architecture artifact paths into those
constraints; architecture is settled input, not a cosmetic documentation task
at the end of implementation. Keep the machine coverage and command data in
one managed block.

Put any criterion that needs a deployed system or a later observation into a
separate rollout spec and plan so the build plan can be certified before
deployment. For a screen a person uses, an emulator or a test copy comes before
deployment, so its real use stays in the build plan.

### How Much To Plan

- Write as few checks as prove the claims. One check may prove several
  criteria; a separate check for each criterion is not a goal.
- A check earns its time by being able to change what happens next. When
  nothing in this work can change its result, as with one that judges a commit
  an earlier run judged, return to `spec` to drop the criterion or to state
  what is still open, and cite the known result in prose. A regression check
  is not one of these: this work could break what it covers.
- Fewer checks never means leaving out the real use of a screen: the user
  would then be the first to try it.
- Link background instead of copying it.

## Managed JSON Block

````markdown
<!-- ezpowers:plan:start -->
```json
{
  "schema_version": 2,
  "spec": "docs/specs/example.md",
  "checks": {
    "feature-cli": {
      "argv": ["python", "-m", "unittest", "tests.test_feature"],
      "cwd": ".",
      "timeout_seconds": 120,
      "kind": "test",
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
      "criteria": ["AC-1"],
      "checks": ["feature-cli"]
    }
  ]
}
```
<!-- ezpowers:plan:end -->
````

The block markers occur exactly once and contain one fenced JSON object.

Planning-profile projects use schema v3 and add an artifact contract:

```json
{
  "schema_version": 3,
  "spec": "docs/specs/planning-example.md",
  "inputs": [
    {"id": "source-workbook", "path": "inputs/source.xlsx"}
  ],
  "deliverables": [
    {
      "id": "launch-package",
      "paths": ["deliverables/launch-plan.md", "deliverables/budget.xlsx"],
      "criteria": ["AC-1", "AC-2"],
      "input_ids": ["source-workbook"],
      "review": {"mode": "inspected", "checks": ["inspect-budget"]}
    }
  ],
  "checks": {
    "inspect-budget": {
      "argv": ["python", "scripts/inspect_budget.py", "deliverables/budget.xlsx"],
      "cwd": ".",
      "timeout_seconds": 120,
      "kind": "integration",
      "concurrency": {"safe": false, "resource_locks": []}
    }
  },
  "tasks": [
    {
      "id": "T1",
      "depends_on": [],
      "criteria": ["AC-1", "AC-2"],
      "checks": ["inspect-budget"]
    }
  ]
}
```

## Plan Rules

- `schema_version` is `1`, `2`, or `3`. Version 1 is a compatibility contract: it
  has no dependency or concurrency fields and always executes serially.
  Newly authored software plans use version 2. Planning-profile plans require
  version 3. A plan cannot override the project profile.
- `spec` is a contained project-relative path to a valid managed spec;
  absolute POSIX or Windows paths and drive-prefixed paths are invalid.
- `tasks` is a non-empty array with unique IDs that follow the same 1-64
  character identifier rule as spec criteria.
- Every version-2 task has a `depends_on` string array. Dependencies name
  current task IDs and may point forward in declaration order, but duplicates,
  missing targets, self-dependencies, and cycles are invalid. Stable
  topological waves preserve declaration order among simultaneously ready
  tasks. A version-1 plan that contains `depends_on` is invalid rather than
  silently ignoring it.
- Every task has a non-empty `criteria` array and `checks` array.
- Every spec criterion appears in exactly one task. Unknown, duplicate, or
  uncovered criteria fail validation.
- Optional top-level `checks` is an object of named checks. Every declared
  top-level check is used by a task.
- A task check is either a named check from the plan or config, or an inline
  check object that includes its own unique `id`.
- Check IDs do not collide across config, plan, and inline checks.
- A criterion with `integration: true` is mapped to at least one
  `integration`, `e2e`, or `smoke` check.

### Planning Artifact Rules

- `inputs` is an array of unique `{id, path}` objects. Each path names an
  existing project-relative regular non-symlink file. Inputs are byte-hashed;
  there is no UTF-8 or extension requirement.
- `deliverables` is a non-empty array of unique logical groups. Every group has
  one or more explicit output file paths, one or more criteria, an `input_ids`
  array, and a review contract. A group may own multiple files.
- Every criterion belongs to exactly one task, at least one real check, and
  exactly one deliverable. Every input is referenced by a deliverable.
- Input and output paths are unique and disjoint after canonical resolution.
  Absolute paths, traversal, `.git`, `.ezpowers`, directories, globs, missing
  inputs, and symlinks fail validation. Output files may be absent while the
  plan is being prepared but must exist before verification.
- `review.mode: direct` requires an empty `checks` array and exposes the
  declared output bytes to the bound artifact reviewer.
- `review.mode: inspected` requires one or more named project/config checks.
  Each named check must be used by a task covering that deliverable's criteria
  and must inspect read-only. Its exact stdout/stderr logs become the allowed
  review sources.
- EZPowers supplies no built-in Markdown/XLSX parser or format whitelist. The
  project owns validators and their dependencies; the runtime owns exact argv,
  execution, logs, hashes, freshness, and certification.

Named checks in `.ezpowers/config.json` provide stable project commands.
Plan-local checks are appropriate for feature-specific filters or oracles.
An undeclared check referenced more than once runs once per reference, so avoid
mapping the same undeclared config check as both a task check and a required
project check unless running it twice during `verify --all` is intentional. A
check that declares `reuse` runs once per verification run however many
occurrences reference it.
When documentation status is ready, `ezpowers.docs` is a required project
check and must remain exact.
When its graph contains DESIGN.md, `ezpowers.design` is also required and must
remain exact.

## Exact Check Contract

```json
{
  "id": "feature-cli",
  "argv": ["python", "-m", "unittest", "tests.test_feature"],
  "cwd": ".",
  "timeout_seconds": 120,
  "kind": "test",
  "concurrency": {
    "safe": true,
    "resource_locks": ["read-only-repository"]
  }
}
```

- `argv` is a non-empty array of non-empty strings. It is passed directly to
  the operating system with no implicit shell.
- `cwd` is an existing project-relative directory contained by the project
  root; absolute POSIX or Windows paths and drive-prefixed paths are invalid.
- `timeout_seconds` is an integer from 1 through 86400.
- `kind` is `build`, `custom`, `e2e`, `integration`, `lint`, `security`,
  `smoke`, `static`, `test`, `typecheck`, or `visual`.
- `concurrency` is available only in plan/config schema v2 or v3. `safe` is a
  boolean and `resource_locks` is a duplicate-free array of stable identifiers.
  Missing `concurrency`, or `safe: false`, is a global execution barrier. The
  runtime also adds an implicit same-check lock to every occurrence. Mark a
  check safe only after serial/parallel outcome equivalence and workspace
  behavior have been measured; the declaration is a safety contract, not a
  speed hint.
- `reuse` is optional and available only in plan/config schema v2 or v3. Its
  `paths` and optional `exclude` arrays name the project-relative path
  patterns whose content determines the check's outcome.
  `verification-contract.md` defines the pattern language, the reuse key, and
  when a recorded PASS is carried instead of executed. The declaration is a
  correctness contract, not a speed hint: an incomplete selection can carry a
  PASS that a real run would fail.
- `echo`, `true`, trivial zero-exit snippets, shell pipelines, redirections,
  opaque PowerShell command forms, `cmd /K`, path traversal, and synthetic PASS
  output are invalid.

Preserve the exact argv tokens established by repository evidence. Do not
convert a command to a shell string or drop a feature filter for convenience.

### Declaring Reuse

Declare `reuse` only for a check whose outcome is determined by the check
contract, selected Git-visible files, and any history fixed by the pins below.

- Start broad, for example `{"paths": ["**"], "exclude": ["docs/**"]}`, and
  narrow the selection only with repository evidence. A missing exclusion
  costs an unnecessary run; a missing path can carry a false PASS.
- Always select the check's own script, runner configuration, and lockfiles.
- Leave undeclared any check that depends on the network, the clock,
  environment variables, tool versions outside the repository, or another
  check's Git-ignored output.
- Split a coarse command into several checks only when each part is a real
  existing command and their union covers the original scope.
- A plan never adds, narrows, or removes a declaration merely to shorten a
  run, and a declaration is not changed during `execute`.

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

Use one named config check with a valid `reuse` declaration for a command
used by several plans so its PASS can carry between plans. Set the timeout
from measured execution time with margin for normal variation. Put check
inputs in argv or selected tracked files because evidence records argv and
the reuse key binds selected content.

## UI And Delivery Work

For `design_context.required: true`, carry constraints from the broad frontend
artifact and each listed nearest `DESIGN.md` into task descriptions. Include
an implementation-alignment task whenever current code differs; do not rewrite
the intended tokens to match drift. Review an existing token contract with
`design-md.py diff`.

When a ready documentation graph already supplies `ezpowers.design`, preserve
that exact required check. Otherwise add this plan-local static check:

```text
python .ezpowers/tools/design-md.py check-project --project-root . --frontend-design <artifact> --json
```

Bind observable UI claims to real visual, accessibility, browser, terminal, or
native-window checks. Detect configured visual lanes with:

```text
python .ezpowers/tools/frontend-visual-readiness.py --project-root . --design-artifact <artifact> --mode check --json
```

Use it as a gate only when the architecture or a prerequisite declares that
lane required. Missing tooling produces a prerequisite task, not a weaker
oracle.

Bind every visual and interaction criterion to a real check. For each user
flow, at least one check drives the running product on the kind of device the
user has: open, act, go back. A render test with a stand-in, a gallery picture,
or a server call is not that check. A missing command is not a missing tool:
look in the install folders, `%LOCALAPPDATA%` and its `Programs` included, and
when there is none, setting one up (an emulator, a test copy) is the first task.

An outcome that no check can observe even then is reported to the user before
implementation instead of being replaced by a weaker check. Give it back to
`spec` as an open risk, and never end a plan with a checklist for the user: a
person who gets one is the first to use the screen.

## Validation And Handoff

Run:

```text
python .ezpowers/ezpowers.py validate --plan <plan-path> --json
python .ezpowers/ezpowers.py trace --plan <plan-path> --json
```

Before plan approval, report the summed timeout, always-executing occurrences
and check ids, and recorded durations from `validate --plan --json` so the
user can judge the cost of an all-scope run.

Validation reports the stable assurance-graph hash and topological task waves.
`trace` reports the sorted typed graph and current blocking paths without
command logs, prompts, or request text. Report the plan path, task waves, exact
criterion coverage, each exact check, project required checks, graph hash, and
unresolved prerequisites. Continue to `execute` only with a valid plan; the
host chooses its own implementation mechanics.
