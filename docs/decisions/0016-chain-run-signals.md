# ADR 0016: Chain run signals for the working agent and the user

- Status: superseded by [ADR 0020](0020-retire-the-harness-chain.md), which
  retires the harness chain
- Date: 2026-12-10
- Decision owners: EZPowers maintainers
- Related: `docs/reference/architecture.md`,
  `docs/decisions/0003-explicit-asymmetric-harness-chain.md`,
  `docs/decisions/0011-current-host-chain-adapter.md`,
  `docs/decisions/0013-review-gate-lifecycle.md`

## Context

"Unhobbling agent harnesses" (Anthropic, 2026-12-08) and the audit rubric it
points to keep hard limits and checks on finished work, and ask three things
of a harness that runs unattended: show the agent its real limits and how much
of them is used, give it a way to report a problem with the task or its
environment that does not end the run, and make the reason a run ended
visible.

The v5.13.0 chain was compared with that on 2026-12-10:

- The Claude continuation reason carries only the next action. The counters
  are in `chain run status`, and the approved limits are in neither; an agent
  has to read the chain configuration or the approval file to know how close
  the run is to a limit.
- A run that reaches its iteration limit ends inside the Stop hook. Codex
  receives a stop reason. Claude receives an empty response, so the session
  ends with no visible reason, and the reason is only in `chain run status`.
- The only channel for a problem with the task or its environment is
  `blocker-review`, a reviewer gate for an external impasse.

Recorded on Claude Code 2.1.337 on 2026-12-10 with `claude -p` in `auto`,
`claude-opus-5-5`, user-level settings excluded, and the project's chain hooks
wrapped in a recorder that passed every event to the unchanged v5.13.0
runtime:

- A session driven only by the Stop hook was blocked twice, with "Implement
  the approved plan, then run verify --all." and "Begin a fresh independent
  code-review gate.", and certified at iteration 2. The Stop input carried
  `background_tasks`, `cwd`, `effort`, `hook_event_name`,
  `last_assistant_message`, `permission_mode`, `prompt_id`, `session_crons`,
  `session_id`, `stop_hook_active`, and `transcript_path`.
- With an iteration limit of 1, the first Stop ended the run `FAILED` and the
  runtime answered `{}`. The recorder returned
  `{"systemMessage": "EZPowers chain run ended FAILED: continuation reached
  the approved total iteration limit (1)"}` in its place. The host ended the
  turn after that one hook call and emitted a `system` event of subtype
  `informational`, level `notice`, with the content "Stop says: " followed by
  the message.
- A session that had loaded the project skill noticed an instruction in the
  product that named a tool the repository does not contain. It had nowhere to
  record that except its final message.

The ordinary completion adapter already answers a Stop with only a
`systemMessage` (ADR 0012, ADR 0015).

## Decision

A run reports its position and accepts notes. Neither decides anything.

1. **Usage in the continuation reason.** A Claude Stop that continues a
   `RUNNING` or `PENDING_LOOP` run ends its reason with one ASCII line:
   `Limits used: iterations I/N, validation failures I/N, review failures I/N,
   identical failures I/N, QA cycles I/N.` The numbers are the run's counters
   after that Stop and its approved limits. The response keeps `decision` and
   `reason`.
2. **Limits and reports in status.** `chain run status` returns `limits` next
   to `counters`, and `problem_reports`, on both hosts.
3. **A notice when a run ended FAILED.** The first Claude Stop after a run on
   that host ended `FAILED` answers `{"systemMessage": "EZPowers chain run
   <run id> ended FAILED: <terminal reason>"}`. It carries no decision, so the
   host stops. The run records that the notice was sent, and every later Stop
   answers `{}` as before.
4. **Problem reports.** `chain run report --reason <text>` appends a note to
   the run while its stored status is `RUNNING` or `PENDING_LOOP`. An
   identical reason raises its count. A run holds at most 20 distinct reasons
   of at most 2,000 characters. Every accepted report gets the same
   acknowledgment: it is recorded, nobody answers during the run, and an
   external blocker still needs a bound `blocker-review`.
5. **Reports reach the blocker reviewer.** The rubric injected for a
   `blocker-review` challenge lists the run's reports as the main agent's
   claims.

The limits, what each counter counts, the receipt schema and marker, the
gates, the verdict, the continuation authority of each host, and every Codex
hook response do not change.

## Considered options

- **Append the usage line to the next action in `chain run status` too.**
  Rejected. Status already returns the counters as data; it gains the limits
  as data.
- **Send the notice for every terminal state.** Declined for now. `CERTIFIED`
  and `BLOCKED` are the result of a command or a review the main agent just
  read. `FAILED` at the iteration limit is produced by the Stop itself, where
  no command result exists. A `NEEDS_REAPPROVAL` that a Stop discovers has the
  same shape and stays a candidate.
- **Repeat the notice at every Stop of a failed run.** Rejected. A finished
  run stays in state until the next feature is applied, so every later session
  in the project would be told again.
- **Let a report pause the run, end it, or count toward a limit.** Rejected. A
  report is the working agent's claim. Giving it authority would let the agent
  end or reshape its own run, and ADR 0003 gives that decision to an
  independent reviewer.
- **Store reports in a new file.** Rejected. The state file is already outside
  the workspace fingerprint, so a report cannot make evidence stale, and a new
  path under `.ezpowers/` would need its own exclusion.
- **Keep every report.** Rejected. An agent in a loop could grow the state
  file without bound.
- **Add a time or token signal.** Out of scope. The runtime measures neither.
- **Change the Codex Stop answer.** Not needed. Codex already receives the
  stop reason at every terminal Stop, and reads limits and reports from
  `chain run status`.

## Consequences

- Every Claude continuation reason grows by one line of about 110 characters.
- Tests that compared the Stop reason with the next action now compare its
  beginning.
- The notice goes to whichever Claude session stops first after the run
  failed. A run that an earlier kit left `FAILED` is announced once after a
  refresh.
- How an interactive session displays the notice was not observed; the
  recorded display is the `claude -p` event stream.
- A report is unauthenticated text from the working agent and can be wrong.
  The reviewer is told so. The runtime cannot detect a secret in a reason; the
  skill tells the agent not to put one there.
- A reason is free text, so a `--json` answer can hold a character the console
  encoding cannot represent. Such an answer is written with ASCII escapes; a
  first version of this change exited with an encoding error there, on a
  console that is not UTF-8.
- The frozen-file guard reads a shell command as one text. A report whose
  reason names a frozen file next to a word the guard treats as a write is
  denied before it runs, with the guard's message about editing an approved
  contract. Sent through the Claude hook on 2026-12-10, a reason that named
  the plan was passed, one that said "rename" was passed, and one that did
  both was denied. The guard was not changed: text inside a quoted reason can
  still execute, so skipping it is not a safe exemption, and no live session
  met the denial.
- The usage line formats the stored counters and limits without converting
  them. A first version converted them and so failed a Stop on a run whose
  counter had been damaged by hand, which the v5.13.0 Stop still answered.
- The Claude Code hook documentation caps a hook's `additionalContext` at
  10,000 characters and says a longer value is replaced by a file path and a
  preview of its first 2,000 characters. A blocker rubric is about 1,700
  characters before its reports, so reports of more than about 8,000
  characters in total would not reach the reviewer whole. This was not
  observed on a host, and the bounds were left as approved.
- `chain run report` takes the command lock like every other command, so it
  answers busy while a verification runs.
- A report made after the run ended is refused, so a problem found at the very
  end can only go in the final message.
- Nothing here was run on a live Codex host.
