---
doc_type: reference
authority: canonical
status: active
---

# Architecture

EZPowers is a thin, dual-host project workflow plus a deterministic,
project-local verification runtime. It supports software projects and
planning-artifact projects without replacing Claude Code or Codex as the
execution host.

## System Context And Product Boundary

The host owns code editing, shell execution, subagents, worktrees, sandbox and
approval policy, review, and retry decisions. EZPowers owns only the parts that
must remain stable across hosts and sessions:

- settled project intent and architecture decisions;
- a repository-evidenced Markdown graph with explicit ownership and lint;
- paired frontend UX and nearest DESIGN.md contracts with pinned offline
  profiles and deterministic mapping/diff validation;
- one managed JSON contract in each feature spec and plan, with compatible
  plan-v2 dependency declarations for software work and fail-closed plan-v3
  input/deliverable declarations for planning work;
- project-specific checks represented as exact argument arrays;
- a deterministic assurance graph derived from criteria, tasks, check
  occurrences, evidence, and certification;
- check output, hashes, workspace freshness, certification, and resume state;
- opt-in, content-bound reuse of a declared check's recorded PASS;
- optional worktree-local session knowledge that has no completion authority;
- thin, optional host hook adapters over the same completion verdict.

There is no second executor, numbered execution path, mutable task-state
machine, or generic host-independent implementation-orchestration policy. A
plan-v2 dependency graph constrains only validation order and project-check
execution; it never assigns implementation work. Explicitly safe checks may
run concurrently under resource locks, while legacy plans/configuration and
all unmarked checks remain serial. The selected host performs every
implementation action.

Project configuration selects one policy adapter at a stable profile seam.
Config v1 and v2 imply the unchanged `software` adapter. Config v3 names
`software` or `planning`; planning requires plan v3. Both adapters use the
same exact-command scheduler, evidence store, freshness checks, runtime locks,
certificate core, and host hooks. The policy controls only profile-specific
validation and assurance nodes. This keeps legacy graph bytes stable while
allowing a planning project to treat repository-contained regular files such
as Markdown and workbooks as its product.

## Distribution And Installation

The plugin repository contains the fifteen retained skills and the Claude and
Codex manifests. `setup` installs the project kit into the target repository:

```text
plugin distribution
  -> .ezpowers/                  canonical runtime, config, state, ledger, kit
  -> .claude/skills/             Claude project skill copies
  -> .agents/skills/             Codex project skill copies
  -> .claude/settings.json       optional Claude Stop adapter
  -> .codex/hooks.json           optional Codex Stop adapter
  -> AGENTS.md + docs/           separately previewed documentation graph
  -> .ezpowers/wiki/             optional local session knowledge
  -> DESIGN.md                   separately previewed normative visual tokens
```

The installed `.ezpowers/ezpowers.py` is standard-library only and is the
runtime entry point after installation. The kit is self-contained: installing
or repairing a project must not require this checkout, another repository, or
a hidden user-local script. The target project root is also the Git worktree
root because Git state is part of every completion fingerprint.

Twelve skills are installed in a project, including
`explain-with-evidence`, `diagnose`, `codebase-design`,
`improve-codebase-architecture`, and `wiki`.
`hud` is intentionally excluded from the project kit. It is a plugin-only,
global Codex opt-in described in `docs/reference/codex-hud.md`.
`teach` is likewise plugin-only: an explicit learning utility whose mission,
resources, lessons, and learning records live in the directory the user
invokes it in, outside the project kit, documentation graph, wiki, and
completion evidence.
`wrap-up` is plugin-only because it looks at the sessions of every project on
the machine. Its script `scripts/session-review.py` is not part of the kit
either.

## Workflow And Data Flow

```text
every request
  -> deep-interview (while something open would change the result):
     one message, and the user's answer starts the work
  -> for a screen: a picture, compared with what the user said, and their yes
  -> implementation with host-native facilities
  -> the real result opened, four-line report
  -> wrap-up when the user ends the session

strict path (only when the user or the project asks for a certified feature)
  -> frontend-design (for UI: broad artifact + mapped DESIGN.md)
  -> design-architecture (while a boundary is unsettled)
  -> spec
  -> prepare-execute
  -> execute with host-native facilities
  -> .ezpowers verify --all
  -> .ezpowers certify

setup (once per project)
  -> profile, checks, documentation preview/apply/lint

planning profile
  -> declare byte-hashed inputs and logical multi-file deliverables
  -> map every criterion to both a task check and one deliverable
  -> produce/rework artifacts with host-native facilities
  -> verify exact project-owned checks and declared-file freshness
  -> host review
```

