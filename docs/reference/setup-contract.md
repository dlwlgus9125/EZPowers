# Setup Contract

This contract defines installation of the self-contained v5.16 project kit.
`setup` configures deterministic project checks and may stage the
repository-aware documentation workflow defined by
`documentation-contract.md`; it does not configure an external executor or
choose how a host performs implementation.

## Inspect First

Read project instructions, existing Markdown, manifests, source roots, package
scripts, CI files, tests, existing specs and plans, root or app-local
`DESIGN.md` files, and any
`.ezpowers/config.json` or `.ezpowers/docs.json`. Infer checks and documentation
claims only from repository evidence. Ask in one message for the required
commands, authority choices, and completion conditions that cannot be
established from the repository.

The target path must be the top level of an existing Git worktree. Installation
checks this before writing files and fails if Git is unavailable, the path is
not a worktree, or a worktree subdirectory was supplied. This is required
because completion freshness binds Git HEAD, tracked changes, and untracked
content.

The runtime requires Python 3.10 or newer and only the Python standard library.
Run `python --version` before invoking it and fail with that explicit
prerequisite when the selected interpreter is older or unavailable. Python 3.9
cannot parse the runtime, so this preflight cannot be deferred to the script.

An existing `.ezpowers/config.json` is an installed project and must be
preserved unless the user requests refresh or repair. Pre-v5 `.harness/` and
`phases/` content is retired. v5 neither reads nor translates it and leaves
those files untouched.

## Install Or Refresh

For a new project:

```text
python <plugin-root>/scripts/ezpowers.py install --project-root <project> --project-profile <software|planning>
```

Setup chooses a project-level product profile. `software` is for repositories
whose declared product is executable software. `planning` is for repositories
whose declared product is one or more planning artifacts, including arbitrary
binary or text formats; validator scripts may still live beside those
artifacts. The choice is not inferred from file extensions. Omitting the flag
retains legacy software behavior for compatibility.

For an installed project upgraded from the current plugin distribution:

```text
python <plugin-root>/scripts/ezpowers.py install --project-root <project> --refresh
```

An older v5 installation does not update implicitly. The explicit refresh
changes the installed kit identity and makes prior completion evidence stale.
Because the kit identity is part of every reuse key, it also invalidates every
content-bound reuse candidate.
If any managed target differs from its ledger hash, refresh reports every
conflict and writes none of the replacement set.

For a same-version repair from the installed kit:

```text
python .ezpowers/ezpowers.py install --project-root <project> --refresh
```

An existing project changes profile only through an explicit invocation:

```text
python .ezpowers/ezpowers.py install --project-root <project> --project-profile <software|planning>
```

Profile switching does not require or imply `--refresh`. An actual switch
preserves checks and unknown user fields and clears evidence/certificate
pointers. Omitted installs and refreshes preserve the current profile.

Add `--enable-hooks claude`, `codex`, or `both` only after the user explicitly
requests project completion hooks. Add `--enable-wiki-hooks claude`, `codex`,
or `both` only after separate explicit approval for the allowlisted SessionEnd
capture described by `wiki-contract.md`. Both defaults are `none`. Add
`--disable-hooks claude`, `codex`, or `both` when the user asks to remove the
project completion hooks again; it cannot name a host that `--enable-hooks`
names in the same call. Configuring
Claude-specific hooks requires Claude Code 2.1.217 or newer; configuring
Codex-specific hooks requires Codex CLI 0.145.0 or newer. All selected hosts
are checked before any install write.
Installation never installs a plugin, changes a global marketplace, or
configures the global HUD.

## Installed Surface

The manifest and ledger must make these files locally available:

```text
.ezpowers/
  ezpowers.py
  config.json
  state.json
  ledger.json
  kit/manifest.json
  kit/skills/<twelve-project-skills>/...
  contracts/...
  tools/frontend-visual-readiness.py
  tools/architecture-review-report.py
  tools/design-md.py
.claude/skills/<twelve-project-skills>/...
.agents/skills/<twelve-project-skills>/...
```

