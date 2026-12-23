# F33: Chain run signals

> Retired on 2026-12-23 with the harness chain by
> [ADR 0020](../decisions/0020-retire-the-harness-chain.md). Kept as the record of
> its release.

## Outcome

An agent working inside a harness-chain run can see how much of each approved
limit is used, the user sees why a run on Claude Code ended `FAILED`, and the
agent can record a problem with the task or its environment without ending the
run or gaining any authority over it.

## Scope

Included:

- the Claude continuation reason of the chain Stop hook: one usage line;
- `chain run status`: the `limits` and `problem_reports` fields;
- the Claude answer to the first Stop after a run on that host ended `FAILED`;
- the new `chain run report` command and its store in the run's state;
- the `blocker-review` rubric: the list of recorded reports;
- the harness-chain contract, the architecture artifact, ADR 0016, and the
  `harness-chain` skill;
- the contract sentence about `qa_cycles`, aligned to what the runtime has
  counted since v5.2.

Excluded: the limits and their defaults; what each counter counts; the receipt
schema and marker; the gates and the verdict; the continuation authority of
either host; every Codex hook response and any Codex adapter value; a notice
for `CERTIFIED`, `BLOCKED`, or `NEEDS_REAPPROVAL`; a time or token signal; the
ordinary `execute` flow and its completion hook; and the release surfaces,
which F34 carries.

Architecture impact: `docs/reference/architecture.md` (chain run signals
paragraph) and ADR 0016, `docs/decisions/0016-chain-run-signals.md`.

## Decisions carried from design

- D33-1 (user decision, 2026-12-10): the chain runtime is in scope together
  with the skill wording; earlier decisions (ADR 0003, 0011, 0013, the limit
  defaults) are not reopened.
- D33-2: the usage line is appended to the Claude continuation reason, and
  status gains the limits as data.
- D33-3: the notice is sent once, on Claude Code, for a run on that host that
  ended `FAILED`. The response shape was recorded on Claude Code 2.1.337
  before the runtime changed.
- D33-4: a problem report is a bounded note with a fixed acknowledgment and no
  authority.
- D33-5: the `qa_cycles` contract sentence follows the runtime. The code path
  dates from 3d65a53 and was extended to abandonment in 5.12.0; no decision
  record says otherwise.

## Requirements

- R1: The working agent sees usage against the approved limits.
- R2: The user sees why a run on Claude Code ended `FAILED`, once.
- R3: The working agent can record a problem, and recording one decides
  nothing.
- R4: The contract, architecture artifact, decision record, and skill state
  the same rules.

Failure behavior: the chain hook stays fail-safe. A run written by an earlier
kit has no report list and no notice mark, and is read as an empty list and an
unsent notice. A report made while a verification holds the command lock is
answered as busy, like any second command.

## Risks and accepted limitations

- The host facts come from `claude -p` on Claude Code 2.1.337. How an
  interactive session displays the notice was not observed.
- The notice goes to whichever Claude session stops first after the run
  failed, and a run that an earlier kit left `FAILED` is announced once after
  a refresh.
- A report is unauthenticated text from the working agent. The runtime cannot
  detect a secret in it.
- A problem found after the run ended cannot be recorded.
- With the default limits a run reaches the review limit of 3 before the QA
  limit of 5, because every QA failure counts toward both. That is unchanged
  and stays a candidate.
- Nothing here was run on a live Codex host.
- This repository's own `unit` check has a timeout shorter than its run time,
  so completion evidence here is the release gates run directly, not an
  in-repository all-scope certificate.

<!-- ezpowers:spec:start -->
```json
{
  "schema_version": 1,
  "design_context": {
    "required": false,
    "reason": "Runtime hook answers, one runtime command, and contract text only; no UI structure, tokens, or reusable styling changes."
  },
  "criteria": [
    {
      "id": "AC-1",
      "requirement_id": "R1",
      "claim": "On Claude Code the answer to a Stop that continues a RUNNING or PENDING_LOOP run has exactly the keys decision and reason, its reason begins with the next action or the activation instruction and ends with the line 'Limits used: iterations I/N, validation failures I/N, review failures I/N, identical failures I/N, QA cycles I/N.' whose numbers equal the run's counters after that Stop and its approved limits, and a Codex Stop answer for the same states is unchanged.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-2",
      "requirement_id": "R1",
      "claim": "chain run status --json returns limits equal to the approval's effective limits and problem_reports as a list for a nonterminal and for a terminal run, its answer without a run is unchanged, and with a recorded reason that the console encoding cannot represent it still exits 0 with ASCII JSON that returns the reason.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-3",
      "requirement_id": "R2",
      "claim": "The first Claude Stop after a Claude-hosted run ended FAILED, including the Stop that itself reaches the iteration limit, answers exactly one key systemMessage with the text 'EZPowers chain run <run id> ended FAILED: <terminal reason>'; the next Claude Stop answers an empty object; a Claude Stop of a CERTIFIED or NEEDS_REAPPROVAL run answers an empty object; and a Codex Stop of a failed run answers continue false with the terminal reason every time and never marks the notice as sent.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-4",
      "requirement_id": "R3",
      "claim": "chain run report --reason <text> exits 0 only while the stored run status is RUNNING or PENDING_LOOP, stores the reason with first and last time and a count in the run's problem_reports, raises the count for an identical reason instead of adding an entry, answers every accepted report with the same acknowledgment, exits nonzero without storing anything for an empty reason, a reason longer than 2,000 characters, a twenty-first distinct reason, a terminal run, and a project without a run, and leaves the run's status, counters, gates, latest verification, and terminal reason and the pending challenge unchanged.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-5",
      "requirement_id": "R3",
      "claim": "The rubric injected for a blocker-review challenge lists every recorded problem report with its count and names them the main agent's claims, the rubric of a code-review challenge in the same run does not contain them, and a blocker-review rubric of a run without reports is the same text as before.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-6",
      "requirement_id": "R4",
      "claim": "The harness-chain contract, the architecture artifact, ADR 0016, and the harness-chain skill state the usage line, the status fields, the one-time FAILED notice, the report command with its bounds and its lack of authority, and the contract states that a failed, invalid, or abandoned adversarial-QA review increments qa_cycles and counts as a review failure.",
      "verify_type": "cli",
      "integration": true
    }
  ]
}
```
<!-- ezpowers:spec:end -->
