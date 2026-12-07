# EZPowers Progress

## Current State

EZPowers v5.13.0 plugin and v5.13.0 project kit are present in the working tree
on `main`, uncommitted. F31 and F32 are complete. F19 remains explicitly
deferred because its semantic dual-host diagnosis probe still needs external
access; it is not part of the v5.13 completion claim.

F31 and F32 come from a usage report for 2026-11-14 to 2026-12-06 and two
advisor reviews of it. F31 makes the optional ordinary completion Stop hook
judge the session on Claude Code: it stores a digest of what completion
freshness binds when a session starts fresh, and a Stop for a stale or
uncertified project is blocked only when that digest has changed. A block
reason names the next command, and the installer can remove the hook again.
The decisions are recorded in
`docs/decisions/0015-session-scoped-completion-hook.md`. F32 adds guidance
only: `spec` stops a new user-facing surface that has no user-approved
rendered reference, `spec` and `prepare-execute` connect visual and
interaction outcomes to criteria and real checks and surface what stays
uncovered, and `execute` confirms delegated work on the integrated tree.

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

## Deferred Item

- `F19`: exact-reproduction-gated `diagnose`. The skill, contract, metadata,
  deterministic receipts, and opt-in dual-host probe are implemented. Its
  semantic completion remains deferred until an authenticated Claude call and
  a Codex host can execute the authoritative isolated-fixture command
  (`python scripts/plugin_smoke.py --host both --live-diagnose`). Earlier
  attempts were blocked by a logged-out Claude CLI and by the Codex CLI
  rejecting file reads and execution under its policy. Claude model calls work
  on this machine now and were used for the F27 probes, but the F19 probe
  itself was not rerun. No later release result is presented as evidence for
  it.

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
  passed in every run of the v5.11.0, v5.11.1, v5.12.0, v5.12.1, and v5.13.0
  releases.
- This repository's own `unit` project check has a 600-second timeout, shorter
  than the full suite's run time, so release evidence here is the gates run
  directly rather than an in-repository all-scope certificate.

The v5.13 project kit installs thirteen project skills, eleven canonical
contracts, and three deterministic tools. The plugin exposes fifteen skills:
the project skills plus the plugin-only global `hud` utility and the
plugin-only `teach` learning skill.

## Verification Evidence

v5.13.0 session-scoped completion hook and guidance validation on 2026-12-07:

- Claude plugin and marketplace versions are `5.13.0`; Codex is
  `5.13.0+codex.20261207054050`. The project kit is `5.13.0` at
  `project-kit/v5.13.0/manifest.json`, moved from the v5.12.1 directory so one
  live manifest remains. Nothing is committed. Installed global plugins and
  project copies were not refreshed.
- Source of the work: a usage report for 2026-11-14 to 2026-12-06. Two
  advisors (one Codex model, one Claude model, started through Paseo profiles)
  read it against this repository. Both called the completion hook and UI
  acceptance real gaps and placed stalled workers and instruction-compliance
  probes outside this plugin. They differed on the hook: removal option only,
  or a session baseline. The user chose the session baseline, kept the
  responsibility boundary, and chose both UI guidance rules.
- Checked by the maintainer session: the reported project's
  `.claude/settings.json` carries the completion hook, and the reported
  milestone spec has `design_context.required: true` with 37 criteria that
  are all `lib`, `pure`, or `static`. Not checked: the advisor's count of 36
  blocks and no changed file in the reported session, and its statement that
  the worker incidents ran in repositories without EZPowers.
- Host payloads recorded before design on Claude Code 2.1.337 with a hook
  that stored every SessionStart and Stop input: a `claude -p` session, three
  resumes, one compaction, and one fork, and an agent started by Paseo that
  took further prompts. SessionStart and Stop share `session_id`; resume and
  compaction keep it with `source` `resume` and `compact`; a fork gets a new
  id with `source` `fork`; the Paseo agent sent one `startup` SessionStart and
  only Stops afterwards. SHA-256 under `%TEMP%/ezpowers-f31-notes/`:
  `trace-a.jsonl`
  `239c41d3c65f5d5c6eee668bee9365938ec979b0748ba988ba96e30f3ed0bb0f`,
  `trace-b.jsonl`
  `78b64b4cc8acf9fe6fe0f1cd7b99c2e39e1ac805e078b118df1f487766f57663`.
- Design order: `docs/reference/architecture.md`, the verification and setup
  contracts, and ADR 0015 were written first, then the F31 and F32 specs and
  plans. An advisor review of that design before implementation found four
  blocking points, all taken: the baseline has to cover everything freshness
  binds and not only the workspace fingerprint, the baselines must not live in
  the tracked state file, completion ownership matched chain hook entries, and
  the chain change had no criterion. `validate --spec` and `validate --plan`
  pass; F31 has assurance graph
  `f1c8580fd0d6c353bfb0ba7e4716f831cc735bca2f3622819203e0f36f8db6e0` and F32
  `5c8861f55895d09ee308981a2ce2150fbacaac52b8313ced5d0ce9a6f8e8903f`. The F30,
  F29, F28, F27, F26, F24, and F23 plans still validate with the graphs they
  have at commit `5c07b7f`.
- Tests were written before the runtime change by the implementing worker,
  which reported thirteen of them red on the unchanged runtime: SessionStart
  was judged as a Stop and blocked, the block reasons named no command,
  enabling the hook wrote no SessionStart entry, and the installer did not
  know `--disable-hooks`. Several of those stopped at their first SessionStart
  assertion, so their later change-detection assertions were first exercised
  on the changed runtime. The maintainer session did not rerun the red step.
