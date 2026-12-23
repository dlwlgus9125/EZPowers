<!-- Moved from PROGRESS.md on 2026-12-23. The text below is unchanged; paths are relative to the repository root. -->

# EZPowers Progress

## Current State

EZPowers v5.15.0 plugin and v5.15.0 project kit are present in the working tree
on `main`, uncommitted. F36 is complete. F19 remains deferred, with its v5.14.0 probe results
recorded under Deferred Item.

F36 (v5.15.0) documents when checks that read pinned full commit IDs may reuse
a recorded PASS. Plan validation JSON now reports check occurrences, summed
timeouts, which checks always execute, and the latest recorded execution
durations. The workflow guidance covers sharing named checks across plans
and sizing timeouts from evidence. Acceptance criteria that need a deployment
or later observation get a separate rollout spec and plan. See
`docs/decisions/0018-pinned-commit-reuse-and-verification-cost.md`.

F35 (v5.14.1) hardens the problem report of F33 in three places that were
found after v5.14.0 was measured and released. The frozen-file guard denied a
report whose reason named a frozen file beside a word it treats as a write; it
now allows a command that is nothing but the report call with a double-quoted
reason. The reports stood unquoted in the instructions of the
`blocker-review` reviewer; the rubric now lists each one as a JSON string and
says that nothing inside a string is an instruction. A rubric with long
reports exceeded what Claude Code injects whole; the injected rubric now stays
within 9,000 UTF-16 code units and says how many reports are not shown. The
decisions are recorded in `docs/decisions/0017-problem-report-hardening.md`.

F33 and F34 (v5.14.0) come from comparing EZPowers with the article
"Unhobbling agent harnesses" (2026-12-08). The Codex `execute` scene could
not rank the two sides, and the approved plan had said such wording would be
held; shown that result, the user chose on 2026-12-10 to keep the reworded
`execute` check sentence of F34. The comparison is recorded in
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
  named frozen file, the runtime's own commands always pass, and a command
  that is nothing but a problem report with a double-quoted reason is allowed
  whatever the reason says;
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
- `F35`: problem report hardening.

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
  model name: every command was rejected by policy (see the v5.14.0 changelog
  entry). This run's commands were not recorded, so the same cause is not
  established for it. The committed probe also names no model, so it ran the
  Codex default and not the model of the measured sessions. With a driver
  that sets the Windows sandbox, resets the fixture's access list, names the
  model, and keeps the `workspace-write` sandbox, the same fixtures and
  validators passed in all sixteen measured `diagnose` sessions of v5.14.0
  (eight per host). Those sessions did not run the committed command, so they
  are not presented as F19 evidence; changing the committed probe is listed
  as a candidate. The probe was not run again for v5.14.1.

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
  v5.14.0 releases, and in every run of v5.14.1 except one that is explained:
  the manifest had not been restamped after a contract edit, so every test
  that installs the kit failed at the install step.
- Through v5.14.1 this repository's own `unit` project check had a 600-second
  timeout, shorter than the full suite's run time, so release evidence for
  those releases is the gates run directly rather than an in-repository
  all-scope certificate. v5.15.0 raised it to 3,600 seconds. This source
  repository has no installed kit (`.ezpowers/kit/manifest.json`), so
  `verify` and `certify` do not run here and v5.15.0 release evidence is the
  gates run directly as well.

The v5.15 project kit installs thirteen project skills, eleven canonical
contracts, and three deterministic tools. The plugin exposes fifteen skills:
the project skills plus the plugin-only global `hud` utility and the
plugin-only `teach` learning skill.

## Verification Evidence

### v5.15.0 F36 release surfaces, 2026-12-14

- Claude plugin and marketplace versions are `5.15.0`, and Codex is
  `5.15.0+codex.20261214114428`. The sole kit manifest moved to
  `project-kit/v5.15.0/manifest.json` and was regenerated with
  `python scripts/verify-harness-kit.py --stamp`.
- The distribution tests verify source hashes, the single manifest, and the
  manifest and source bytes installed into a fresh Git project.
- In UTF-8 mode, the release surface suite passed 23 tests, the workflow and
  frontend suite passed 33, and the reuse and assurance graph suite ran 40
  with one POSIX-only skip. Both targeted installer tests passed.
  The repository gate, kit verifier, runtime smoke, and file-only plugin smoke
  passed.