`deep-interview` stops the user once as a rule. It reads the project first,
then sends one message: what it understood, what finished looks like, what it
settled or leaves as it is (each with the other choice beside it), and at most
four decisions that are the user's, each with a marked recommendation. It asks
a second time only when an answer opened a new fork that changes the result.
In ordinary mode the answer authorizes the host to carry out the request,
including implementation and verification. In Plan Mode the answer continues
planning only and never becomes implementation approval if the mode later
changes. There is no second confirmation, with one exception: work that adds,
moves, or removes something on a screen starts with a picture of it. A new
sub-agent of the host compares the picture with the user's side only. What
still differs opens the message, and the build waits for the user's yes (ADR
0022). A caller that fixes its own confirmation choices keeps them.
Preselection, silence, a question back, and "wait" are not an answer, and an
action that is hard to undo, leaves the machine, costs money, or touches real
data is asked immediately before it happens.

The skill requires no companion workflow and introduces no executor, approval
record, or runtime state. The host owns the work under its normal project
instructions and permissions. For work that spans sessions or agents the
understood request is saved as one page where the project keeps notes. When
the user says they are leaving, the work starts without waiting: the message
states the choices taken for the user and a stopping point, earlier decisions
are kept, and the host's own goal or loop feature keeps the work going. ADR
0019 records the decision.

`explain-with-evidence` is an implicit presentation discipline around
user-facing explanations and result reports. It infers language from the
latest substantive natural-language request, falls back to recent conversation
when needed, and uses only alternatives, reversals, measurements, and
verification actually observed. A report on something the user will open names
what was checked, done, seen, and not checked; passing tests alone are not a
sight of the result. It does not reshape specs, plans, JSON, receipts,
certificates, or exact completion states, and it adds no task or workflow
authority.

Every session is shown a fixed text at its start with two rules: a screen is
shown before it is built, and the user is never the first to use a result. On
Claude Code the plugin's one hook prints it. On Codex the second plugin of the
marketplace does, `ezpowers-first-use` from `codex-first-use/`, so that a
release of the main plugin does not take away the user's approval. The entry
reads only that text, blocks nothing, and has no part in freshness or
completion. ADR 0021 records why the description of a skill was not enough.

`wrap-up` closes a session and lets the harness learn from it without a second
memory. The host's own memory holds the user's corrections. The session logs
the hosts already keep are the only measurement source: at most once a week
`scripts/session-review.py` reads them and prints counts, times, and the names
of the costliest checks and hooks, and the skill makes at most one offer. The
script's state file holds weekly numbers, dates, and the offers the user
answered; it holds no conversation text or command lines and is outside every
project, so it never touches freshness or completion. Nothing is changed
before a yes.

`diagnose` and `codebase-design` are implicit disciplines inside the current
request. Explicit diagnose invocation or fix/debug intent selects an
end-to-end path, but exact-red reproduction and minimisation are hard gates
before hypotheses or product-behavior edits. An adjacent failure or merely
red-capable command is not enough. If exact red cannot be produced, the host
requests the missing access, capture, or instrumentation and does not guess.
After the gate it continues through first-divergence evidence, a regression
signal, source-cause patch, original-symptom rerun, and affected checks. Only
an explicit analysis-only/no-edit request stops a reproducible path at
evidence.
`codebase-design` compares focused module interfaces and honest seams.
`improve-codebase-architecture` is explicit-only. It scans existing product
code within a frozen scope and invokes the same standard-library renderer
through a skill-local resolver in project and plugin installations. Report
schema v2 binds real source lines, decision context, semantic before/after
graphs, and input/source/report hashes in an escaped, dependency-free HTML
report under the OS temporary directory. Interface design begins only after
the user selects a candidate. The scan preserves Git status and neither
replaces `design-architecture` nor owns durable architecture artifacts.

`spec` records host-independent observable criteria. `prepare-execute` maps
each criterion to exact project checks. `execute` does not create a second
task-state machine; it implements the plan and asks the local runtime for the
completion verdict.

New specs also state whether a design context applies. UI specs carry the
broad frontend artifact and every applicable nearest `DESIGN.md`; plans and
execute preserve the same mapping. DESIGN.md tokens outrank implementation
drift. The installed standard-library validator follows a pinned, selective
Google alpha profile and uses a locally installed exact official CLI only as a
`--no-install` cross-check.