The twelve project skills are `setup`, `deep-interview`,
`explain-with-evidence`, `diagnose`, `codebase-design`,
`improve-codebase-architecture`, `design-architecture`, `spec`,
`prepare-execute`, `execute`, `frontend-design`, and `wiki`. `hud`, `teach`,
and `wrap-up` remain plugin-only. Engineering practices, documentation, wiki,
frontend-design, and pinned DESIGN.md profile contracts are installed with the
existing workflow contracts. The explanation skill's Apache-2.0 license and
adaptation notice are installed beside its `SKILL.md` without being loaded as
prompt context.

Each manifest source and installed target is SHA-256 verified. Canonical skill
files and both host copies are byte-identical. The ledger records the kit
version, installation source, timestamp, and each managed file hash. Missing
sources, unsafe paths, hash drift, or host-copy drift fail installation.

Every install or refresh also validates the complete config schema before
writing managed files. Installation and other state-writing operations use a
bounded project-local `.ezpowers/runtime.lock`; concurrent writers fail with a
clear busy result rather than interleaving state. They hold
`.ezpowers/state.lock` for the same time, because hooks of a kit older than
5.16 took only that file. Both lock files are runtime state and are excluded
internally from workspace fingerprints. The installer does not edit the target
project's `.gitignore`; a project may add the exact `.ezpowers/runtime.lock`
and `.ezpowers/state.lock` paths to its ignore file if it wants Git to hide
them.

## Managed File Ownership

Installation may create a missing managed file or replace a file whose bytes
still match its previous ledger hash. A user-modified managed file is a
conflict: preserve it, report the path, and exit non-zero. Do not synthesize a
missing skill, contract, runtime, or tool from prompt text.

Unknown fields in user-owned configuration are preserved. Refresh is repair,
not authority to overwrite a customized managed file.

## Config Schema And Project Profile

New software `.ezpowers/config.json` files retain schema version 2:

```json
{
  "schema_version": 2,
  "project_name": "example",
  "verification": {"max_parallel_checks": 4},
  "checks": {
    "unit": {
      "argv": ["python", "-m", "unittest"],
      "cwd": ".",
      "timeout_seconds": 120,
      "kind": "test",
      "concurrency": {
        "safe": false,
        "resource_locks": []
      }
    }
  },
  "required_checks": ["unit"]
}
```

`verification.max_parallel_checks` is an integer from 1 through 32. Check
concurrency is an explicit v2/v3 contract governed by `plan-contract.md` and
`verification-contract.md`; missing or false safety is a global barrier.
Existing schema-v1 config is still valid, is never rewritten by refresh, and
always executes serially. Moving an existing project to v2 is a deliberate
configuration edit with project-specific safety evidence, not an installer
migration.

Planning configuration uses fail-closed schema version 3:

```json
{
  "schema_version": 3,
  "project_name": "planning-example",
  "project_profile": "planning",
  "verification": {"max_parallel_checks": 4},
  "checks": {},
  "required_checks": []
}
```

Schema v3 requires `project_profile` to be exactly `software` or `planning`.
Config v1/v2 has implicit `software` behavior and rejects that field. Planning
requires plan schema v3; software accepts only plan v1/v2 even when an
explicitly migrated software config remains at config v3. This version split
makes older runtimes reject planning contracts instead of silently treating
them as software.

Check IDs are 1-64 characters, start with a letter, and contain only letters,
digits, `.`, `_`, or `-`. `argv` is a non-empty string array executed without
an implicit shell. `cwd` is an existing project-relative directory with no
traversal. `timeout_seconds` is an integer from 1 through 86400. `kind` is one
of `build`, `custom`, `e2e`, `integration`, `lint`, `security`, `smoke`,
`static`, `test`, `typecheck`, or `visual`. Placeholder/no-op commands,
explicit shell pipelines, redirections, control operators, PowerShell encoded
or opaque command forms, and `cmd /K` are invalid. A literal operator-looking
argument passed to an ordinary direct executable is not treated as a shell
pipeline.

