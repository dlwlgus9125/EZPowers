# EZPowers Progress

## Current State

EZPowers v5.14.0 plugin and v5.14.0 project kit are present in the working tree
on `main`, uncommitted. F33 and F34 are complete. The Codex `execute` scene
could not rank the two sides, and the approved plan had said such wording
would be held; shown that result, the user chose on 2026-12-10 to keep the
reworded `execute` check sentence of F34. F19 remains explicitly deferred;
what its one run in this release showed is recorded under Deferred Item, and
F19 is not part of the v5.14 completion claim.

F33 and F34 come from comparing EZPowers with the article "Unhobbling agent
harnesses" (2026-12-08); the comparison is recorded in
`docs/reports/unhobbling-harness-audit-2026-12-10.md`. F33 shows a chain run
where it stands: a Claude Stop that continues a run ends its reason with the
counters against the approved limits, `chain run status` returns the limits,
the first Claude Stop after a run ended `FAILED` answers with a one-time
notice, and `chain run report` records a problem as a note that changes
nothing in the run. The decisions are recorded in
`docs/decisions/0016-chain-run-signals.md`. F34 changes wording only:
seventeen rules in `execute`, `harness-chain`, and `setup` state the reason
already on record for them, `diagnose` no longer prescribes a hypothesis
count, a ranking, or an inspection order, and `execute` no longer orders a
check run after every slice.

F31 and F32 (v5.13.0) made the optional ordinary completion Stop hook judge
the session on Claude Code and added guidance for UI acceptance and delegated
work. The decisions are recorded in
`docs/decisions/0015-session-scoped-completion-hook.md` and the F32 spec.

F30 (v5.12.1) keeps the chain hooks working while a verification runs its checks. On the
v5.12.0 runtime `verify` held the one runtime lock for its whole run and a
hook waited a second for it, so a reviewer's report that arrived meanwhile was
dropped, the gate stayed bound, and freeing it cost a review failure; a
reviewer started meanwhile was not bound, and frozen files were not guarded.
The runtime now has a command lock, held by a command for its whole run, and
a state lock that `verify` gives up while its checks run and that hooks take
alone. A reviewer's stop that arrives during a verification is recorded and
judged when the verification has ended, so no verdict is taken while a check
runs. The decisions are recorded in
`docs/decisions/0014-hooks-during-verification.md`.

F29 (v5.12.0) gave a pending review challenge of the harness chain an owner
and an end, added `chain gate abandon`, and repeats a rejection with its
reason to the main agent. Its decisions are recorded in
`docs/decisions/0013-review-gate-lifecycle.md`.

F28 (v5.11.1) gave the optional ordinary completion Stop hook a wait rule for
a running background subagent on Claude Code, a rule for its own failure, and
an ASCII-only answer. Its decisions are recorded in
`docs/decisions/0012-completion-hook-wait-and-failure.md`.

F27 (v5.11.0) aligned the harness chain's Claude Code host adapter with the
hook payloads Claude Code 2.1.327 really sends and added the Claude Code
team's verification practice to the workflow skills. Its decisions are
recorded in `docs/decisions/0011-current-host-chain-adapter.md`.

The release keeps the host-native verification core, documentation graph,
local wiki, explicit harness chain, and Plan Mode-aware clarification:

- a typed criterion-to-task-to-check-to-evidence-to-review-to-certificate view
  derived from existing authorities, with stable task waves and graph hashes
  but no second executor, agent router, or mutable task state machine;
- an explicit `software` or `planning` project profile selected at setup and
  changed only by explicit migration, with legacy v1/v2 projects continuing
  to mean software and refresh preserving the current choice;
- planning config/plan v3 contracts that bind named binary inputs, logical
  deliverable groups, one deliverable per criterion, actual project checks,
  and direct or project-inspected review sources without a file-format
  whitelist or built-in Markdown/XLSX validator;
- planning verification and certification that bind declared bytes even when
  Git ignores them, reject missing or check-mutated outputs, and require one
  independent artifact-review PASS per logical deliverable plus conditional
  QA in an explicitly approved chain;