The harness chain, an approved unattended run with frozen inputs and bound
reviewers, was retired in v5.16.0. Work without anyone there to answer is
agreed in the first message and kept going by the host's own goal or loop
feature. The runtime still recognizes what a chain left behind: it rejects
evidence that carries a chain binding, answers a retired chain hook with an
empty object, and removes the owned chain handlers when the kit is refreshed.
ADR 0020 records the decision.

The optional ordinary Stop adapter maps the same status to the host and blocks
a stop while an active plan has no fresh certificate. Two host-facing rules
keep it out of the session's way without touching the verdict. A Claude Stop
that reports a running background subagent is a wait and is not blocked; the
next Stop is judged as before. An adapter that cannot evaluate status at all
warns the user instead of blocking, while a status the runtime can read as
invalid still blocks. The adapter reads host input as UTF-8 and answers with
ASCII-only JSON.

On Claude Code the adapter judges the session, not only the project. It also
runs at SessionStart and, for a session that starts fresh, stores a digest of
what completion freshness binds as one file per session id under the
worktree's Git directory; a stored baseline is never replaced. A Stop whose
status is stale or uncertified is not blocked while the same digest still
equals that baseline, and the adapter answers with a notice instead. A session
with no baseline, a different digest, or an invalid status is blocked as
before, and Codex is unchanged. The baselines are machine-local: they are
outside the workspace fingerprint and the runtime state file and never enter
status, evidence, or certification. A stale or uncertified block reason ends
with the runtime commands that move the project on. The installer can remove
the owned completion entries again. ADR 0015 records the decision.

Planning inputs are named project-relative regular files whose bytes are
hashed directly, including files ignored by Git. Logical deliverables own one
or more unique output paths and the acceptance criteria they realise. A
deliverable declares direct review or project-owned read-only inspection
checks; EZPowers does not infer formats or ship Markdown, spreadsheet, image,
or business-domain validators. Input hashes are part of the planning assurance
graph. Output hashes are recorded in verification evidence and certificates,
so outputs remain mutable during implementation but any post-verification
change becomes stale.

Deterministic checks and review are complementary for planning work too:
checks observe automatable structure, calculations, references, or rendering,
while a reviewer judges semantic completeness and cross-file consistency.

Documentation bootstrap is orthogonal to feature planning. Setup analyzes
repository evidence, stages whole-file Markdown proposals, and presents a
hash-bound preview. Apply preserves unmanaged or edited files unless explicit
adoption and force-backed replacement are approved. `.ezpowers/docs.json`
holds the graph and `ezpowers.docs` becomes a required check. `AGENTS.md` is
canonical; `CLAUDE.md` is only `@AGENTS.md`.
Graphs with DESIGN.md also register `ezpowers.design`; unmanaged design files
and profile migrations require the same explicit preview/adoption/backup
boundary as other repository documentation.

The optional `.ezpowers/wiki/` stores candidates, a derived index, a local
operation log, and backups. Keyword/tag search supports CJK without an
embedding service. Promotion binds a page to an already-authored canonical
document; it does not write or own that document. SessionEnd capture is
separately opt-in and retains only allowlisted repository metadata.

The runtime normalizes every plan through the same validation core. It derives a typed, versioned assurance graph rather than
persisting a second source of truth. Plan v2 requires explicit task
dependencies and rejects missing targets, duplicates, self-dependencies, and
cycles. Planning plan v3 retains those rules and additionally validates named
inputs, logical deliverables, criterion coverage, direct/inspected review
sources, safe contained paths, and disjoint frozen and mutable files. `trace`
exposes the stable graph hash, topological task waves, current
node states, and candidate blocking paths without exposing command output or
prompts. Dependency paths narrow investigation; they are not represented as
proof of causality.

The runtime executes checks without an implicit shell, stores logs and hashes
under `.ezpowers/evidence/`, and binds a PASS to the current spec, plan,
config, installed-kit identity, Git HEAD, tracked diff, untracked-file digest,
and, for plan-v2 evidence, the assurance-graph snapshot and hash. Config v2
sets a bounded worker cap. Concurrency is per-check opt-in and is constrained
by explicit resource locks, an implicit same-check lock, task dependencies,
and a global barrier for every unmarked check. Task failures do not suppress
downstream declared checks: every declared occurrence still receives a result
so the evidence remains complete. Required project checks remain a distinct
phase after task checks.
A bounded project-local lock keeps state consistent. Installation,
verification, certification, and every other state-writing command hold it for
the whole run; the safe child checks within one verification run are not
serialized by it. The lock is the pair `.ezpowers/runtime.lock` and
`.ezpowers/state.lock`: the second file keeps out a hook that a runtime before
5.16 started just before a refresh.
`.ezpowers/state.json` holds only revalidated resume pointers; it never turns a
stale result into PASS. Plan validation is read-only until execution explicitly
activates a resume target. Task-scope pointers are independently revalidated
for resume guidance but cannot promote the all-scope completion verdict.

