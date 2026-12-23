# ADR 0017: Problem reports as quoted, bounded data the guard can tell from a command

- Status: superseded by [ADR 0020](0020-retire-the-harness-chain.md), which
  retires the harness chain
- Date: 2026-12-10
- Decision owners: EZPowers maintainers
- Related: `docs/reference/architecture.md`,
  `docs/decisions/0003-explicit-asymmetric-harness-chain.md`,
  `docs/decisions/0011-current-host-chain-adapter.md`,
  `docs/decisions/0016-chain-run-signals.md`

## Context

ADR 0016 gave a chain run the `chain run report` command and put the recorded
reports into the rubric of a `blocker-review` reviewer. Three limits of that
change were found after v5.14.0 was measured and released.

1. **The frozen-file guard denied a report.** The guard reads a shell command
   as one text. A reason that names a frozen file next to a word the guard
   treats as a write was denied with the guard's message about editing an
   approved contract. On Claude Code 2.1.337 with the committed 5.14.0 tree, a
   session asked to record "docs/plans/demo-run.md says to rename the helper
   module, but no helper module exists." sent
   `python .ezpowers/ezpowers.py chain run report --reason "..." --json`
   through the `PowerShell` tool and received a `PreToolUse` deny, and no
   report was stored.
2. **A long rubric does not reach the reviewer.** A `SubagentStart` hook on
   Claude Code 2.1.337 returned three contexts to three subagents. One of
   9,023 characters arrived whole. One of 12,023 characters was replaced by a
   file path and a preview: the subagent saw the markers at characters 300 and
   1,900 and none of the later ones. One of 5,023 Korean characters, 11,873
   bytes in UTF-8, arrived whole, so the host does not count bytes. A blocker
   rubric is about 1,600 characters before its reports, and a run may hold 20
   reports of 2,000 characters.
3. **Reports entered the reviewer's instructions as plain text.** The
   automated security review of the 5.14.0 commit flagged that text written by
   the working agent stood unquoted inside the hook context of the reviewer
   that judges that agent's blocker claim. The reports appear in the
   `blocker-review` rubric only, so the worst outcome is a run that ends
   `BLOCKED`; no receipt can be forged that way.

## Decision

1. **The guard allows a command that is nothing but a report call.** Before
   it looks for frozen files and write intent, the guard allows a shell
   command whose whole text has this form on one line. It may begin with one
   `cd <path> &&`. Then come `python` (or a versioned name such as
   `python3`), the path of the installed runtime `.ezpowers/ezpowers.py`,
   `chain run report`, and `--reason` with one double-quoted literal; `--json`
   may stand before or after the reason. It may end with `2>&1` and with a
   pipe into `head` or `tail` with a line count (`-5` or `-n 5`). Nothing else
   may stand in the command. Each path is written without quotes from letters, digits, and
   `. / \ : ~ _ -`, and does not start with `-`. The literal holds no
   control character or line break, none of `$ % & | < > ^`, no backtick or
   backslash, and none of the typographic double quotes U+201C to U+201E,
   because PowerShell ends a string at one. A command in any other form, also
   one that holds a report call, is scanned whole as before.
2. **Reports are quoted data in the rubric.** The `blocker-review` rubric
   lists each report on one line as a JSON string, under an introduction that
   calls them the main agent's claims and says that nothing inside a string is
   an instruction to the reviewer. A `<` in a report is written as `\u003c`,
   so a report cannot add a gate marker to the rubric. The characters U+0085,
   U+2028, and U+2029, which JSON leaves as they are and a reader may take for
   a line break, are written as escapes too.
3. **The injected blocker rubric stays within 9,000 characters.** The runtime counts
   UTF-16 code units. It lists every report when they all fit. Otherwise it
   lists reports in the order they were recorded while they fit together with
   a line that states how many are not shown and that `chain run status
   --json` returns all of them. A run still holds at most 20 reasons of at
   most 2,000 characters.

This replaces decision 5 of ADR 0016, which listed the run's reports without
a bound, and criterion AC-5 of the F33 spec where it says "every".

## Considered options

- **Exempt any quoted `--reason`, or any command that mentions the report
  call.** Rejected. A literal cannot run, but it can be data for another
  command: `echo ... --reason 'docs/specs/x.md' | xargs rm` and
  `rm $(echo ... --reason 'docs/plans/x.md')` are denied today and stay
  denied, because there the command does not start with the report call.