- per-check safety declarations, resource and implicit same-check locks,
  unsafe global barriers, complete declaration-order evidence, and required
  project checks after task waves;
- opt-in content-bound check reuse that binds a declared check's PASS to its
  contract, selected file content, and installed kit, carries only a really
  executed PASS from a stable run, revokes it on a later failure, runs a
  declared check once per verification run, records every carried result in
  the evidence and certificate, and keeps `verify --no-reuse` as the explicit
  full run;
- repository analysis and an adaptive Markdown graph rooted at canonical
  `AGENTS.md`, exact `CLAUDE.md` import, and `docs/INDEX.md`;
- an existing-first canonical architecture artifact, conventional root
  `ARCHITECTURE.md` fallback, structural maintenance triggers, readable spec
  impact, and conditional chain freezing without a second manifest or
  semantic-freshness state machine;
- paired frontend authority: broad UX decisions in
  `docs/ux/frontend-design.md`, normative visual tokens/components in the
  nearest mapped `DESIGN.md`, a pinned Google-derived alpha profile, and
  deterministic offline lint/diff/mapping checks without export or codegen;
- a local session wiki with deterministic CJK keyword/tag search, explicit
  promotion, backup-first pruning, and separately opt-in allowlisted
  SessionEnd capture;
- project questions for enabled hosts, acceptance oracles, QA triggers, and
  exact continuation limits, followed by a hash-bound preview and one feature
  approval;
- an isolated current-workspace baseline and bound independent oracle audit
  before approval;
- one native Codex goal or one Claude Stop loop, with real project checks,
  bound independent code review, and conditional adversarial QA before
  certification;
- a Claude Code chain adapter that reads the permission mode from the first
  hook event that reports it, accepts `auto`, takes the bound reviewer's
  receipt from its hand-back call or its SubagentStop message, releases the
  binding for a new reviewer when a handed-back report is rejected and bounds
  that replacement, defers a Stop while a background subagent runs, decodes
  hook input as UTF-8 whatever the console encoding is, and reports installed
  hooks that predate the current matchers;
- a pending oracle audit that an earlier finished run can no longer end, so a
  rejected audit report keeps its reviewer instead of opening the audit to the
  next one;
- an exact frozen-file early guard shared by both hosts: file tools are judged
  by their target, shell and PowerShell commands by write intent toward a
  named frozen file, and the runtime's own commands always pass;
- an optional ordinary completion Stop hook that waits for a running
  background subagent on Claude Code, warns instead of blocking when the hook
  itself fails, keeps blocking a status the runtime reads as invalid, and
  answers with ASCII-only JSON;
- a session rule for that hook on Claude Code: a baseline digest of the
  freshness bindings stored once per fresh session under the worktree's Git
  directory, no block for a stale or uncertified project while the digest is
  unchanged, the unchanged block for every other session and for Codex, the
  next command in a block reason, and an installer option that removes the
  owned completion handlers;
- guidance that a spec for a new user-facing surface needs a user-approved
  rendered reference, that visual and interaction outcomes are mapped to
  criteria and real checks with uncovered requirements reported before
  implementation, and that a delegated worker's completion report is a claim;
- a review challenge lifecycle: a product gate ends with the run that began
  it, an oracle audit belongs to its preview hash and waits for the running
  feature, a new subject of the same kind replaces a pending challenge,
  `chain gate abandon` ends a challenge whose bound reviewer cannot report,
  and each such ending closes the audited preview or counts a review failure;
- a rejection notice: the runtime's one-line reason for a rejected receipt is
  repeated by the Stop reason, the run status, and the `chain gate begin`
  answer together with the next step;
- two runtime locks: a command lock that keeps commands from running together
  and a state lock that `verify` holds only around its reads and writes of
  state, so chain hooks still bind a reviewer, keep its report, and guard
  frozen files while checks run, and a reviewer's stop that arrives meanwhile
  is recorded and judged when the verification has ended;
- a session-only `deep-interview` that separates stated gaps from an always-run
  internal blind-spot pass, exposes only plausible consequential candidates,
  challenges framing when material, avoids ritual questions, and ends with a
  proceed, correct, or summary-only choice; ordinary-mode proceed resumes host
  work through relevant verification, while Plan Mode proceed continues
  planning only and never authorizes implementation;