- An independent review of the finished change answered DO NOT PROCEED with
  two reproduced installer defects: removal dropped a foreign handler that
  shared a group with the owned one, and the refresh upgrade copied such a
  handler into SessionStart. Both were fixed by acting on the owned handler
  alone, with two new tests, and the architecture artifact and its phrase
  test were completed. The re-review answered PROCEED.
- Real host, Claude Code 2.1.337, `claude -p` with the `sonnet` alias, two
  throwaway projects with a certified plan made stale by a later commit and
  the hook entries routed through a logger. A session told to read one file
  and change nothing: on the committed 5.12.1 tree ten Stops were blocked in
  a row with "workspace changed after verification" and the session's final
  answer was empty; on this tree SessionStart stored the baseline, the one
  Stop answered with the notice, and the session answered. A session told to
  append a line on this tree was blocked once with the reason ending in the
  verify and certify commands, ran them, reached `CERTIFIED`, and its next
  Stop passed; its baseline was the tree before the edit. Traces
  `live-before.jsonl`
  `7122d778535dec4ba3bb3f821c6cd53898dcf4a02c85e78255dd02afdd09e872`,
  `live-after-ro.jsonl`
  `5cb073be1b28d3960e3ea8ee899355aba5aae6ae1801de384ef98f568845197e`,
  `live-after-edit.jsonl`
  `0d890d3862c86c6be6b230590d6702b315add49548d6ad4c7e98169b21c5b045`.
- F32 observation, one run: in a throwaway project with this kit installed,
  the project-local `spec` skill was invoked through `claude -p` (`sonnet`
  alias) for a new settings screen, with the request itself saying that nobody
  had drawn or approved a mockup. The session wrote no spec, changed no file,
  named the missing approved rendered reference, and sent the request to
  `frontend-design`. Record `spec-probe.json`
  `f6bb94bd2c41a7906b94e08880facbf310bbe0b4647b2409155433f2365e026d`. The
  request stated the condition the rule tests, so this shows the rule is read
  and followed, not that it is found unprompted.
- Upgrade path: a project installed with `--enable-hooks claude` from the
  committed 5.12.1 tree held one Stop entry. After `install --refresh` with
  this tree (103 managed files) it held the unchanged Stop entry and a
  SessionStart entry with the matcher `startup`, a second refresh left
  `.claude/settings.json` byte-identical, and `--disable-hooks claude` left
  `{}`. That project had no commit, so no baseline could be stored there.
  Result `upgrade-path.json`
  `153086c9228f2819a550c5e29ee77a8aff4726c0d23c8ae257d46e455a53e72c`.
- `python -m unittest discover -s tests` in UTF-8 mode on Python 3.14.3 passed
  299 tests in 1529.110 seconds with one POSIX-only skip, on the final
  runtime, contracts, skills, and stamped manifest; an earlier run before the
  last documentation corrections passed the same 299. Only this file and the
  changelog changed afterwards.
- `scripts/check-repo.ps1`: PASS. `scripts/harness-runtime-smoke.ps1`: PASS
  for a real v5.13 install, trace, verify, certify, stale, and reuse flow.
  `scripts/verify-harness-kit.py`: v5.13 manifest valid.
  `scripts/plugin_smoke.py --host both`: file surfaces matched, Claude 2.1.337
  accepted both manifests, and Codex 0.173.0 loaded every project and
  namespaced skill in isolation.
- Scheduler measurements passed: fixture median 1.23476 seconds serial versus
  0.327833 parallel (73.45 percent improvement); project median 1.29891
  versus 0.851321 (34.46 percent improvement); equivalent outcomes in both.
  A first project run failed because `PROGRESS.md` still named the moved
  manifest path and the repository check is one of its checks.
- `python scripts/benchmark_check_reuse.py --runs 3 --minimum-improvement 50`:
  PASS with a median of 3.061598 seconds against 8.33026 for a forced full
  run, a 63.25 percent improvement, with equal outcomes.
- Five interleaved software compatibility runs against
  `08f9f84d24c59ec130dd6b3bf26555503910cbab` produced equivalent output.
  Baseline median was 4.353771 seconds and candidate median 4.399956 seconds,
  a 1.06 percent regression against the 5 percent limit.
- The project design check and the visual-readiness check passed for the
  version-only guide edit. The guide was not rendered or inspected at the
  three documented viewports.
- Not exercised: anything on a live Codex host; an interactive Claude Code
  session, `/clear`, and `--continue`; the default model (the live runs used
  the `sonnet` alias); a live session on a forked or resumed session, in a
  planning project, or beside a second session editing the same worktree,
  which are covered only by tests; the F32 guidance beyond the one `spec`
  invocation above, so `prepare-execute` and `execute` were not observed and
  no request that leaves the missing reference unstated was tried; Python
  3.10 itself;
  the POSIX paths; any installed project (none was refreshed, including the
  project of the reported incident); in-repository `verify --all`; F19
  remains deferred.

Earlier per-release verification evidence was pruned from this file. It
remains in `harness_versions/changelog.jsonl` (one entry per release from
v5.2.0 through v5.12.1) and in this file's Git history: the v5.12.1 record is
complete at commit `5c07b7f`, the v5.12.0 record at commit `a4c6c0e`, the v5.11.1 record at commit `929f8fe`, the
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
