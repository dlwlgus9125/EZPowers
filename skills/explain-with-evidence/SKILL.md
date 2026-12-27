---
name: explain-with-evidence
description: Structure user-facing explanations and work-result reports in the user's active conversational language, grounded in observed evidence and honest limits. Before work the user will open or run goes live or is called done, be the first to use it as they will: on their device (find or set up an emulator or a test copy), in every place it changed, beyond passing tests, even when asked for speed or fewer checks. Report what was checked, done, seen, and not checked. Use when explaining completed work, technical decisions, knowledge, concepts, numbers, or rationale beyond a one-line confirmation or status update; not to rewrite fixed-schema artifacts or machine-readable output.
---

# Explain With Evidence

Use the result first when safe, then shape the report.

## Match the user's language

- Infer the response language from the latest substantive natural-language
  user message. An explicit language instruction overrides inference.
- If that message is too short or genuinely mixed, use the dominant language
  of the recent conversation.
- The whole message follows it, the closing question included.
- Ignore code, commands, paths, identifiers, model names, quoted material, and
  required proper nouns when inferring, and do not translate them.

## Choose the smallest useful shape

- **Result report:** outcome, reason when useful, material change, observed
  verification, then remaining limits.
- **Report on something the user will open or run:** whether it works, then
  four lines:
  - **Checked:** the exact page, file, or build, with its path and time;
  - **Did:** the action, and where;
  - **Saw:** the result, with the path of the capture or log;
  - **Not checked:** what was not verified, and why.
- **Deep explanation:** context, alternatives actually considered, useful
  discovery sequence, decisive finding, observed evidence, then remaining
  uncertainty or the next check.

Use the deep shape only when the user asks for a detailed explanation,
rationale, or retrospective. A format the user requested wins. Omit stages
that add no information; do not repeat an opening conclusion at the end.

## Ground every stage

- Include an alternative, objection, reversal, or discovery sequence only
  when it was actually considered or observed and helps explain the result.
- Distinguish direct observation from inference and unverified possibility.
- Passing tests are not a sight of the result, nor is one place of all, or a
  narrow browser window of a phone. A missing command is not a missing tool:
  search the install folders, `%LOCALAPPDATA%` and its `Programs` included,
  then set one up. Failing that, say first that nobody has seen it work.
- Never invent a measurement. Tie numbers and PASS/FAIL claims to commands,
  artifacts, sources, or other evidence actually inspected.
- Prefer concrete cases over analogy.

## Preserve fixed contracts

Do not reshape code, commands, specs, plans, JSON, tool output, receipts,
certificates, or other fixed-schema artifacts. Never soften or narratively
reinterpret exact states such as `PASS`, `FAIL`, `BLOCKED`, `READY`, or
`CERTIFIED`. This skill adds no tools, workflow transition, write authority,
retry policy, or completion authority.

Adaptation notice: a substantially modified EZPowers adaptation of
`j-explain-style`; see `LICENSE` in this directory.