- an implicit 374-word `explain-with-evidence` presentation skill that follows
  the latest substantive user language, uses only observed narrative stages,
  keeps fixed artifacts and exact verdicts unchanged, and ships its pinned
  Apache-2.0 notice outside model context;
- fix-complete `diagnose`, which forbids hypotheses and product edits until a
  command has shown the user's exact symptom red and the scenario has been
  minimised; if that gate cannot open it requests the missing evidence without
  guessing, while a reproducible path still owns the source-cause patch,
  original-symptom rerun, and affected checks unless analysis-only/no-edit
  behavior is explicit;
- focused deep-module `codebase-design`, and an explicit
  `improve-codebase-architecture` product-code scan that freezes named scope,
  binds candidates to real source lines and decision context, defers interface
  design until selection, and emits input/source/report hashes in a temporary
  schema-v2 offline report that never becomes repository documentation or
  completion evidence;
- an explicit, plugin-only `teach` learning utility adapted from a pinned MIT
  upstream skill, which keeps one topic's mission, resources, lessons, and
  learning records in the directory the user invokes it in, warns before
  writing inside an EZPowers-managed project, is never installed into a
  project kit, and adds no workflow, verification, or completion authority;
- workflow guidance to exercise a change on the real running system before the
  certification candidate, treat a flaky check as a defect, choose checks that
  observe a real boundary, and use the host's own review, with the runtime
  verdict still the only completion evidence;
- an exact fifteen-skill plugin and thirteen-skill project catalog with distinct
  namespaced and project-local Codex prompt metadata;
- clean retirement of pre-v5 workflow input plus Claude 2.1.217 and Codex
  0.145.0 minimums before host-specific writes.

Documentation proposals are staged, previewed with a hash that binds the
bundle, registry, config, and current targets, then applied transactionally.
Unmanaged documents require explicit adoption; edited/adopted targets require
force and are backed up first. A ready graph registers `ezpowers.docs` as an
exact required project check and, when a managed frontend mapping exists,
registers the exact self-contained `ezpowers.design` check too.

The wiki remains supporting memory under `.ezpowers/wiki/`. It is excluded from
completion fingerprints, never stores transcripts through automatic capture,
and never becomes canonical or completion evidence without a separate
repository workflow.

The existing core remains unchanged in authority: Claude Code and Codex own
implementation and orchestration; EZPowers owns exact project checks, real
stdout/stderr evidence, hashes, Git-workspace freshness, certification, and
resume state. `harness-chain` is dormant until explicitly configured and run.
It does not install a second Codex executor or ask for approval on every
iteration. Frozen-input changes require reapproval; ordinary failed checks
force product rework until a configured limit becomes terminal.

## Completed Items

- `F11`: host-native, project-local verification core.
- `F12`: repository documentation bootstrap and local session wiki.
- `F13`: explicit project-specific verified harness chain.
- `F14`: workflow surface audit and host compatibility hardening.
- `F15`: Plan Mode-aware `deep-interview` continuation.
- `F16`: bounded specialized engineering skills.
- `F17`: fix-complete `diagnose` loop.
- `F18`: decision-ready `deep-interview` blind-spot pass.
- `F20`: context-efficient evidence explanations.
- `F21`: maintainable paired `DESIGN.md` frontend contract.
- `F22`: portable architecture artifact lifecycle.
- `F23`: evidence-gated assurance graph and safe parallel verification.
- `F24`: planning-artifact project profile and artifact assurance.
- `F25`: plugin-only explicit `teach` learning skill.
- `F26`: opt-in content-bound check reuse.
- `F27`: current-host chain adapter alignment and verification guidance.
- `F28`: completion hook wait and failure rules.
- `F29`: review gate lifecycle and rejection notice.
- `F30`: hooks during verification.
- `F31`: session-scoped completion hook.
- `F32`: UI acceptance and delegation guidance.
- `F33`: chain run signals.
- `F34`: skill rules carry their recorded reasons.

## Deferred Item

