---
doc_type: product
authority: canonical
status: active
---

# EZPowers PRD

EZPowers leads a request to the result the user meant with one stop for the
user, and gives each target project a small, local workflow layer for facts
that vary by repository: canonical agent guidance, structured documentation, local
supporting knowledge, settled requirements, architecture and plan artifacts,
exact completion commands, durable evidence, and resume state. It supports
both Claude Code and Codex while leaving implementation mechanics to the host.
New plans can also expose a deterministic assurance graph and safely overlap a
measured subset of independent check processes without scheduling host
implementation work.

Each project selects one product profile. The legacy `software` profile keeps
the existing source/check/review path. The `planning` profile treats explicit
Markdown, spreadsheet, and other binary/text files as the product, while
project-owned scripts remain exact-command validators rather than making the
repository a software-profile project.

## User Outcome

A user states a request in their own words, sees in one message what was
understood and what finished looks like, decides at most four things, and gets
the work started by that answer. A new or changed screen is shown as a picture
first, with whatever differs from what the user said named at the top, and is
built after the user's yes. At the end the user learns what was opened,
what was done to it, what was seen, and what nobody checked. A correction the
user gives once is remembered, and at most once a week one measured
improvement is offered and applied only after a yes.

A feature that must be certified takes the strict path on request: a small set
of observable criteria, exact project checks mapped to them, implementation
with either supported host, and the same pass/fail completion verdict from
repository evidence. A user can also bootstrap a repository-evidenced Markdown
graph and optionally retain allowlisted local session knowledge. A new session
can navigate project authority and determine what is fresh without trusting
conversation memory. Explanations and result reports follow the user's active
conversational language and are grounded in evidence actually inspected
without changing fixed artifacts or machine verdicts.

For plan-v2 work, the user can inspect criterion-to-task-to-check-to-evidence-
review-to-certificate relationships, a stable graph hash, topological waves,
and candidate blocking paths. Legacy plans remain serial. Only checks with an
explicit, evidence-backed safety contract may overlap, and exact results retain
declaration order and the existing freshness rules.

A check may also declare the paths its outcome depends on. While that content,
the check contract, and the installed kit are unchanged, later verification
carries the recorded PASS instead of running the command again, runs the
declared check once however many occurrences reference it, and names every
carried result in the evidence and certificate. Undeclared checks and existing
projects keep executing exactly as before, and `verify --no-reuse` forces a
full run.

For planning plan-v3 work, the user can name existing byte inputs, group one
or more output files into logical deliverables, choose direct or inspected
review sources, and receive evidence that binds every declared byte even when
Git ignores the file.

For product-code work, the user can also request evidence-first diagnosis and
fix completion, focused module/interface design, or an explicit broad
architecture scan. An explicit `diagnose` invocation or fix/debug request owns
the path from an observed exact-red reproduction through the source-cause
patch and original symptom verification. It does not hypothesise or edit
product behavior before that gate and requests missing evidence when the gate
cannot open; only a stated analysis-only/no-edit request stops a reproducible
path at root cause. The broad scan produces an escaped, dependency-free report
outside the repository and returns to one user-selected candidate. None of
these disciplines silently expands documentation, retry, or certification
authority.

When the user is leaving and wants the result later, the work does not wait for
an answer. The one message states the choices taken for the user, a stopping
point, and what stays undone because it needs permission; decisions the user
made before are kept. The host's own goal or loop feature keeps the work
going, a plan that must be certified still ends with `verify --all` and
`certify`, and the user comes back to one page.

## Product Boundary

EZPowers owns:

- documentation staging, whole-file ownership, graph lint, and conflict-safe
  apply/backup;
- local wiki structure, deterministic CJK keyword/tag search, promotion
  bindings, and opt-in allowlisted capture;
- project-local spec and plan schemas;
- project-profile policy, planning input/deliverable contracts, and exact
  artifact byte inventories without format-specific validators;
- the deterministic assurance graph derived from current authoritative
  artifacts, without a second editable graph source;
- check argv, working directories, kinds, and timeouts;
- bounded per-check concurrency safety, resource locks, task waves, and the
  separate required-check phase;
- opt-in content-bound reuse of a declared check's recorded PASS, its reuse
  key, candidate revalidation, and the carried-result record;
- fail-closed execution, stdout/stderr logs and hashes;
- binding evidence to spec/plan/config, the installed-kit identity, and the
  Git workspace;
- certification, staleness, tamper detection, and resume status;
- a pinned, installed engineering-practices contract and deterministic,
  standard-library architecture-report renderer;
- thin host adapters and optional frontend readiness detection;
- paired broad frontend and nearest DESIGN.md contracts with pinned offline
  validation, change review, and managed maintenance gates;
- compact cross-host presentation guidance for evidence-grounded explanations
  and for a report that says what was seen;
- the session close: corrections handed to the host's own memory, and one
  measured offer a week from the local session logs.

