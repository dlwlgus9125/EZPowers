# EZPowers Agent Guide

EZPowers is a dual-host workflow plugin for Claude Code and Codex. It helps the
host take a request to the result the user meant, and it keeps repository
documentation, project-specific checks, completion evidence, and resume state
in the target repository. The hosts implement and orchestrate; EZPowers gives
both of them the same local completion verdict.

## Start Here

1. This file.
2. `PROGRESS.md`: what is in the tree, what is open, and what comes next.

Open anything else when the task needs it. `docs/INDEX.md` lists the contracts
and decisions, `feature_list.json` holds the acceptance criteria and evidence
of each feature, and `docs/reports/` holds the history.

Preserve user changes shown by `git status --short --branch`. Use repository
evidence before conversation memory.

## Current Workflow

```text
any request:
deep-interview, when something open would change the result
      -> one message; the user's answer starts the work
      -> for a screen: a picture first, until the user says yes to it
      -> the host does the work
      -> use the real result first, as the user will, then the four-line report
      -> wrap-up, when the user ends the session

strict path, only when the user or the project asks for a certified feature:
design-architecture (when technical boundaries are unsettled)
      -> spec -> prepare-execute -> trace -> execute -> verify -> certify

once per project:
setup (select software or planning profile) -> documentation preview/apply/lint
```

Plugin invocation differs by host: Claude Code uses `/ezpowers:<name>` and
Codex uses `$ezpowers:<name>`. Project-local copies use the host's normal local
skill syntax. See `docs/reference/codex-plugin-discovery.md`.

Roles are intentionally narrow:

- `deep-interview`: one message with what was understood, what finished looks
  like, what was decided for the user, and at most four decisions that are the
  user's. The answer starts the work; there is no second confirmation, except
  that work on a screen starts with its picture: compared by a new sub-agent
  with what the user said, differences first, built after the user's yes (ADR
  0022). In Plan Mode it continues planning only and never becomes
  implementation approval. It also sizes the work and ends with the first real
  use of the result: on each device the user has, with real content, in every
  place the change reaches, and back out. The user is never the first to use
  it, and a wish for speed cuts repeated checks only (ADR 0021).
- `explain-with-evidence`: implicit presentation guidance for explanations and
  result reports. It matches the user's active conversational language, asks
  for the first real use and for what was checked, done, seen, and not
  checked, and never reshapes fixed artifacts or completion verdicts. Few
  sessions load a skill, so every session is shown both rules, the picture and
  the first use, at its start: on Claude Code by the plugin's only hook
  (`hooks/first-use.txt`), on Codex by a plugin of its own
  (`codex-first-use/`), because each change of a Codex plugin with a hook asks
  its users for a new approval.
- `wrap-up`: implicit and plugin-only. It closes what the session opened,
  keeps up to three of the user's corrections in the host's memory, and at
  most once a week offers one measured change that is applied only after a yes.
- `diagnose`: exact-reproduction-gated bug fixing, end to end by default. It
  forbids hypotheses and product edits until the user's symptom has run red
  and been minimised, then continues through a source-cause patch and
  original-symptom verification. Without exact red it requests the missing
  evidence and does not guess; only an explicit analysis-only/no-edit request
  stops an otherwise reproducible path before changes.
- `codebase-design`: implicit focused advisory for deep modules, small
  interfaces, honest seams, and refactor-surviving tests.
- `improve-codebase-architecture`: explicit-only product-code scan that
  renders a temporary offline report and explores one selected candidate; it
  does not audit the workflow harness or implement the refactor.
- `spec`: settled decisions only, about twelve observable criteria at most,
  one of them the real use of each user flow on a screen.
- `prepare-execute`: criterion coverage with as few exact project checks as
  prove it. A stand-in never proves the real use of a screen, and no plan ends
  with a checklist for the user.
- `execute`: host-native implementation followed by local verify/certify.
- `setup`: first installation with `--project-profile software|planning`;
  `--refresh` repairs or updates an installation and never changes the profile;
  `--refresh-docs` is a skill workflow flag for conflict-safe documentation
  staging, not an installer flag. There is no separate reset skill.
- `wiki`: local knowledge query, capture, promotion, and pruning; candidates
  never override repository evidence, and risky operations still require
  explicit preview/approval.