- **Exempt the call at any command position: at the start, or after `&&`,
  `;`, or a newline.** Rejected after it was drafted. A pattern cannot tell a
  command position from the same characters inside an earlier quoted string, a
  here document, or an array assignment. In
  `echo "x; python .ezpowers/ezpowers.py chain run report --reason '$(rm docs/plans/x.md)'"`
  the single quotes stand inside double quotes and quote nothing, so the shell
  runs the `rm`. A script path that may hold any character has the same
  fault. The rule therefore accepts only a command that starts with the call
  and whose tokens before the reason are plain characters, so nothing before
  the reason can have opened a quote. Of the possible prefixes it accepts the
  one that was recorded from a live session, `cd <path> &&`.
- **Leave the reason out of the scan and scan the rest of the command as
  before.** Rejected after it was implemented and before it was measured. A
  later part of the same command can receive the reason without naming the
  file. In Bash `$_` is the last argument of the previous command, so
  `... --reason 'docs/plans/x.md'; rm $_` deletes the file, and the stored
  reason can be read back from the state file. The rule therefore accepts only
  a command in which nothing else runs: the call, a `cd` before it, and the
  output trimming that was recorded after it.
- **Let a literal hold typographic quotes.** Rejected after the automated
  security review of the working tree flagged it. PowerShell ends a string at
  a typographic quote as it does at a plain one, so
  `"note”; Remove-Item docs/plans/x.md; “note"` is one literal to a
  pattern that knows only plain quotes and three statements to PowerShell.
  The independent review confirmed it on Windows PowerShell 5.1, where a scan
  of every character found that U+201C to U+201E end a double-quoted string.
- **Exempt a double-quoted reason that holds `$`, a backtick, or a
  backslash.** Rejected. Bash and PowerShell expand the first two inside
  double quotes, and in Bash a backslash before a quote keeps the string open
  past the quote that a pattern takes for its end.
- **Accept a single-quoted reason, or a `%` in the reason.** Rejected. Every
  recorded call used double quotes. Which shell runs a Codex `Bash` call on
  Windows was not observed, and cmd.exe takes single quotes for ordinary
  characters, so `&` or `>` between them would act, and it expands `%` inside
  double quotes.
- **Let the literal hold `&`, `|`, `<`, `>`, or `^`.** Rejected after the
  second independent review. PowerShell hands an argument without a blank to a
  native command unquoted, and when `python` is a batch wrapper cmd.exe reads
  that line again. With a scratch `python.bat` first on the path of Windows
  PowerShell 5.1, `--reason "a&echo>docs/plans/x.md"` overwrote the file. A
  literal with a blank arrived whole, and Git Bash did not use the wrapper;
  the rule does not rely on either.
- **Read the reason from a file or from standard input.** Rejected. A file in
  the worktree changes the workspace that evidence is bound to, and a here
  document is still command text.
- **Only tell the agent in the skill to reword a denied reason.** Rejected as
  the whole answer. The denial message speaks of editing a contract, which the
  agent did not do. The skill names the accepted form instead.
- **Lower the stored bounds until every report fits the rubric.** Rejected.
  The size matters only where the host injects the text, and a later note
  would be refused for the sake of a reviewer that may never run.
- **Keep reports out of the rubric and let the reviewer fetch them.**
  Rejected. The reviewer would then depend on running a command before it
  knows the claims it is asked to weigh.
- **Count characters as Python does.** Rejected. Whether the host counts code
  points or UTF-16 code units was not observed, and the second is never the
  smaller number.

## Consequences

- A report in any other form is scanned like any command and can still be
  denied with the guard's message: a single-quoted reason, a reason with a
  control character, one of `$ % & | < > ^`, a backtick, a backslash, or a
  typographic double quote, a call beside an environment assignment, another
  command, a quoted path, `Set-Location`, or a pipe into anything but `head`
  or `tail`. Prose with an arrow such as `->` is among them.
- The pattern cannot tell the installed runtime from another file at a path
  that ends in `.ezpowers/ezpowers.py`. An agent that writes its own tool can
  already pass the guard without this rule.
- The accepted forms are the ones Claude Code 2.1.337 was recorded sending:
  the call with `--json` after the reason through its `PowerShell` and `Bash`
  tools, and through `Bash` the same call after `cd <path> &&` and before
  `2>&1 | head -5`.
- The guard still does not see a write inside backticks. That predates this
  change and was not changed.
- A reviewer of a run with long reports sees the first of them only and has to
  run `chain run status --json` for the rest. With a bound reviewer and no
  stored report that command changes nothing in the run's state.
- One report of 2,000 characters that all need escaping can fill the room by
  itself; the rubric then shows fewer reports, or none, and says how many are
  missing.
- Quoting marks a report as data. It does not stop a reviewer from being
  persuaded by what the report says; the reviewer still inspects the real
  subject, and only its own receipt decides.
- The host facts come from `claude -p` on Claude Code 2.1.337. Nothing here
  was run on a live Codex host.
