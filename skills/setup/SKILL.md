---
name: setup
description: Use when the user explicitly asks to initialize, install, repair, refresh, or bootstrap repository documentation with EZPowers project-local workflow tooling.
disable-model-invocation: true
---

# Setup

Install a self-contained project kit, select the target project's product
profile, record its real completion checks, and optionally bootstrap a repository-evidenced
documentation graph. Do not create product code, select host models, configure
a global HUD, or add an external executor.

## Load the contract

Read `setup-contract.md`, `documentation-contract.md`, and
`verification-contract.md` from
`.ezpowers/contracts/` when installed. Before the first install, resolve the
same files from the plugin distribution's `docs/reference/` directory. Read
`wiki-contract.md` too when wiki storage or capture hooks are requested. Those
contracts own the config schema, allowed check kinds, pre-v5 retirement policy,
documentation graph, managed-file ownership, privacy boundary, and hook shape;
do not copy or reinterpret their rules.

## Inspect

Read repository instructions, existing Markdown including root or app-local
`DESIGN.md` and existing architecture/C4/arc42 documents, manifests, scripts,
CI files, tests, source boundaries, and any
`.ezpowers/config.json` or
`.ezpowers/docs.json`. Require the target path to equal the Git worktree root.
Before invoking the runtime, run `python --version` and require Python 3.10 or
newer; if it is unavailable, stop with that prerequisite instead of attempting
installation. Infer commands and documentation claims only from repository
evidence. Ask one question at a time for a required command, authority choice,
or completion condition that cannot be established from the repository.

## Install or refresh

For a new installation, run the plugin copy:

```text
python <plugin-root>/scripts/ezpowers.py install --project-root <project> --project-profile <software|planning>
```

Choose `software` when the repository's product is executable software.
Choose `planning` when its declared product is a set of planning artifacts,
including multi-file Markdown, spreadsheets, or other binary/text files. A
planning repository may still contain validator scripts; file extension alone
does not choose the profile. Omission remains compatible software behavior,
but new interactive setup must make the choice explicit.

When an installed project must be upgraded from a newer plugin distribution,
run the plugin copy explicitly with refresh:

```text
python <plugin-root>/scripts/ezpowers.py install --project-root <project> --refresh
```

For a same-version repair from the already installed local kit, run:

```text
python .ezpowers/ezpowers.py install --project-root <project> --refresh
```

Change an existing project only with an explicit profile option; this does not
imply a kit refresh:

```text
python .ezpowers/ezpowers.py install --project-root <project> --project-profile <software|planning>
```

An actual profile change clears completion pointers and makes a nonterminal
chain require a new approval. Omitted refreshes preserve the selected profile.

Add `--enable-hooks claude`, `codex`, or `both` only after explicit user
approval. Add `--enable-wiki-hooks claude`, `codex`, or `both` only after a
separate explicit approval for allowlisted SessionEnd capture. Both defaults
are `none`. On Claude Code `--enable-hooks` writes a Stop entry and a
SessionStart entry; a refresh adds the SessionStart entry where the Stop entry
already exists. Add `--disable-hooks claude`, `codex`, or `both` when the user
asks to remove the completion hooks; other hooks stay. Before configuring Claude features require Claude Code 2.1.217 or
newer; before configuring Codex features require Codex CLI 0.145.0 or newer.

Update `.ezpowers/config.json` with only confirmed project checks, using the
canonical exact-argv schema. Software installations retain config schema v2
with a bounded worker cap. Planning installations use fail-closed config
schema v3 with `project_profile: planning`; explicit migration back to
software retains schema v3 with `project_profile: software`. Existing v1/v2
software config is preserved across refresh and remains compatible.
Never infer `concurrency.safe` from a command name. Never infer a `reuse` declaration
from a command name either: register one only when repository evidence shows
which Git-visible paths the check reads, start broad (`**` minus
documentation), include the check's own script, runner configuration, and
lockfiles, and leave network-, clock-, or environment-dependent
checks undeclared. Both are claims about what the check really does: `safe` is
a safety contract, not a speed hint, and an incomplete `reuse` declaration can
produce a false PASS.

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

Prefer several real checks with honest selections over one
coarse command only when each part already exists as a real command.
Preserve unknown user fields. Pre-v5
`.harness/` and `phases/` content is retired: leave it byte-for-byte untouched,
do not inspect it as configuration, and do not translate it. It remains
user-owned, and an old check returns only when the user confirms it as a new
exact-argv check. Never overwrite a managed file after the installer reports a
conflict: a conflict is a file the user modified, and refresh is repair, not
authority to overwrite it.

## Bootstrap or refresh documentation

Run this lane on first setup unless the user declines documentation, and when
the setup invocation includes `--refresh-docs`. This is a skill workflow flag;
do not pass it to the runtime's `install` command. Ordinary installer
`--refresh` repairs the kit and never rewrites project documentation.

Follow `documentation-contract.md`:

1. Map existing authority and repository evidence.
2. Select the smallest adaptive document set. Always include canonical
   `AGENTS.md`, exact `CLAUDE.md` import shim, and `docs/INDEX.md`; preserve
   existing user documents as external unless adoption is explicit. Detect
   existing architecture and DESIGN.md candidates without auto-adopting,
   relocating, or migrating them.
3. Write the proposal only under `.ezpowers/staging/<unique-bundle>/`, including
   `bundle.json`.
4. Run `docs preview --json` and present every create, update, adoption,
   replacement, and conflict.
5. Apply with the returned preview hash only after the user has accepted any
   adoption or force-backed replacement. Never hand-edit `.ezpowers/docs.json`.
6. Run `docs lint --json`. A ready graph must register `ezpowers.docs` as a
   required project check. A graph with DESIGN.md also requires one paired
   frontend-design mapping and registers `ezpowers.design`.

Do not synthesize generic architecture or testing prose, generate one file per
directory, or modify specs/plans in this lane. Stage an incomplete graph or ask
one focused question when a required claim has no evidence.
When multiple meaningful module, service, runtime, deployment, API, or data
ownership boundaries require a primary architecture artifact and none exists,
leave the graph incomplete and hand authorship to `design-architecture`. Its
default path is root `ARCHITECTURE.md`; setup never fills it with guessed
boundaries.

## Verify and report

Run the installed runtime:

```text
python .ezpowers/ezpowers.py status --json
python .ezpowers/ezpowers.py docs status --json
```

Validate any existing spec or plan using the exact commands in the contracts.
Treat Git-root mismatch, missing runtime, manifest or ledger hash drift,
host-copy drift, invalid config, documentation lint failure, unsupported
Python, and managed-file conflict as setup failure.

Report the selected project profile, installed and preserved paths,
configured/required checks, host
prerequisite results, documentation graph status and backups, completion-hook
choice, wiki-capture choice, ledger path, and unresolved completion criteria. Use
`deep-interview` only when material ambiguity or a plausible consequential
blind spot remains. Otherwise continue to `frontend-design` for unresolved
product-surface decisions, then
`design-architecture` or `spec` as needed.
