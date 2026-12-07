# F31: Session-scoped completion hook

## Outcome

A Claude Code session that changes nothing in a project is no longer held by
the ordinary completion Stop hook because an earlier session left the project
stale or uncertified. A session that did change the workspace is blocked
exactly as before, the block reason names the next command, and an installed
completion hook can be removed with the installer.

## Scope

Included:

- the ordinary completion adapter (`ezpowers.py hook --host <host>`): a
  session baseline stored at SessionStart on Claude Code, the session rule at
  Stop, and the next command in a `STALE` or `READY` block reason;
- the installer: an owned Claude SessionStart entry, its addition on
  `install --refresh`, and `--disable-hooks`;
- the contract and reference statements of that behavior.

- chain configuration, only in which entries it removes: applying a chain
  for a host also removes that host's owned completion SessionStart entry.

Excluded: the completion verdict, status, evidence, freshness, and
certification; what the chain hooks do and their continuation; an observe mode; an
exemption keyed on `stop_hook_active` or on a read-only marker; any change to
what Codex blocks; the stale-after-commit rule; refreshing any installed
project; and the release surfaces, which F32 carries.

Architecture impact: `docs/reference/architecture.md` (ordinary Stop adapter
paragraphs) and ADR 0015,
`docs/decisions/0015-session-scoped-completion-hook.md`.

## Decisions carried from design

- D31-1 (user decision, 2026-12-07): on Claude Code a Stop is blocked for a
  `STALE` or `READY` status only when what completion freshness binds differs
  from the session's baseline.
- D31-2: a baseline is stored only for a SessionStart whose `source` is
  `startup`, once per `session_id`, as one exclusively created file under the
  worktree's Git directory. Every other case stores nothing and the session is
  blocked as before.
- D31-6: a chain hook entry is never an owned completion entry.
- D31-3: a status of `FAIL` blocks whatever the session did.
- D31-4 (user decision, 2026-12-07): the installer can remove the owned
  completion entries, and `install --refresh` adds the SessionStart entry
  where the owned Claude Stop entry exists.
- D31-5: Codex stores no baseline and blocks as before.

## Requirements

- R1: A Claude session that changed nothing is not blocked for a stale or
  uncertified project and is told so.
- R2: Every session whose baseline is missing or no longer matches is blocked
  as before, and so is every Codex session.
- R3: A baseline is stored once, only for a fresh session, and never becomes
  part of the completion verdict.
- R4: A block reason names the next command.
- R5: The installer writes, upgrades, and removes the owned completion
  entries without touching other hooks.
- R6: The contracts and references state the same rules.

Failure behavior: every new input is read tolerantly. A missing or malformed
event field, a missing or unreadable baseline, or a binding that cannot be
computed yields the earlier verdict. A SessionStart event never blocks. An
event with no readable event name is judged as a Stop, as before.

## Risks and accepted limitations

- Host facts come from Claude Code 2.1.337: `claude -p` runs with resume,
  compaction, and a fork, and one agent started by Paseo. An interactive
  session and `/clear` were not recorded.
- Whether the host finishes a SessionStart command hook before the session's
  first tool call was not observed.
- Uncertified work left by an earlier session no longer blocks a later session
  that changes nothing. A session that changes a file and restores it, or that
  only runs `verify`, equals its baseline.
- A file that a check leaves behind and Git does not ignore counts as a
  change. A second session that edits the same worktree makes a read-only
  session look changed.
- No Codex payload was recorded.
- This repository's own `unit` check has a timeout shorter than its run time,
  so completion evidence here is the release gates run directly, not an
  in-repository all-scope certificate.

<!-- ezpowers:spec:start -->
```json
{
  "schema_version": 1,
  "design_context": {
    "required": false,
    "reason": "Runtime hook, installer, and contract text only; no UI structure, tokens, or reusable styling changes."
  },
  "criteria": [
    {
      "id": "AC-1",
      "requirement_id": "R1",
      "claim": "For Claude Code, after a SessionStart event with source startup stored a baseline for a session id, a Stop event with that session id in a project whose status is STALE or READY and whose freshness bindings are unchanged since the baseline exits 0 with a systemMessage that names the status and with no decision, also after verify --all, certify, or validate --activate of the same plan ran in between without changing a bound file.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-2",
      "requirement_id": "R2",
      "claim": "The completion hook blocks with the status reason when the Stop event has no session id or its session id has no baseline, when the baseline file is malformed, when a tracked file, an untracked file, Git HEAD, the installed runtime file, or in a planning project a Git-ignored deliverable changed after the baseline, when the active plan differs from the baseline, when the status is FAIL although nothing bound changed, and for Codex with the same events; and an event with no hook_event_name is judged as a Stop.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-3",
      "requirement_id": "R3",
      "claim": "A SessionStart event answers with an empty JSON object, stores a baseline only for source startup on Claude Code and only for a session id that is a safe file name, does not replace a stored baseline when a later SessionStart with the same session id arrives after the workspace changed, removes baseline files older than thirty days when it writes one, and leaves git status output, the runtime state file bytes, the status result, and the workspace fingerprint unchanged.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-4",
      "requirement_id": "R4",
      "claim": "On both hosts the block reason for a STALE status ends with 'Run verify --plan <active plan path> --all, then certify --plan <active plan path>.' and the block reason for a READY status ends with 'Run certify --plan <active plan path>.', with the real active plan path.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-5",
      "requirement_id": "R5",
      "claim": "install --enable-hooks claude writes one owned Stop entry and one owned SessionStart entry with matcher startup, and --enable-hooks codex writes only the Stop entry; install --refresh adds the SessionStart entry to a project that holds only the owned Claude Stop entry, leaves the settings file byte-identical on a second refresh, and writes no settings file for a project without the owned Stop entry; --disable-hooks, with and without --refresh, removes the owned completion entries of the named host from both events while an unrelated hook and a wiki hook remain; and naming one host in both --enable-hooks and --disable-hooks fails before any write.",
      "verify_type": "e2e",
      "integration": true
    },
    {
      "id": "AC-6",
      "requirement_id": "R6",
      "claim": "The verification and setup contracts, the architecture artifact, and ADR 0015 state the session rule, the startup-only baseline and its store under the Git directory, the unchanged FAIL block, the next command, the removal option, and that a chain entry is not a completion entry.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-7",
      "requirement_id": "R5",
      "claim": "In a project with a chain configured for Claude, install --refresh adds no completion SessionStart entry and --disable-hooks claude leaves the settings file byte-identical; and chain config apply for Claude in a project that holds the owned completion Stop and SessionStart entries removes both while installing the chain entries.",
      "verify_type": "e2e",
      "integration": true
    }
  ]
}
```
<!-- ezpowers:spec:end -->