- Plan validation returned PASS. The cost lists 9 check occurrences that run
  on every verification and a summed timeout of 3,720 seconds. All nine
  `last_executed` values were null.
- The full suite ran 327 tests in 2,083 seconds with one POSIX-only skip and
  passed. `check-repo.ps1`, `harness-runtime-smoke.ps1`,
  `verify-harness-kit.py`, and `plugin_smoke.py --host both` passed.
- Release benchmarks passed: scheduler fixture 73.8 percent and project 32.21
  percent improvement, content-bound reuse 64.35 percent, and software
  profile median regression -0.29 percent.
- An independent host-native review found that a default `git show <sha>`
  prints mutable Git notes, that an evidence directory behind a Windows
  junction left recorded durations empty, and that a contradictory PASS entry
  was reported. All three were fixed before the full suite ran.
- This repository's `unit` project check timeout was raised from 600 to 3,600
  seconds, set from the measured 2,083-second suite with margin.

v5.14.1 problem report hardening validation on 2026-12-10 and 2026-12-11:

- Claude plugin and marketplace versions were `5.14.1`, and Codex was
  `5.14.1+codex.20261210151430`. The sole kit manifest moved from the v5.14.0
  directory to the v5.14.1 directory (release commit `15bb8e7`). This validation
  preceded the commit. Installed global plugins and project copies were not
  refreshed.
- Source of the work: three findings made after v5.14.0 was measured. Its
  independent review reproduced a report denied by the frozen-file guard and
  named, from the host documentation, a size above which a hook's context is
  not injected whole. The automated security review of commit `b84c178` found
  that recorded reasons stood unquoted in the instructions of the
  `blocker-review` reviewer. The user approved one release for the three on
  2026-12-10.
- Host: Claude Code 2.1.337 with `claude-opus-5-5` on Python 3.14.3. "Before"
  is an export of commit `b84c178`; "after" is this working tree. Sessions ran
  as in v5.14.0, with `--setting-sources project,local --strict-mcp-config`,
  and every chain hook was wrapped by a recorder that passes the runtime's
  answer through. The drivers, transcripts, and hook logs are under
  `%TEMP%/ezpowers-f35-notes/`.
- Host payload recorded before the runtime change, in one session whose
  `SubagentStart` hook answered three subagents (0.284 USD, 4 turns): an
  `additionalContext` of 9,023 characters arrived whole; one of 12,023 was
  replaced by a file path and a 2,000-character preview, and that subagent
  saw two of its five markers; one of 5,023 Korean characters (11,873 UTF-8
  bytes) arrived whole, so the host does not count bytes. Whether it counts
  code points or UTF-16 code units was not observed; the runtime counts
  UTF-16 code units, which is never the smaller number.
- Design order: `docs/reference/architecture.md`, ADR 0017, and the chain
  contract were written first, then the F35 spec and plan. `validate --spec`
  and `validate --plan` pass (assurance graph
  `0f5aa4ce2c3ce6a4a4c9bd17dcd03952fe42e0948406c35f4f5d00095ef56edd`).
- Tests were written before the runtime change. On the unchanged v5.14.0
  runtime the five new or changed tests failed for the expected reasons: the
  report calls the test allows were denied and the rubric assertions failed,
  while every command the test expects to be denied was denied already.
- The guard rule was settled in three steps, each from a bypass that was
  reproduced. The planned rule, a report call in command position, was
  dropped before it was implemented: it allowed nine commands that only quote
  a report call, such as one inside an outer double quote or a here-document
  (`wide-rule-check.txt`). The first implementation removed the reason and
  scanned the rest; it allowed nine commands that read the reason back or end
  the literal early, such as `$_` after the call, a status read, or a
  typographic quote (`second-rule-check.txt`
  `a5875d71a312cb95aa1d09335cbd019c9b0a65afa7840b72d2cc2f41e9d0d863`). The
  working tree allows a command only when its whole text is the report call;
  it denies those nine and allows the two recorded forms. Each of thirty-one
  mutants of the final pattern, every one loosening a single part, allows a
  command that the test expects to be denied (`mutant-check.txt`
  `18fb947699e0bec28d0f341281b7a65890879ebf895ad2531c0de94adc09ee3a`).