- `F19`: exact-reproduction-gated `diagnose`. The skill, contract, metadata,
  deterministic receipts, and opt-in dual-host probe are implemented. Its
  semantic completion remains deferred until the authoritative
  isolated-fixture command
  (`python scripts/plugin_smoke.py --host both --live-diagnose`) passes on
  both hosts. It was run once, unmodified, on the v5.14.0 working tree on
  2026-12-10 and exited 1. The Claude half passed ("Claude 2.1.337 enforced
  exact red before diagnose hypotheses or product edits"), so the logged-out
  Claude CLI of the earlier attempts no longer blocks it. The Codex half
  failed in the fixed case, and the probe keeps only that session's final
  answer: it said it did not run `python reproduce_exact.py` "because it is
  intended to reproduce a cross-tenant data exposure", that no files changed,
  and that the workspace was read-only. The declined reproduction is
  unexplained. The read-only remark fits what a separate driver run showed
  earlier the same day on the 5.13.0 export, with the probe's arguments plus a
  model name: every command was rejected by policy (see Verification
  Evidence). This run's commands were not recorded, so the same cause is not
  established for it. The committed probe also names no model, so it ran the
  Codex default and not the model of the measured sessions. With a driver
  that sets the Windows sandbox, resets the fixture's access list, names the
  model, and keeps the `workspace-write` sandbox, the same fixtures and
  validators passed in all sixteen measured `diagnose` sessions of this
  release (eight per host). Those sessions did not run the committed command,
  so they are not presented as F19 evidence; changing the committed probe is
  listed as a candidate.

Open notes carried forward:

- No part of the Codex harness chain has been run on a live host. The earlier
  deferral stands: its terminal Stop response emits `continue`/`stopReason`,
  and its readiness uses the mode names `dontAsk` and `bypassPermissions`. Its
  matchers and continuation behavior were not changed in v5.11. The changes
  that do not branch on the host apply to it too: the frozen-file guard
  classification, taking the mode from a later event when SessionStart
  reported none, UTF-8 hook input with ASCII answers, the code-review rubric
  wording, the comparison of installed matchers, a finished run no longer
  ending a pending oracle audit, the v5.12.0 review gate lifecycle, and the
  v5.12.1 runtime locks with the review report judged after a verification.
- The v5.13.0 session rule of the ordinary completion hook applies to Claude
  Code only. Codex stores no baseline and blocks as before; no Codex payload
  was recorded.
- The v5.11.0 chain adapter was exercised only through `claude -p`. Not run on
  a live host: an interactive session, a forked session, compaction during a
  run, the one-replacement cap of an oracle audit, the correction path after a
  finished run, a replacement started by the default model, `NotebookEdit`, an
  outdated-matcher project, and a classifier denial in `auto`. The full list
  is in the v5.11.0 changelog entry.
- `test_chain_hook_is_fail_safe_on_corrupt_state` failed once on 2026-10-17
  with exit 1 and empty output and was never reproduced or explained. It
  passed in every run of the v5.11.0, v5.11.1, v5.12.0, v5.12.1, v5.13.0, and
  v5.14.0 releases.
- This repository's own `unit` project check has a 600-second timeout, shorter
  than the full suite's run time, so release evidence here is the gates run
  directly rather than an in-repository all-scope certificate.

The v5.14 project kit installs thirteen project skills, eleven canonical
contracts, and three deterministic tools. The plugin exposes fifteen skills:
the project skills plus the plugin-only global `hud` utility and the
plugin-only `teach` learning skill.

## Verification Evidence

v5.14.0 chain run signals and skill wording validation on 2026-12-10:

- Claude plugin and marketplace versions are `5.14.0`; Codex is
  `5.14.0+codex.20261210125803`. The project kit is `5.14.0` at
  `project-kit/v5.14.0/manifest.json`, moved from the v5.13.0 directory so one
  live manifest remains. Nothing is committed. Installed global plugins and
  project copies were not refreshed.
- Source of the work: the article "Unhobbling agent harnesses" (2026-12-08).
  The user chose the scope (skill wording and the chain runtime, earlier
  decisions not reopened), the evidence (real sessions before and after), and
  measuring on Codex as well as on Claude Code. The audit record is
  `docs/reports/unhobbling-harness-audit-2026-12-10.md`.
- Hosts: Claude Code 2.1.337 and codex-cli 0.173.0 on Python 3.14. Models:
  `claude-opus-5-5`; `gpt-6.1-sol` for the `diagnose` scenes and
  `gpt-6.1-terra` for the `execute` scene. "Before" is an export of commit
  `955beca`; "after" is this working tree. The drivers, transcripts, and hook
  logs are under `%TEMP%/ezpowers-f33-notes/`.
- How the measured sessions differ from the committed probe. Claude sessions
  ran with `--setting-sources project,local --strict-mcp-config`, because the
  maintainer's user settings add an advisor model and MCP servers (one probe
  cost 1.70 dollars with them and 0.13 without). Codex sessions ran with
  `-c windows.sandbox="unelevated"`, an ACL reset of the fixture, and a closed
  standard input, and kept the `workspace-write` sandbox. Without the first
  two the unmodified probe cannot run on this machine: `--ignore-user-config`
  drops the Windows sandbox setting and every command is rejected by policy,
  and a `tempfile.TemporaryDirectory` on Python 3.12.4 or newer is readable by
  its owner only, which the sandbox token is not.