- `frontend-design`: explicit, independent advisory skill. It writes design
  documents into the project, so neither host opens it by itself. `hud`:
  explicit, plugin-only global Codex utility. `teach`: explicit, plugin-only
  learning utility that works in the directory the user invokes it in. Neither
  `hud` nor `teach` adds documentation, verification, completion, or workflow
  authority.

Before specifying a change to module/service boundaries, public interfaces,
data ownership, cross-boundary flows, lifecycle, deployment, or verification
boundaries, read the canonical architecture artifact from `docs/INDEX.md` and
settle the change through `design-architecture`. Update that artifact before
`spec`; if implementation needs a different boundary, return through design
and revalidate the spec/plan. Behavior-preserving work should record no
architecture impact and avoid documentation churn.

For UI or frontend maintenance, read `docs/ux/frontend-design.md` and resolve
the nearest mapped `DESIGN.md` before editing. The broad artifact owns UX,
state, responsive, accessibility, and visual-QA decisions; `DESIGN.md` owns
normative tokens and reusable-component styling. A nearer app mapping overrides
the root mapping without merging. Align code to the document unless the user
has explicitly approved a design-contract change.

## Responsibility Boundary

- Claude Code or Codex owns editing, shell execution, subagents, worktrees,
  sandboxing, retries, code review, and keeping a session at work.
- EZPowers owns the registered documentation graph, managed spec/plan data,
  project-specific argv checks, real command execution, hashed evidence,
  certification freshness, and resume state.
- The assurance graph is a deterministic view over those authorities. It may
  order ready check processes, but it never assigns implementation work,
  selects agents/models, or becomes a second mutable task state machine.
- `AGENTS.md` is canonical project guidance. Claude projects use an exact
  `CLAUDE.md` import shim containing `@AGENTS.md`.
- `.ezpowers/wiki/` is local supporting memory, excluded from completion
  freshness, and never a canonical or completion authority.
- Do not reintroduce model routing, shipped reviewer agents, plan-to-phase
  conversion, numbered execution paths, an implicit external executor, or the
  retired harness chain (ADR 0020).
- Hook adapter values follow the hosts' observed hook payloads. Change them
  from a recorded live payload, not from documentation alone.
- Do not claim identical host capabilities. Only the core EZPowers verdict is
  host-independent; hook response schemas remain thin host adapters.

## Source of Truth

- Project config: `.ezpowers/config.json`
- Documentation graph: `.ezpowers/docs.json`
- Canonical architecture: the artifact indexed by `docs/INDEX.md`
- Local supporting knowledge: `.ezpowers/wiki/`
- Resume/evidence pointer: `.ezpowers/state.json`
- Runtime: `scripts/ezpowers.py`
- Distribution manifest: `project-kit/v5.16.4/manifest.json`
- Start text for Codex: `codex-first-use/`, never part of a version bump
- Specs and plans: `docs/specs/`, `docs/plans/`
- Canonical contracts: `docs/reference/*-contract.md`
- Product state: `PROGRESS.md`, `feature_list.json`
- Audit records and history: `docs/reports/`

The installed runtime, manifest, skills, references, contracts, frontend
readiness tool, and architecture report renderer must be self-contained.
Preserve exact check argv unless the approved spec or plan changes. Never
weaken validation, evidence, or freshness rules merely to pass a gate. A check
`reuse` declaration is a correctness contract: never add or narrow one merely
to shorten a run, and never treat a hand-picked subset of checks as completion
evidence.

Do not install plugins, change global configuration, commit, or push without
explicit user authorization.

## Repository Verification

While editing, run the tests that cover the change. Before completion, run all
of these once on the final tree:

```powershell
python -m unittest discover -s tests
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check-repo.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/harness-runtime-smoke.ps1
python scripts/verify-harness-kit.py
python scripts/plugin_smoke.py --host both
```

For a v5.16 kit or plugin release candidate, also run both three-run scheduler measurements,
the three-run content-bound reuse measurement, and the five-run interleaved software
compatibility measurement:

```powershell
python scripts/benchmark_parallel_verification.py --mode fixture --runs 3 --minimum-improvement 30
python scripts/benchmark_parallel_verification.py --mode project --runs 3 --minimum-improvement 30
python scripts/benchmark_check_reuse.py --runs 3 --minimum-improvement 50
python scripts/benchmark_software_profile.py --baseline-ref 08f9f84d24c59ec130dd6b3bf26555503910cbab --runs 5 --maximum-regression 5
```

Completion requires applicable command output and a clean final diff review,
not a prose claim or a test-name/string-presence check.