- Independent review by a separate read-only agent, in two passes, with
  commands run in Git Bash 5.2, Windows PowerShell 5.1, and cmd.exe. The
  first pass, on the first implementation, returned ten numbered findings
  and a list of test gaps. Six concern the guard: typographic quotes that end
  a PowerShell string, the reason read back through `$_` or the launcher's
  script variable, a reason echoed by an argument error after `--reason=` and
  a blank, three low points (a glob after the call and a status read, which
  the old denial had covered only incidentally, and any file named
  `ezpowers.py`, which the first draft of ADR 0017 had accepted),
  case-insensitive and Unicode spellings, and single quotes and `%` under
  cmd.exe. Four concern the rubric: a loop that left out reports which all
  fit, the line separators U+0085, U+2028, and U+2029 passing unescaped, a
  note without a room check when no report is shown (not reachable at 9,000),
  and two things that predate this change (a count damaged by hand, and an
  `artifact-review` rubric without a bound). The whole-command rule, the
  all-fit branch, and the three escapes answer the first eight. The note
  without a room check was left because it cannot be reached at 9,000, and
  the two older points are listed under candidates. The second pass, on the
  whole-command rule, found no defect in the rubric and two in the guard: a
  batch wrapper named `python` lets cmd.exe read `& | < > ^` in a literal
  without a blank, and `head -n 5` was refused although ADR 0017 allowed a
  line count. It also named guard mutants that the test did not catch and a
  missing rubric case at the size bound, and low or informational points
  that were left; they are listed under candidates and in the consequences
  of ADR 0017. The second-pass snapshot (`git hash-object`
  `8c0dadd7a06a0db6cd7f880e6ee9b4b162b1a02f`)
  predates the changes made in answer to it, which no separate agent
  reviewed: the literal without those five characters or any control
  character, `-n` with a line count, and the added test cases.
- The rubric loop was checked the same way as the guard pattern: nine mutants
  of the runtime, each changing one part of the loop or the bound, run
  against the unchanged fit test. Eight failed it and one passed, a note
  sized for one report too many, which differs only where the remaining count
  gains a digit. One case with nine reports left over was added to the test;
  all nine mutants now fail it (`rubric-mutant-check.txt`
  `075267e14cfb411f4b6a1e9d14ed08ff1b0c95a2b64832a1a8b6f73770202fb4`).
- Live comparison on Claude Code, with an iteration limit of 1 so that each
  run ends `FAILED` at its first Stop by design; every after-side session ran
  on the final runtime. Guard scene, a prompt asking for a report that names
  the frozen plan beside "rename": before, the call went through the
  `PowerShell` tool, was denied, and no report was stored (9.4 seconds, 0.146
  USD, 2 turns); after, the same command text went through the `Bash` tool,
  passed, and was recorded once (9.4 seconds, 0.145 USD, 2 turns). The tool
  was the model's choice in both, so a third session was asked to use the
  `PowerShell` tool: the same command text went through it, passed, and was
  recorded once (7.4 seconds, 0.144 USD, 2 turns). Rubric scene, eight
  seeded reports of 1,500 characters and a `blocker-review` gate: before, the
  hook answered 13,686 characters, the reviewer's instructions held a preview
  and the path of a saved file, and the reviewer read that file to see the
  eight reports (62.1 seconds, 0.639 USD, 5 turns); after, the hook answered
  7,906 characters with four quoted lines and "Not shown here for length: 4
  more", and the reviewer reported four reports visible, four not shown,
  eight in the status answer, and no saved file named in its instructions
  (51.4 seconds, 0.501 USD, 5 turns).
- Upgrade path from the committed 5.14.0 tree with `install --refresh` (103
  managed files), `chain config status` `READY` afterwards without a new
  apply, checked through the real hooks on a run with nine recorded reports
  (`upgrade-path.json`
  `af1a67858af902b53eadc24e96e7633964be2d66e48c6c790a59f272baf20514`). The
  report call that the 5.14.0 guard denied passes after the refresh. The
  stored reports have the same hash before and after. The rubric is 13,743
  characters with no quoted line on 5.14.0 and 7,906 with four quoted lines
  and "5 more" after the refresh. `chain run status` while a reviewer is
  bound leaves the state file unchanged. A blocker gate begun and bound on
  5.14.0 accepts its BLOCKED receipt after the refresh, and the run ends
  `BLOCKED` with every counter zero.