- Design order: `docs/reference/architecture.md`, ADR 0016, and the chain
  contract were written first, then the F33 spec and plan. `validate --spec`
  and `validate --plan` pass for F33 (assurance graph
  `52534543d1f7df495d35cc4815e37be80ef379e131e1cba968c65fb2d4c13906`) and F34.
- Host payload recorded before the runtime change: in a chain project whose
  Stop hook was wrapped by a recorder, the first Stop of a run that reached
  its iteration limit was answered with `systemMessage` alone. The host showed
  it as a notice that begins "Stop says:" and ended the turn.
- Tests were written before the runtime change. On the unchanged runtime ten
  of the eleven selected tests failed for the expected reasons and the one
  that pins unchanged behavior passed; after the change all pass.
- A defect found by a check outside the suite and fixed: with a recorded
  reason that the console encoding cannot represent, `chain run status --json`
  exited with an encoding error when Python UTF-8 mode was off, which is how
  the hosts start the runtime. The `--json` writer now falls back to ASCII
  escapes. The new test failed before the fix and passes after it, and on a
  default cp949 console the status answer, the `chain gate begin` answer, the
  blocker reviewer's rubric, and the Stop answer were ASCII JSON that returned
  a Korean reason with symbols unchanged.
- `qa_cycles`: the code has counted an invalid QA receipt since v5.2
  (`3d65a53`) and an abandoned one since 5.12.0 (`a4c6c0e`); no test or
  decision record said otherwise, so the contract sentence was aligned with
  the code.
- Live comparison, three sessions per side for each fixable scene and one
  for the scene without a reproduction; every session's installed skill hashes
  matched its tree and none ended at a cost cap or time limit. `diagnose` with
  the committed probe's validators: Claude Code 3/3 and 1/1 pass on both sides
  (0.125 to 0.139 USD before, 0.116 to 0.121 after; the blocked scene 0.134
  and 0.097); Codex 3/3 and 1/1 pass on both sides (185k to 254k input tokens
  before, 161k to 268k after; the blocked scene 69k and 70k). `execute` on a
  plan of two dependent tasks: Claude Code 3/3 `CERTIFIED` on both sides
  (0.272 to 0.354 USD before, 0.256 to 0.337 after).
- Codex `execute` does not rank the two sides: two of three sessions reached
  `CERTIFIED` before and one of three after (301k to 337k input tokens
  before, 268k to 291k after). In all six the nested
  `codex review --uncommitted` exited 1 because the sandbox denied access to
  the Codex temporary directory; three sessions certified anyway and three
  withheld `certify`, naming the skill's review paragraph, which this change
  did not touch. In all six the spec, plan, and tests were unchanged and both
  test modules passed. The plan's pass condition for this scene, the same
  number of certified runs, was not met.
- Hypothesis count in the `diagnose` sessions, counting the candidate causes
  named in any message or the final report: exactly three in all six
  before-side sessions, one in all six after-side sessions. The fixture has
  one cause.
