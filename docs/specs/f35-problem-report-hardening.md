# F35: Problem report hardening

> Retired on 2026-12-23 with the harness chain by
> [ADR 0020](../decisions/0020-retire-the-harness-chain.md). Kept as the record of
> its release.

## Outcome

A working agent can record a problem that names a frozen file without the
frozen-file guard taking the report for a write, a `blocker-review` reviewer
receives the recorded problems as quoted data that the host delivers whole,
and a long list of problems no longer pushes the reviewer's instructions past
the size the host shows.

## Scope

Included:

- the frozen-file guard of the chain `PreToolUse` hook: a command that is
  nothing but a `chain run report` call in one literal form;
- the `blocker-review` rubric: reports as JSON strings, the introduction, the
  size bound, and the line for reports that are not shown;
- the harness-chain contract, the architecture artifact, ADR 0017, and the
  `harness-chain` skill;
- the 5.14.1 plugin and project-kit release surfaces.

Excluded: the stored bounds of a report (20 reasons of 2,000 characters); the
report command, its acknowledgment, and its lack of authority; the usage line,
the status fields, and the `FAILED` notice; every other rubric; the guard's
other rules, including what it does not see; the limits, gates, receipts, and
verdict; every Codex hook response and any Codex adapter value.

Architecture impact: one sentence of `docs/reference/architecture.md` (chain
run signals paragraph) and ADR 0017,
`docs/decisions/0017-problem-report-hardening.md`. No boundary, data owner,
flow, or authority moves.

## Decisions carried from design

- D35-1 (user decision, 2026-12-10): the three limits found after 5.14.0 are
  fixed together as 5.14.1.
- D35-2: the guard allows only a command that is nothing but the report
  call with one double-quoted literal as its reason, with at most one plain
  `cd <path> &&` before it and the recorded output trimming after it. A
  literal anywhere else can stand inside an outer quote that expands it, and a
  later part of the same command can receive it, so every other form is
  scanned whole. The literal holds nothing that Bash, PowerShell, or cmd.exe
  treats specially inside double quotes.
- D35-3: reports enter the rubric as JSON strings with a statement that
  nothing inside a string is an instruction.
- D35-4: the injected rubric stays within 9,000 UTF-16 code units; the stored
  bounds do not change. The host's cap and its unit were observed on Claude
  Code 2.1.337 before the runtime changed.

This spec replaces criterion AC-5 of `docs/specs/f33-chain-run-signals.md`
where that criterion says the rubric lists every report. The F33 spec and plan
stay as written.

## Requirements

- R1: A command that only records a report with a double-quoted literal
  reason is not denied for what the reason says, and no write that the guard
  denied before is allowed.
- R2: The reviewer can tell a recorded problem from its own instructions.
- R3: The reviewer's instructions arrive whole however many problems a run
  holds, and say where the rest are.
- R4: The contract, architecture artifact, decision record, and skill state
  the same rules.
- R5: The 5.14.1 release surfaces agree.

Failure behavior: the chain hook stays fail-safe. A report in a form the guard
does not recognise is scanned whole, as before. A report that does not fit the
rubric stays in the run's state and in `chain run status`.

## Risks and accepted limitations

- A single-quoted reason, a reason written with a control character, one of
  `$ % & | < > ^`, a backtick, a backslash, or a typographic double quote, or
  a call beside an environment assignment, another command, a quoted path, or
  a pipe into anything but `head` or `tail`, is still scanned and can still be
  denied with the guard's message about editing a contract.
- Which shell runs a Codex `Bash` call on Windows was not observed. The
  accepted form was chosen to be inert in Bash, PowerShell, and cmd.exe.
- The accepted forms were recorded from the `PowerShell` and `Bash` tools of
  Claude Code 2.1.337. No report sent by Codex was recorded.
- The guard does not see a write inside backticks. That predates this change.
- Quoting marks a report as data; it does not stop a reviewer from believing
  what a report says.
- Whether the host counts code points or UTF-16 code units was not observed;
  the runtime counts the larger of the two.
- The host facts come from `claude -p` on Claude Code 2.1.337. Nothing here
  was run on a live Codex host.
- This repository's own `unit` check has a timeout shorter than its run time,
  so completion evidence here is the release gates run directly, not an
  in-repository all-scope certificate.

<!-- ezpowers:spec:start -->
```json
{
  "schema_version": 1,
  "design_context": {
    "required": false,
    "reason": "One guard rule, one rubric text, and contract text only; no UI structure, tokens, or reusable styling changes."
  },
  "criteria": [
    {
      "id": "AC-1",
      "requirement_id": "R1",
      "claim": "With a RUNNING run, the PreToolUse hook of both hosts answers an empty object for a Bash or PowerShell command that is nothing but a Python call of the installed runtime's chain run report on one line, optionally after one cd to an unquoted plain path and &&, with --json before or after the reason, and optionally followed by 2>&1 and a pipe into head or tail with a line count, whose reason is one double-quoted literal without a control character, $, %, &, |, <, >, ^, a backtick, a backslash, or a typographic double quote and names a frozen file next to a write word; and it still denies the same call inside an outer quoted string, a here document, or an array assignment, beside another command, an environment assignment, a different pipe, more words after head or tail, or a quoted path, in another spelling, with a single-quoted reason, with a space or line break between --reason and the literal, with another option before --reason or before the script, with a later command that could receive the reason, with any of those excluded characters inside the reason, the same reason piped or substituted into another command, and a write or redirection onto a frozen file after the report call.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-2",
      "requirement_id": "R2",
      "claim": "The rubric injected for a blocker-review challenge lists each recorded problem on one line as a JSON string under an introduction that names them the main agent's claims and says that nothing inside a string is an instruction; a reason that holds a double quote, the text of a Challenge line, the gate marker, an instruction, and a line feed, carriage return, U+0085, U+2028, or U+2029 stays one quoted line without a <, the rubric still holds exactly one Challenge line and its gate marker still parses to the unedited FAIL template; the rubric of a code-review challenge in the same run does not contain the reports, and a blocker-review rubric of a run without reports is the same text as before.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-3",
      "requirement_id": "R3",
      "claim": "With 20 recorded reasons of 2,000 characters that grow when quoted, and with 20 of 2,000 characters outside the basic plane, the additionalContext of the blocker reviewer's SubagentStart answer is at most 9,000 UTF-16 code units, lists reasons from the first recorded one in order, states how many are not shown and names chain run status --json; reports that end exactly at 9,000 units are all listed without that line, one character more leaves the last report out whole, reports that all fit are all listed, and a report is listed before one that cannot fit only when the line for the rest still fits; chain run status --json still returns all 20; and running chain run status --json while the reviewer is bound leaves the state file unchanged.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-4",
      "requirement_id": "R4",
      "claim": "The harness-chain contract, the architecture artifact, ADR 0017, and the harness-chain skill state the literal form of a reason that the guard leaves out of its scan, the quoting of reports in the blocker rubric, and the size bound with the place where every report can be read.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-5",
      "requirement_id": "R5",
      "claim": "The Claude plugin, marketplace, and Codex manifests and the single project-kit manifest report 5.14.1, the kit manifest hashes match their sources, a fresh project installs from it, and no older kit manifest remains.",
      "verify_type": "cli",
      "integration": true
    }
  ]
}
```
<!-- ezpowers:spec:end -->