Claude Code and Codex own code changes, shell UX, model choice, spawning
subagents, worktrees, sandboxing, retries, review, keeping a session at work,
and implementation decisions. EZPowers does not require an external shared
repository or executor. Task dependencies never assign implementation work or
select an agent.

## Success Conditions

- Installation is hash-verified, conflict-safe, and self-contained.
- Host-specific hooks are configured only with Claude Code 2.1.217 or newer
  and Codex CLI 0.145.0 or newer.
- Both hosts receive byte-identical local workflow instructions.
- Both hosts apply the same compact explanation contract: infer language from
  the latest substantive user message, omit unsupported narrative stages, and
  preserve fixed schemas and exact completion states.
- `deep-interview` sends one message with at most four decisions, each with a
  marked recommendation. The questions go first to what only the user can say:
  what a phrase or a model means, which troubles to solve, how far the change
  may reach (earlier decisions included), where a side effect should end up,
  and where the result goes. What does not fit is shown with its other choice.
  The answer starts the work in ordinary mode and continues planning only in
  Plan Mode, without a second command or approval. Planning confirmation,
  silence, and preselection do not authorize implementation, and an action
  that is hard to undo, leaves the machine, costs money, or touches real data
  is asked immediately before it happens.
- Work that adds, moves, or removes something on a screen is shown as a
  picture before it is built. A new sub-agent compares the picture with the
  user's own words, pictures, answers, and earlier decisions. What still differs
  opens the message, and nothing beyond the approved picture is built. Putting
  back what broke and a word or colour the user named need no picture.
- Work the user will open is used before it goes live or is called finished,
  as the user will use it: on each device they use, with real content, in every
  place the change reaches, and back out. Asking for speed does not remove this
  use. The report names what was checked, done, seen, and not checked.
- A spec, a plan, and a certificate exist only when the user or the project
  asks for them.
- `wrap-up` saves at most three corrections per session, makes at most one
  offer per week, changes nothing before a yes, and its state file never holds
  conversation text or command lines.
- Every diagnosis observes the user's exact symptom red and minimises it
  before hypotheses, root-cause claims, or product-behavior edits. If exact
  red is unavailable, the host requests the specific missing access, capture,
  or instrumentation and does not guess. Analysis-only then stops at a
  first-divergence explanation; explicit diagnose and fix/debug requests
  continue through a red regression signal, the source-cause patch, the
  original unminimised reproduction, affected checks, and cleanup.
- Focused codebase design compares materially different interfaces and treats
  one adapter as a hypothetical seam rather than proof of abstraction.
- Broad architecture improvement is explicit-only, scans product code, writes
  no repository files, and emits a validated offline report with at most eight
  evidence-backed candidates.
- `AGENTS.md` is canonical, `CLAUDE.md` imports it, and ready documentation
  graphs pass a required deterministic lint.
- Documentation replacement is preview-bound, preserves unmanaged edits, and
  backs up explicitly forced targets.
- UI maintenance resolves the nearest mapped DESIGN.md as the normative token
  and reusable-component source while the broad artifact retains UX, state,
  responsive, accessibility, and visual-QA ownership.
- New specs declare design applicability, and UI plans and required checks
  carry both artifact types.
- Local wiki capture never stores transcripts or affects completion freshness.
- Every acceptance criterion is mapped exactly once to executable checks.
- New plan-v2 tasks declare an acyclic dependency graph, and `trace` exposes a
  stable hash and non-causal blocking paths without logs or prompts.
- Config/plan v1 remains readable, unmodified, and serial; config/plan v2 may
  overlap only explicitly safe, lock-compatible checks within its worker cap.
- Planning config/plan v3 fails closed, maps every criterion to exactly one
  logical deliverable and a real check, and binds before/after input/output
  bytes in graph-v2 evidence and schema-v3 certificates.
- Plan-v2 evidence and certificates bind the assurance graph.
- A check that declares reuse paths is carried only from a really executed PASS
  of the same contract, selected content, and installed kit in a stable run; a
  later executed failure revokes it, and a selection that cannot be represented
  executes instead of carrying.
- Projects that declare no reuse keep their exact validation, trace, evidence,
  certificate, and state shapes and their execution counts.
- Re-verification after a change that affects only some checks is at least 50%
  faster by three-run median than a forced full run, with equal outcomes,
  through the installed CLI.
- Integration criteria require a real integration, end-to-end, or smoke check.
- Merely validating a candidate plan cannot alter the active resume target.
- Task evidence is revalidated for resume guidance without becoming completion.
- Only fresh, complete, untampered all-scope evidence certifies completion.
- Work without the user there needs no hook, approval file, or state of
  EZPowers: the agreement is in the conversation, and the host keeps going.
- Refreshing a project that used the retired harness chain removes its hooks
  and keeps foreign ones, closes an unfinished run with a notice, and never
  accepts evidence bound to a chain as completion.
- The optional completion Stop hook does not spend turns while a background
  subagent is running on Claude Code, cannot wedge a session when the hook
  itself fails, and still blocks an uncertified stop otherwise.
- Removed orchestration concepts have no live reference or advertised flow.