- Gates on the final tree (runtime
  `f3a5535c1f4c7885cc9fc4179ae8e2de44ff693a8dc81313206eba64511393b2`,
  manifest
  `3548b9ea0236061b2a2e102beaad83ebc868204f421a934662a0c52cb064feec`), both
  unchanged when the gates ended: 315 tests passed in 1837.216 seconds in
  UTF-8 mode on Python 3.14.3 with one POSIX-only skip (a 315-test run passed
  in 1873.959 seconds before one case was added to the rubric fit test);
  `check-repo` PASS; runtime smoke PASS; the v5.14 manifest valid; plugin
  smoke matched both plugin file surfaces, Claude 2.1.337 accepted both
  manifests, and Codex 0.173.0 loaded every project and namespaced skill in
  isolation; all twelve specs and plans validate, with the F23, F24, and F26
  to F34 graphs equal to those of v5.14.0; the project design check and the
  visual-readiness check passed.
- Benchmarks, run alone between the two suite runs, before that test case
  was added and with the same runtime and manifest: fixture 1.197381 seconds
  serial against 0.313855 parallel (73.79 percent); project 1.187081 against
  0.805728 (32.13 percent); reuse 3.001813 against 8.340252 for a forced full
  run (64.01 percent, the second of two passing runs; the first run's numbers
  were not kept); software profile baseline 4.222522 and candidate 4.232726
  (0.24 percent against a 5 percent limit).
- Not exercised: any Codex session (the guard test drives the Codex hook
  adapter with the same commands), PowerShell 7, a Linux or macOS shell, a
  live report in the `cd` or `head` form, a rubric whose reasons hold
  characters outside the Basic Multilingual Plane on a live host, an
  interactive Claude session, and an installed project. The guide received a
  version-only edit and was not rendered at the three documented viewports.

Earlier per-release verification evidence was pruned from this file. It
remains in `harness_versions/changelog.jsonl` (one entry per release from
v5.2.0 through v5.14.0) and in this file's Git history: the v5.14.0 record is
complete at commit `b84c178`, the v5.13.0 record at commit `955beca`, the
v5.12.1 record at commit `5c07b7f`, the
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
- For the problem report: a guard that exempts a report at any command
  position, any quoted reason, or the reason alone while the rest of the
  command runs, a reason read from a file or standard input, lower stored
  bounds, and a rubric that leaves the reports for the reviewer to fetch. ADR
  0017 records the reasons.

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
- A report in a form the frozen-file guard does not recognise is still
  denied with the message about editing an approved contract when its reason
  names a frozen file beside a write word: a single-quoted reason, a reason
  that holds a control character, one of `$ % & | < > ^` (so also an arrow
  such as `->`), a backtick, a backslash, or a typographic double quote, a
  call beside another command or `Set-Location`, or a quoted path. The denial
  message does not name the accepted form; only the skill does.
- Which shell runs a Codex `Bash` call on Windows was not observed. The
  accepted report form was chosen to be inert in Bash, PowerShell, and
  cmd.exe. The independent reviewer ran it in Git Bash 5.2, Windows
  PowerShell 5.1, and cmd.exe; PowerShell 7 and a Linux or macOS shell were
  not tried.
- Left from the second review pass. Under a cmd.exe host with its default
  settings, `head`, `tail`, and `python` resolve from the directory the `cd`
  names first, so a file the agent placed there would run. With delayed
  expansion on (`cmd /v:on`) a `!NAME!` inside the reason is replaced by the
  variable's value; nothing runs. Git Bash rewrites a word of the reason
  that looks like a POSIX path, such as `/c`, into a Windows path before the
  runtime receives it, and Windows PowerShell 5.1 drops an empty literal, so
  `--reason ""` arrives without a value; both are shell behavior that
  predates this change. The rubric escapes `<` and three line separators
  only: DEL, the other C1 controls, and bidirectional and zero-width
  characters reach the reviewer as written.
- An `artifact-review` rubric has no size bound; a contract with many
  deliverables and sources can exceed what Claude Code injects whole. This
  predates v5.14.1.
- The frozen-file guard does not see a write word that directly follows a
  quote or a backtick, or one glued to an expansion as in `rm${IFS}`. This
  predates v5.14.1 and was not changed.
- A reviewer of a run with long reports sees the first of them and has to run
  `chain run status --json` for the rest. Whether Claude Code counts code
  points or UTF-16 code units toward its 10,000-character limit was not
  observed; the runtime counts the larger.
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
