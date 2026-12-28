# EZPowers Roadmap

## Current: v5.16.4

- Leave no document that nobody asked for: `frontend-design` opens only when the
  user names it, on both hosts, and the screen practice names documents that a
  session leaves behind and counts the sub-agents of Codex. See
  [ADR 0022](../decisions/0022-a-screen-is-shown-before-it-is-built.md).
- Show a screen before it is built: a picture over today's screen, places drawn
  two or three ways, compared by a new sub-agent with what the user said,
  differences first, and built only after the user's yes. See
  [ADR 0022](../decisions/0022-a-screen-is-shown-before-it-is-built.md).
- Use the result before the user does: on their kind of device, in every place
  the change reaches, and back out, even when speed was asked for. Plan that
  use in the strict path, and look for or set up the device's tool instead of
  leaving it to the user. Show the rule to every session, on Codex through a
  second plugin. See
  [ADR 0021](../decisions/0021-the-user-is-never-the-first-to-use-it.md).
- Start a request with one message instead of an interview of several stops,
  let the answer start the work, and finish by opening the real result and
  reporting what was checked, done, seen, and not checked.
- Run covering tests while editing and the full suite once at the end, drop
  checks whose result is already known, and keep a spec to about twelve
  observable criteria.
- Use the strict spec, plan, and certification path only when the user or the
  project asks for a certified feature.
- Add the plugin-only `wrap-up` skill and `scripts/session-review.py`: close
  the session, keep the user's corrections in the host's memory, and offer at
  most one measured change a week. See
  [ADR 0019](../decisions/0019-one-message-start-and-seen-finish.md).
- Retire the harness chain: agree on unattended work in the same one message,
  let the host's goal or loop feature keep it going, and clean up on refresh
  what an older kit left in a project. See
  [ADR 0020](../decisions/0020-retire-the-harness-chain.md).

- Document when a check that reads Git history through pinned full commit IDs
  can reuse a recorded PASS, with the pins bound by argv or selected tracked files.
- Show an informational cost summary in `validate --plan ... --json` with check
  occurrences, summed timeouts, checks that always execute, and recent durations.
- Put criteria that require deployment or later observation into a separate
  rollout spec and plan. See [ADR 0018](../decisions/0018-pinned-commit-reuse-and-verification-cost.md).

- State beside a skill rule the reason already on record for it, and stop
  prescribing a hypothesis count, a ranking, and an inspection order in
  `diagnose` and a check run after every slice in `execute`.

- Let the optional ordinary completion Stop hook wait for a running background
  subagent on Claude Code, warn instead of blocking when the hook itself
  fails, and answer with ASCII-only JSON on any console encoding.

- State the verification practice in the workflow skills: exercise the change
  on the running system, treat a flaky check as a defect, prefer checks that
  observe a real boundary, and use the host's own review.

- Let a check declare the path patterns its outcome depends on and carry its
  recorded PASS while that content, its contract, and the installed kit are
  unchanged; keep undeclared checks and plan-v1 flows executing as before.
- Accept a carry only from a really executed PASS in a stable run, revoke it on
  a later executed failure, execute any occurrence whose selection cannot be
  represented, and record every carried result in the evidence and certificate.
- Run a declared check once per verification run, and add `verify --no-reuse`
  for an explicit full run.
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
- Preserve software validation/trace outputs and hold median regression to at
  most 5% across five interleaved baseline/candidate runs.

- Derive one typed criterion-to-task-to-check-to-evidence-to-review-to-
  certificate assurance graph from existing authorities; do not create a
  second editable graph or implementation state machine.
- Add compatible plan/config v2 with required acyclic task dependencies,
  stable topological waves, a bounded worker cap, and per-check safety/resource
  locks. Preserve all v1 plans/configs as serial without automatic rewriting.
- Add `trace --plan ... --json` and graph-bound v2 evidence/certificates.
- Allow only the measured `repo-check`, `kit-manifest`, and file-only plugin
  smoke checks to opt into concurrency in this repository; keep unit and
  runtime smoke serial barriers.
- Gate the optimisation on serial/parallel equivalence and at least 30%
  median improvement across three matched controlled runs, then repeat the
  measurement on the allowlisted repository checks.

- Preserve the v5.1 documentation graph and local wiki.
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
- Carry design context through new specs, plans, execute, and managed
  documentation checks while leaving legacy specs and old profiles readable
  until explicit migration.
- Keep canonical architecture in standard Markdown, create it only for real
  structural boundaries, and record feature impact before implementation
  without a second architecture state machine.
- Keep one exact catalog: fifteen plugin skills, twelve project skills, and
  separate namespaced versus project-local Codex prompt metadata.
- Upgrade existing pre-v5.16 installations only through explicit
  `setup --refresh`;
  preserve customized managed files and fail atomically on conflicts.

## Later, only with demonstrated demand

- Complete F19's authenticated live Claude and sandbox-capable Codex diagnose
  probes when both external host environments are available; v5.16 does not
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