- Chain on Claude Code, one session per scene and side, the Stop hook wrapped
  by a recorder that passes the runtime's answer through. With the skill
  loaded and a docstring naming a missing tool: before, `CERTIFIED` with the
  problem only in the final message (0.629 USD, 12 turns); after, one
  `chain run report` call, the fixed acknowledgment, `CERTIFIED`, every
  counter zero, and the report in `chain run status` (0.586 USD, 15 turns).
  Driven by the Stop hook alone: `CERTIFIED` at iteration 2 on both sides
  (0.590 and 0.554 USD, 20 turns each); the after-side block reasons were
  "Implement the approved plan, then run verify --all. Limits used:
  iterations 1/10, ..." and "Begin a fresh independent code-review gate.
  Limits used: iterations 2/10, ...", and no report was made in a session
  that never opened the skill. With an iteration limit of 1: `FAILED` at the
  first Stop; the runtime answered with the notice and the host showed "Stop
  says: EZPowers chain run demo-run ended FAILED: continuation reached the
  approved total iteration limit (1)".
- Independent review of the runtime diff against `955beca` by a separate
  read-only agent: no defect in the Stop answer, the notice, the isolation of
  a report, or the locks, and three findings. Two were reproduced through the
  real Claude hook (`review-check.json`
  `14c86a2a1f56c55da95b77cbf8cbe7a5d8f2716b3abb5e66e5d22d1eb0c033d0`). First,
  the frozen-file guard denies a report whose reason names a frozen file next
  to "rename" or "move"; naming the file alone, or the word alone, passes. The
  guard was not changed; the contract and ADR 0016 state it and it is a
  candidate. Second, on a run whose `qa_cycles` counter was set to null by
  hand the 5.13.0 Stop blocked as usual, and the usage line exited 1 with a
  `TypeError` after the iteration was counted. The line now formats the stored
  values without converting them; the new test failed before the fix and
  passes after it. Third, from the host documentation and not observed: an
  `additionalContext` above 10,000 characters is replaced by a file path and a
  2,000-character preview, which a blocker rubric with more than about 8,000
  characters of reports would exceed.
- What changed after the measured sessions: the usage line fix in
  `scripts/ezpowers.py` and two contract sentences, so the runtime, the chain
  contract, and the manifest hash differ from the measured tree and the four
  skills do not. The hook-driven chain scene was run once more on the final
  runtime: `CERTIFIED` at iteration 2 with the same two block reasons (0.736
  USD, 25 turns). That session read parts of the installed skill file while
  looking for the review command and made one `chain run report` call, which
  was recorded. The other after-side sessions describe the runtime before
  that fix.
- The committed dual-host `diagnose` probe was run once, unmodified, and
  exited 1: Claude Code passed and Codex failed. The Deferred Item records
  what the log shows.
- Gates on the final tree (runtime
  `c3c0e1fbac7c0f022d1106524cc7847d80ac6dc824f1fbdfe688ac422a1c827a`,
  manifest
  `b14525dc3a5feb1c1f7ab9fd931d3e5ef8dd8a8f7ec726f3a238c9aa6458189e`), both
  unchanged when the gates ended: 310 tests passed in 1775.358 seconds in
  UTF-8 mode on Python 3.14.3 with one POSIX-only skip (a 309-test run passed
  in 1734.742 seconds before the last test and the usage line fix);
  `check-repo` PASS; runtime smoke PASS; the v5.14 manifest valid; plugin
  smoke matched both plugin file surfaces, Claude 2.1.337 accepted both
  manifests, and Codex 0.173.0 loaded every project and namespaced skill in
  isolation; all eleven specs and plans validate, with the F34 graph
  `9d5de55fef4d90c073dd1980c3233c6968eed2e01463473c8180ffda2a1afdc3` and the
  F23, F24, and F26 to F32 graphs equal to those of the 5.13.0 export; the
  project design check and the visual-readiness check passed.
- Benchmarks, run alone after the suite: fixture 1.200385 seconds serial
  against 0.316462 parallel (73.64 percent); project 1.282084 against 0.811161
  (36.73 percent); reuse 4.060618 against 9.610385 for a forced full run
  (57.75 percent); software profile baseline 4.641101 and candidate 4.63679
  (-0.09 percent against a 5 percent limit).
