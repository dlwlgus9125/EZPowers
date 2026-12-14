# EZPowers Roadmap

## Current: v5.15.0 core / v5.15.0 plugin

- Document when a check that reads Git history through pinned full commit IDs
  can reuse a recorded PASS, with the pins bound by argv or selected tracked files.
- Show an informational cost summary in `validate --plan ... --json` with check
  occurrences, summed timeouts, checks that always execute, and recent durations.
- Put criteria that require deployment or later observation into a separate
  rollout spec and plan. See [ADR 0018](../decisions/0018-pinned-commit-reuse-and-verification-cost.md).

- Show a chain run where it stands: end every Claude continuation reason with
  the counters against the approved limits, return the limits in
  `chain run status`, and tell a Claude session once when its run ended
  `FAILED`.
- Let the working agent record a problem with the task or its environment
  through `chain run report`; a report is a note that never changes the run
  and reaches a later blocker reviewer as a claim.
- Harden that report: the frozen-file guard allows a command that is nothing
  but the call with a double-quoted reason, the blocker reviewer receives each
  report as a quoted JSON string that is no instruction, and the injected
  rubric stays within the size Claude Code delivers whole.
- State beside a skill rule the reason already on record for it, and stop
  prescribing a hypothesis count, a ranking, and an inspection order in
  `diagnose` and a check run after every slice in `execute`.

- Keep the chain hooks working while a verification runs its checks: split
  the runtime lock into a command lock and a state lock, record a reviewer's
  stop that arrives meanwhile, and judge it when the verification has ended,
  so a review is no longer lost to a running `verify`.

- Give a pending review challenge an owner and an end: drop the gate of a run
  that has ended, let a new subject of the same kind replace a pending
  challenge, add `chain gate abandon` for a bound reviewer that cannot report,
  and keep every such ending fail-closed so that replacing a reviewer never is
  cheaper than a review.
- Tell the main agent that a review receipt was rejected and why, through the
  Stop reason, the run status, and the `chain gate begin` answer.
- Audit, approve, and run one feature at a time: no oracle audit begins while
  a run is nonterminal, and an audit rejection never counts against a run.

- Let the optional ordinary completion Stop hook wait for a running background
  subagent on Claude Code, warn instead of blocking when the hook itself
  fails, and answer with ASCII-only JSON on any console encoding.

- Align the harness chain's Claude adapter with the hook payloads Claude Code
  really sends: read the permission mode from the first event that reports it,
  accept `auto`, take the bound reviewer's receipt from its hand-back call, and
  stop spending continuation budget while a background subagent runs.
- Bound reviewer replacement after a rejected report, and stop a finished run
  from reopening an oracle audit for another reviewer.
- Make the frozen-file guard exact: allow the runtime's own commands and
  script or test runs, deny direct writes through file tools, shells, and
  PowerShell, and report installed hooks that predate the current matchers.
- State the verification practice in the workflow skills: exercise the change
  on the running system, treat a flaky check as a defect, prefer checks that
  observe a real boundary, and use the host's own review.

- Let a check declare the path patterns its outcome depends on and carry its
  recorded PASS while that content, its contract, and the installed kit are
  unchanged; keep undeclared checks, plan-v1 flows, and the chain baseline
  executing as before.
- Accept a carry only from a really executed PASS in a stable run, revoke it on
  a later executed failure, execute any occurrence whose selection cannot be
  represented, and record every carried result in the evidence and certificate.
- Run a declared check once per verification run, bind chain carries to the
  approved run, and add `verify --no-reuse` for an explicit full run.
- Gate the optimisation on equal outcomes and at least 50% median improvement
  across three matched runs through the installed CLI, and keep the software
  compatibility gate unchanged.

- Select one project-level `software` or `planning` profile at setup and allow
  only explicit later migration without coupling profile changes to refresh.
- Preserve config/plan v1/v2 software behavior while making planning config/
  plan v3 fail closed on older or mismatched runtimes.
- Bind arbitrary binary/text inputs, multi-file logical deliverables, exact
  criterion/check coverage, and direct or project-inspected review sources.
- Hash declared inputs and outputs independently of Git ignore state and reject
  missing, symlinked, or verification-mutated artifacts.
- Require per-deliverable `artifact-review` for planning chains while retaining
  `code-review` for software and conditional adversarial QA for both.
- Preserve software validation/trace outputs and hold median regression to at
  most 5% across five interleaved baseline/candidate runs.

- Derive one typed criterion-to-task-to-check-to-evidence-to-review-to-
  certificate assurance graph from existing authorities; do not create a
  second editable graph or implementation state machine.
- Add compatible plan/config v2 with required acyclic task dependencies,
  stable topological waves, a bounded worker cap, and per-check safety/resource
  locks. Preserve all v1 plans/configs as serial without automatic rewriting.