`reuse` is an optional v2/v3 check field governed by `plan-contract.md` and
`verification-contract.md`. Register it only when repository evidence shows
which Git-visible paths the check reads; never infer it from a command name,
and never add it to the runtime-registered `ezpowers.docs` or
`ezpowers.design` checks.

Every `required_checks` entry must name a check in `checks`. Required checks
are verified in addition to every plan task check during `verify --all`; a
required check that declares `reuse` is carried or shared under the
verification contract instead of executing again.

## State Initialization

`.ezpowers/state.json` starts with schema version 1, no active plan, no all- or
task-scope evidence pointers, and no certificate pointer. State is a resume
index, not completion evidence; every pointer is revalidated against the
evidence files, exact scope/inventory, installed kit, and current workspace.
Malformed pointer containers fail closed. Plan validation is read-only unless
the caller supplies `--activate`; that explicit transition changes the resume
target and invalidates pointers only when the selected plan changes.
A `reuse_candidates` map appears only after a check that declares `reuse` has
really passed. It only locates candidate source records, is revalidated
against the evidence on every use, is ignored when malformed, and is cleared
by a profile change.

## Retired Harness Chain

The harness chain, an approved unattended run with frozen inputs and bound
reviewers, was retired in 5.16.0. `install --refresh` cleans up what an older
kit left in a project:

- it removes the chain handlers from SessionStart, Stop, PreToolUse,
  SubagentStart, and SubagentStop of both hosts, exactly as 5.2 to 5.15 wrote
  them. A handler that somebody extended, every other handler of the same
  event or group, and a host file that never names the runtime stay as they
  are. The output names each file it cleaned and says when that file has no
  completion hook left;
- it removes the retired skill and contract and the folders they leave empty.
  A user-modified copy is a conflict like any other managed file;
- it closes a run that had not finished as `NEEDS_REAPPROVAL` and says so.

The host files are written after the kit and its ledger. When one of them
cannot be written, the command fails with its name, the kit is complete, and
the same command can be run again.

`.ezpowers/chain.json`, `.ezpowers/approvals/`, recorded chain evidence, and
the `chain_*` keys of the state file stay as user records and are not read. A
session that started before the refresh may still call `chain hook`, which
answers `{}`. Every other `chain` command exits 2 and names the replacement.
Applying a chain had removed the ordinary completion hook of that host, so a
project that wants one asks for `--enable-hooks` again.

## Pre-v5 Clean Break

When no v5 config exists, installation creates the small default v5 config-v2
from repository identity only. Retired pre-v5 files remain user-owned and
untouched; they are not configuration inputs, warning sources, or command
sources. A user who wants an old check retained must confirm it as a new
exact-argv v5 check.

## Documentation Bootstrap

Documentation bootstrap is a separate setup lane governed by
`documentation-contract.md`. The setup skill may interpret `--refresh-docs`,
but that flag is not passed to the runtime installer. It analyzes the
repository, stages a bundle under `.ezpowers/staging/`, previews its exact
effect, and applies it only with the matching preview hash.

Ordinary `install --refresh` updates or repairs only manifest-owned kit files.
It never creates, adopts, or replaces repository documentation. A ready graph
must include canonical `AGENTS.md`, exact `CLAUDE.md` import shim, and
`docs/INDEX.md`; it records ownership and hashes in `.ezpowers/docs.json` and
adds `ezpowers.docs` to required checks. Existing unmanaged documents are
preserved unless the bundle marks explicit adoption and the user authorizes a
force-backed apply.

Analysis also discovers an existing canonical architecture, C4, arc42, or
organization-standard document and registers it without relocation or
duplication. When none exists but repository evidence shows multiple
meaningful runtime/module/deployment boundaries or consequential API/data
ownership, setup leaves the graph incomplete and hands authorship to
`design-architecture`; it does not synthesize plausible boundaries. The
default new primary path is root `ARCHITECTURE.md`.