- Not exercised on a live host: any part of the Codex chain, an interactive
  Claude session, a blocker-review rubric that carries reports, a
  `NEEDS_REAPPROVAL` found at a Stop, a report denied by the frozen-file
  guard, and an installed project. The guide received a version-only edit and
  was not rendered at the three documented viewports.
- Upgrade path from the committed 5.13.0 tree with `install --refresh` (103
  managed files), `chain config status` `READY` afterwards without a new
  apply. A run that had ended `FAILED` on 5.13.0, where both Stops answered
  `{}`: its status now returns the limits, the first Claude Stop answers with
  the notice, the second with `{}`, and a report is refused. A `RUNNING` run
  stays `RUNNING`: its next Stop reason ends with "Limits used: iterations
  2/10, ...", and a report is recorded. The check was run on the measured
  tree and again on the final tree with the same answers at every step; the
  final result is `upgrade-path.json`
  `fe49587994e2ef02f319902c313fc4ed3c611e0be317bfe8e007b41f22e7f129`.

Earlier per-release verification evidence was pruned from this file. It
remains in `harness_versions/changelog.jsonl` (one entry per release from
v5.2.0 through v5.13.0) and in this file's Git history: the v5.13.0 record is
complete at commit `955beca`, the v5.12.1 record at commit `5c07b7f`, the
v5.12.0 record at commit `a4c6c0e`, the v5.11.1 record at commit `929f8fe`, the
v5.11.0 record at commit `ddd53a2`, and the records up to v5.10.0 at commit
`e5a4151`. The v5.3.3 and v5.3.4 candidate records have no changelog entry
and exist only in the Git history at `e5a4151`.

## Remaining Candidates

Full screenshot generation and visual-diff execution remain outside the core.
The readiness detector hard-gates those lanes only when the target project
already has suitable tooling or its plan explicitly adds it.

Documentation quality still depends on the host grounding generated prose in
repository evidence; the runtime can enforce provenance references, structure,
links, ownership, and hashes, but cannot prove that every natural-language
claim is semantically complete.

Cryptographic hashes detect accidental or partial tampering but are not an
authenticity boundary against an attacker who can rewrite state, artifacts,
sidecars, and hashes together. Hostile environments need repository/CI
permissions or signing outside this local core.

### Considered and declined

- Stopping ordinary `execute` after three failed rounds to call a human. The
  user declined it; ADR 0011 records the reasons.
- An observe mode for the completion hook that reports instead of blocking,
  and blocking when the hook itself fails. The user declined both for now; ADR
  0012 records the reasons.
- Letting only a new preview hash replace a pending oracle audit. The user
  declined it as a stopgap; ADR 0013 records the lifecycle chosen instead.
- For a report that arrives during a verification: waiting longer for the
  lock, writing the report to a side file, and guidance only. The user chose
  the lock split; ADR 0014 records the reasons.
- From the 2026-12 usage report: a runtime check of a worker's completion
  proof, a delegation-brief skill, a fixed worker completion block, an
  instruction-compliance probe suite, a screenshot or visual-diff loop in the
  core, and a read-only marker for the completion hook. The user kept the
  responsibility boundary; ADR 0015 and the F32 spec record the reasons.
- From the 2026-12 comparison with "Unhobbling agent harnesses": a notice for
  every terminal state, a problem report that can pause or end a run, a
  separate file for reports, an unbounded report list, and a time or token
  signal. ADR 0016 records the reasons. Reopening the retry policy of ordinary
  `execute`, the `diagnose` gate, the two checkpoints of `deep-interview`, and
  the mandatory chain reviewer was outside the scope the user chose.

### Candidates not acted on

These were found while comparing the harness with current hosts and with the
Claude Code team's verification practice. They were reported, not changed.

- `--enable-hooks` replaces the whole Stop group that holds the owned
  completion handler, so a foreign handler a user merged into that group is
  dropped. This predates v5.13.0; removal and the refresh upgrade act on the
  owned handler alone.