The all-scope record stays bound to the whole current workspace, but a check
may opt in to content-bound reuse. A check that declares `reuse` path patterns
binds its own PASS to its exact contract, the bytes of the matching
Git-visible files, the installed-kit identity, the project profile and
planning artifact inventory, the project root, and the platform rather than to
every workspace byte. In a graph-bound flow the runtime may record that earlier
real PASS for the current occurrence without running the command again. It
copies the source logs into the new run and names the source run in the
evidence and the certificate. Only a really executed PASS from a stable run is
a source, a later executed failure of the same contract revokes it, and
`verify --no-reuse` executes every occurrence. A declared check runs at most
once per verification run however many occurrences reference it. A task-scope
run can be a source, but a task-scope result still cannot certify. Undeclared
checks and plan-v1 flows always execute as before.
The state file may hold a lazily created map that only locates candidate source
records; the source evidence bytes remain the authority.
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
`validate --plan --json` reports a read-only cost summary derived
from the plan, config, and existing evidence; it is not part of the graph,
evidence, or certificate and never changes the validation verdict. ADR 0018
records both decisions.

## Source Of Truth

- Architecture and testing decisions: project architecture artifacts.
- Observable feature claims: the spec managed JSON block.
- Task coverage and exact commands: the plan managed JSON block plus named
  checks in `.ezpowers/config.json`.
- Project product semantics: config `project_profile`; for planning, plan-v3
  `inputs` and `deliverables`.
- Assurance relationships and blocker paths: the deterministic graph derived
  from the current plan, config, evidence, and certificate;
  its topology is not a separately editable artifact.
- Completion: fresh all-scope evidence and its certificate.
- Host discovery and adapter differences:
  `docs/reference/codex-plugin-discovery.md`.
- Documentation ownership and graph rules:
  `docs/reference/documentation-contract.md`.
- Architecture creation, maintenance, and no-second-state decision:
  `docs/reference/design-architecture-contract.md` and
  `docs/decisions/0006-architecture-artifact-lifecycle.md`.
- Frontend artifact split, DESIGN.md mapping, pinned profile, and maintenance:
  `docs/reference/frontend-design-contract.md` and
  `docs/reference/design-md-profile.json`.
- Local wiki, promotion, pruning, and capture privacy:
  `docs/reference/wiki-contract.md`.
- Evidence and freshness rules: `docs/reference/verification-contract.md`.
- Assurance-graph and concurrency decision:
  `docs/decisions/0007-evidence-gated-assurance-graph.md`.
- Project profile and artifact-assurance decision:
  `docs/decisions/0008-project-profile-artifact-assurance.md`.
- Plugin-only learning-skill catalog decision:
  `docs/decisions/0009-plugin-only-teach-skill.md`.
- Content-bound check reuse decision:
  `docs/decisions/0010-content-bound-check-reuse.md`.
- Pinned-commit reuse and validation cost summary:
  `docs/decisions/0018-pinned-commit-reuse-and-verification-cost.md`.
- One-message start, seen finish, check budget, and session close:
  `docs/decisions/0019-one-message-start-and-seen-finish.md`.
- Ordinary Stop adapter wait and failure rules:
  `docs/decisions/0012-completion-hook-wait-and-failure.md`.
- Retirement of the harness chain and what a refresh cleans up:
  `docs/decisions/0020-retire-the-harness-chain.md`.

Human-readable Markdown may explain these contracts but must not duplicate or
override the managed JSON values.

## Maintenance

This file is the canonical architecture artifact for the EZPowers repository.
Update it through `design-architecture` before `spec` when a change affects a
module or host-adapter boundary, a public interface, managed data ownership, a
cross-boundary flow, runtime lifecycle or recovery, distribution/deployment,
or the verification and completion authority. Link an accepted ADR when the
decision is hard to reverse, surprising without context, and based on a real
tradeoff.

Do not edit this file merely because implementation files, dependencies, or
internal organization changed without altering those boundaries. A feature
spec records `Architecture impact: none` with evidence in that case. If
implementation discovers a different structural need, return to
`design-architecture`, update this artifact, and revalidate the spec and plan
instead of adding a post-hoc description of the code.

The documentation graph and `ezpowers.docs` check protect paths, links,
ownership, and managed bytes. They do not prove semantic freshness.