Analysis detects existing root and frontend-local `DESIGN.md` files and reports
candidate frontend roots. It does not auto-adopt, relocate, normalize, or
migrate them. A newly managed DESIGN.md uses validator `design-md` and an
explicit retained profile. When a ready graph contains such entries, exactly
one broader `frontend-design` role supplies their mappings and setup also
registers `ezpowers.design`. Old-profile migration follows the ordinary
preview, explicit approval, and backup rules; installer refresh alone never
changes repository design documents.

## Ordinary Optional Hook Adapters

With explicit opt-in, merge one owned Stop command into
`.claude/settings.json` and/or `.codex/hooks.json`. Resolve and safely quote
the current Python executable and the installed runtime as absolute paths so a
host session started below the project root still reaches the same runtime:

```text
<absolute-python> <absolute-project>/.ezpowers/ezpowers.py hook --host claude
<absolute-python> <absolute-project>/.ezpowers/ezpowers.py hook --host codex
```

The host configuration shapes are intentionally different. Claude stores the
absolute Python executable in `command` and the remaining tokens in `args`, so
no shell quoting is needed. Codex stores a POSIX-safe `command` plus a Windows
`commandWindows` string because its hook schema does not expose a separate
argument array. Both invoke the same installed runtime and emit the same Stop
payload: `{}` when stopping is allowed, or
`{"decision":"block","reason":"..."}` when it is not. The wait for a running
background subagent on Claude Code and the notice for an adapter failure are
defined in `verification-contract.md`.

For Claude Code, also merge one owned SessionStart command with the same
arguments and the matcher `startup`; it stores the session baseline that
`verification-contract.md` defines. Codex gets the Stop command only.
`install --refresh` adds the SessionStart command to a project whose
`.claude/settings.json` already holds the owned Stop command, changes nothing
else in that file, and runs no new host version check for it. A second refresh
leaves the file byte-identical. A session that was already running has no
baseline and is blocked as before.

`--disable-hooks` removes the owned completion commands of the named host from
Stop and SessionStart, removes an event list it leaves empty, and writes
nothing when no owned command exists. It works with and without `--refresh`.
Wiki hooks and commands EZPowers does not own stay in place.

Preserve unrelated settings and hooks. A conflicting non-object hook structure
is an installation conflict. Codex project hooks require a trusted project and
review of a new or changed command hook through `/hooks`; report that required
host step rather than claiming the hook is active immediately.

With separate explicit wiki approval, merge one owned SessionEnd command into
the same host file:

```text
<absolute-python> <absolute-project>/.ezpowers/ezpowers.py wiki capture --host claude
<absolute-python> <absolute-project>/.ezpowers/ezpowers.py wiki capture --host codex
```

Completion and wiki hooks are identified and updated independently, so
enabling both cannot replace one with the other. Wiki handlers use a five
second timeout, return `{}`, and never influence the completion verdict. Their
strict capture and privacy contract is `wiki-contract.md`.

The Stop adapter only maps current certification status. It is a completion
check, not a way to keep a session working.

## Verification And Report

Run the installed runtime:

```text
python .ezpowers/ezpowers.py status --json
python .ezpowers/ezpowers.py docs status --json
python .ezpowers/ezpowers.py validate --spec <spec-path>
python .ezpowers/ezpowers.py validate --plan <plan-path>
```

Run only the validation commands whose artifacts already exist. Report managed
and preserved files, configured checks and required checks, ledger path, host
prerequisite results, hook choice and trust follow-up, conflicts, and unresolved
project completion criteria. Report documentation status and backup paths, and
report completion-hook and wiki-hook choices separately. Setup ends there:
ordinary work goes straight to the host. Name `design-architecture` or `spec`
only when the user asks for that artifact or for a certified feature.