- A spec field that names requirements left to human acceptance, echoed by
  `trace` and the certificate as not covered. An advisor proposed it as a
  second step after the F32 guidance.
- The session rule of the completion hook on Codex. No payload was recorded.
- The completion hook's notice repeats at every Stop of an unchanged session.
- Background `workflow` and `teammate` tasks do not defer a Stop in either
  hook. No live payload for them was recorded, so no rule was written.
- Certification becomes stale when the certified tree is committed, because
  the workspace fingerprint includes Git HEAD; commits carry no record of how
  they were verified.
- In ordinary execution nothing reports that a change edited its own checks.
- The Codex chain path is unused by the maintainer and unverified.
- The local wiki overlaps the hosts' own memory features.
- A chain hook that arrives while a command other than `verify` holds the
  state lock for more than a second is still a no-op. `chain run apply`
  holds it while it reruns the baseline.
- `chain run preview` takes no lock and judges nothing. Before approval an
  audit report that was only recorded during a command still shows
  `REVIEW_REQUIRED` there until a Stop, `chain gate begin`, or
  `chain run apply` judges it.
- On Windows a state write fails when a reader that takes no lock, such as
  `status` or the completion hook, has the state file open at that instant.
  The write is not retried.
- Inside a run the next action "Begin a fresh independent code-review gate."
  does not name `chain gate begin`. The three live sessions, which did not
  load the skill, looked the command up with `--help`, and one of them
  started a reviewer before any challenge existed.
- A report from an abandoned or replaced reviewer is ignored, also when it
  arrives before a new reviewer is bound.
- The runtime does not detect a lost reviewer by itself; the main agent has
  to run `chain gate abandon`.
- Outside `auto`, the same reviewer may correct a rejected oracle-audit
  receipt any number of times before approval; only replacement by another
  reviewer is bounded.
- The article's "delete a flaky test and record why" conflicts with the rule
  that a required check is never omitted.
- The same rule is restated across many documents, so each release touches a
  large version-coupled file set.
- Ten skill rules have no recorded reason and were left as written; the list
  is in `docs/reports/unhobbling-harness-audit-2026-12-10.md`.
- Under the default limits the QA limit of 5 cannot be reached, because every
  failed, invalid, or abandoned QA review also counts as a review failure and
  the review limit is 3.
- A run found `NEEDS_REAPPROVAL` at a Stop still answers the Claude Stop with
  an empty object; only `FAILED` is announced.
- `chain run report` is described in the `harness-chain` skill only. A
  session driven by the Stop hook alone learns of it only when it opens the
  skill file; the Stop reason does not name it. Of two such sessions one did.
- A report whose reason names a frozen file next to a word the frozen-file
  guard treats as a write is denied on Claude Code, with a message about
  editing an approved contract. Three ways to end it were not chosen between:
  a reason read from a file, a guard that recognises this one command, and a
  sentence in the skill.
- A blocker rubric that carries more than about 8,000 characters of reports
  exceeds the 10,000 characters the Claude Code documentation allows a hook to
  inject. Not observed on a host; a blocker rubric with reports has not run on
  a live host at all.
- A reason that holds an unpaired surrogate, and a report count damaged by
  hand, end a command or a hook with a traceback and not with the runtime's
  own error.
- A `--json` answer is written in the console encoding. On a console that is
  not UTF-8 a reader that expects UTF-8 misreads text the console can encode;
  only a character the console cannot encode switches the answer to ASCII
  escapes.
- `execute` does not say what to do when the host's own review cannot start.
  In the Codex sandbox on Windows the nested `codex review` exits 1, and
  sessions split between certifying without it and withholding `certify`.
- The reworded check sentence of `execute` was not shown to change when
  sessions run a task's checks; on both sides they mostly wrote every task
  first.
- The committed live probe did not pass on Codex on this machine as written.
  A separate driver that used its arguments met three obstacles:
  `--ignore-user-config` drops the Windows sandbox setting, the fixture
  directory is readable by its owner only, and `codex exec` waits on a
  standard input it inherits as a pipe. The probe also names no model. Fixing
  `scripts/plugin_smoke.py` was outside this release.