- Add `trace --plan ... --json`, graph-bound v2 evidence/certificates, and
  graph-bound chain approvals with explicit legacy reapproval.
- Allow only the measured `repo-check`, `kit-manifest`, and file-only plugin
  smoke checks to opt into concurrency in this repository; keep unit and
  runtime smoke serial barriers.
- Gate the optimisation on serial/parallel equivalence and at least 30%
  median improvement across three matched controlled runs, then repeat the
  measurement on the allowlisted repository checks.

- Preserve the v5.1 documentation graph and local wiki.
- Add an explicit project-question workflow for chain stages, QA triggers,
  enabled hosts, and hard retry/continuation limits.
- Require a real isolated baseline and a host-native independent oracle audit
  before one feature approval.
- Freeze spec, plan, oracle, config, checks, and approval by hash; require a
  new approval after any change.
- Use one native Codex goal or one Claude Stop loop, never a duplicated
  cross-host executor.
- Bind independent code-review and conditional adversarial-QA receipts to the
  exact fresh evidence before certification.
- Make limit exhaustion terminal on the attempt that reaches the limit.
- Add pinned, adapted `diagnose`, `codebase-design`, and
  `improve-codebase-architecture` disciplines with diagnosis/write,
  architecture-document, and completion-authority boundaries.
- Make explicit `diagnose` and fix/debug requests fix-complete by default:
  reproduction and root cause are progress, while the source-cause patch,
  original-symptom rerun, affected checks, and cleanup are completion gates.
- Make exact-red reproduction and minimisation a hard gate before diagnose can
  state hypotheses or edit product behavior; when the gate cannot be opened,
  require the specific missing access, capture, or instrumentation instead of
  a speculative patch.
- Render broad architecture reviews through a deterministic standard-library
  tool into a unique temporary offline HTML report.
- Enforce Claude Code 2.1.217 and Codex CLI 0.145.0 before host-specific
  project hook writes, and treat all pre-v5 workflow input as retired.
- End `deep-interview` with a single choice to confirm and proceed, correct,
  or confirm and finish with the summary. Ordinary-mode proceed resumes host
  work through relevant verification; Plan Mode proceed continues planning
  only. Clarification remains in the conversation without artifact creation.
- Make `deep-interview` distinguish stated ambiguity from plausible
  consequential blind spots, challenge framing only when material, and avoid
  ritual questions for requests that are already settled.
- Add a compact implicit `explain-with-evidence` presentation skill that
  follows the user's active conversational language, uses only observed
  alternatives and measurements, and leaves fixed artifacts and exact verdicts
  unchanged.
- Add an explicit-only, plugin-only `teach` skill adapted from a pinned MIT
  upstream source: one topic's mission, resources, lessons, and learning
  records in the directory the user invokes it in, with a warning before
  writing inside an EZPowers-managed project, no project-kit copy, and no
  documentation, verification, or completion authority.
- Keep the broad frontend readiness document while adding root/app-local
  `DESIGN.md` as the authoritative token and reusable-component contract.
- Pin a selectively adapted Google design.md alpha profile and ship offline
  standard-library lint, diff, mapping, and explicit upstream-review tools;
  do not add token export or code generation.
- Carry design context through new specs, plans, execute, managed documentation
  checks, and explicit harness-chain frozen inputs while leaving legacy specs
  and old profiles readable until explicit migration.
- Keep canonical architecture in standard Markdown, create it only for real
  structural boundaries, record feature impact before implementation, and
  freeze affected artifacts in explicit harness-chain approvals without a
  second architecture state machine.
- Keep one exact catalog: fifteen plugin skills, thirteen project skills, and
  separate namespaced versus project-local Codex prompt metadata.
- Upgrade existing pre-v5.15 installations only through explicit
  `setup --refresh`;
  preserve customized managed files and fail atomically on conflicts.

## Later, only with demonstrated demand

- Complete F19's authenticated live Claude and sandbox-capable Codex diagnose
  probes when both external host environments are available; v5.15 does not
  claim those deferred probes.

- Real visual-baseline generation and visual-diff execution behind the current
  frontend readiness detector.
- Optional richer documentation templates only where repository evidence shows
  that the adaptive graph is insufficient.
- Additional host adapters when their official APIs provide a measurable user
  benefit that the shared verdict alone cannot deliver.
- Additional third-party engineering skills only when a bounded role,
  maintenance owner, and deterministic validation justify expanding the core
  catalog.

Model routing, bundled reviewer fleets, generic host-independent retries,
host-independent implementation task graphs, phase conversion, and an
external executor are not roadmap items; supported hosts already own those
execution concerns. The profile-aware assurance graph is a derived
verification view, not an exception to that boundary. A rule that stops
ordinary execution after three failed rounds was considered and declined; ADR
0011 records why.
