# ADR 0015: Completion hook blocks the session that changed the workspace

- Status: accepted
- Date: 2026-12-07
- Decision owners: EZPowers maintainers
- Related: `docs/reference/architecture.md`
- Amends: `docs/decisions/0012-completion-hook-wait-and-failure.md` ("only a
  fresh certified result permits stopping" gains a second exception, and the
  installed hook entry changes on refresh)

## Context

The optional ordinary Stop adapter (`ezpowers.py hook`) blocks a stop while an
active plan has no fresh certificate. It judges the project and never asks
what the stopping session did.

A usage report for 2026-11-14 to 2026-12-06 describes a session that was told
to answer read-only requests in a project whose certificate had gone stale
earlier. The session could not run `verify` or `certify` without breaking its
instruction, and the adapter blocked every stop. An advisor that read the
session transcript counted 36 blocks in three clusters and no file changed by
the session; the maintainers did not recount it. The project's
`.claude/settings.json` does carry the adapter.

A stale certificate is common in normal use: the workspace fingerprint
includes Git HEAD, so committing a certified tree makes it stale.

Recorded on Claude Code 2.1.337 on 2026-12-07 with a hook that stored every
SessionStart and Stop input:

- `claude -p`: SessionStart and Stop carry the same `session_id`. SessionStart
  has `source: "startup"` and no permission mode.
- `--resume` of that session sends SessionStart again with the same
  `session_id` and `source: "resume"`. `/compact` sends one with
  `source: "compact"` and the same `session_id`.
- `--resume --fork-session` sends SessionStart with a new `session_id` and
  `source: "fork"`. The input names no parent session.
- An agent started by Paseo sends one SessionStart with `source: "startup"`.
  Each later turn of that agent ends in a Stop with the same `session_id` and
  no further SessionStart.

No Codex payload was recorded.

## Decision

1. **Baseline.** On Claude Code the adapter also runs at SessionStart. When
   `source` is `startup` and the session has no baseline yet, it stores a
   digest of what completion freshness binds: the active plan, the plan, spec,
   and config hashes, the installed kit identity, the workspace snapshot, and
   for a planning project the artifact snapshot. An existing baseline is never
   replaced. A SessionStart with any other source, a session id that is not a
   safe file name, or a binding that cannot be computed stores nothing. A
   SessionStart event never blocks and never prints a warning.
2. **Store.** Each baseline is one small file named after the session id in
   `ezpowers-sessions/` under the worktree's Git directory, created
   exclusively so the first write wins without a lock. The store is local to
   the machine and the worktree, is never shown by `git status`, and is
   already outside the workspace fingerprint. Files older than thirty days are
   removed when a baseline is written. The runtime state file is not touched.
3. **Session rule.** A Claude Stop whose status is `STALE` or `READY` is not
   blocked when the session has a readable baseline and the same digest
   computed now equals it. The adapter answers with a `systemMessage` notice
   that names the status. In every other case the Stop is judged as before: no
   or an unreadable baseline, a different digest, a binding that cannot be
   computed, and a status of `FAIL` all block.
4. **Next command.** A block reason for `STALE` or `READY` ends with the
   runtime commands that move the project on, with the active plan's path.
5. **Removal.** The installer takes `--disable-hooks claude|codex|both`. It
   removes the runtime-owned completion entries of that host and leaves every
   other hook in place.
6. **Installed entries.** `--enable-hooks claude` writes an owned SessionStart
   entry with the matcher `startup` beside the Stop entry. `install --refresh`
   adds the SessionStart entry to a project that already has the owned Claude
   Stop entry, and changes nothing else in the host settings.
7. **Ownership.** A chain hook entry is never a completion entry, although its
   arguments also contain `hook`. Applying a chain configuration for a host
   removes that host's owned completion entries from Stop and SessionStart.

Codex is unchanged except for rules 4 and 5. The completion verdict, status,
evidence, freshness, and certification do not change.

## Considered options

- **Only the removal option and the next command.** Recommended by one
  advisor, which held that a session exemption needs a trustworthy session
  signal and a decision of its own. The user chose the session rule; the
  recorded payloads and this ADR are that signal and that decision. With the
  hook left installed, removal alone repeats the reported loop.
- **Exempt a session that is marked read-only.** Rejected. Read-only was a
  prompt instruction; no hook input carries it.
- **Allow every Stop whose `stop_hook_active` is true, or stop blocking an
  unchanged workspace after the first block.** Rejected in ADR 0012 and again
  here: the gate would become one reminder for a session that did change the
  workspace.
- **Add an observe mode.** Still declined. The operator would have to opt in
  per project before the incident.
- **Store a baseline for every SessionStart source.** Rejected. A fork made
  after an edit would get a baseline that already contains the edit, and a
  resume in a project that enabled the hook after the session began would
  hide what the session had changed.
- **Let an unchanged session pass a `FAIL` status too.** Rejected. The state
  file is not part of the digest, so a session that broke it would look
  unchanged.
- **Compare only the workspace fingerprint.** Rejected. A planning deliverable
  that Git ignores and an installed kit that Git ignores are bound by
  freshness and not by the workspace fingerprint, so a session that changed
  one would have looked unchanged.
- **Keep the baselines in the runtime state file.** Rejected. Projects track
  that file in Git, so every session start would leave a read-only session
  with a modified tracked file, and it would add a writer to the file every
  command and lock-free reader uses.
- **Keep the baselines under `.ezpowers/`.** Rejected. A new path there would
  have to be excluded from the workspace fingerprint, and it would show as an
  untracked file in every project.
- **Leave installed projects with the Stop entry alone on refresh.** Rejected
  by the user. Without a SessionStart entry no session has a baseline and
  nothing improves.
- **Decide stale-after-commit here.** Deferred. It changes the freshness rule
  itself and stays a candidate.

## Consequences

- The adapter's meaning changes on Claude Code from "the project is not
  certified" to "what freshness binds differs from this session's start and
  the project is not certified". Uncertified work that an earlier session left
  behind no longer blocks a later session that changes nothing. The notice is
  the only signal, and it repeats at every Stop of such a session.
- The rule compares two states and does not watch the session. A session that
  changes a file and restores it, or commits and resets, equals its baseline
  and is not blocked. A session that only runs `verify` equals it too and gets
  the notice at `READY`.
- The baseline is outside the digest, like the state file. A session that
  rewrites its own baseline can open the gate, as a session that edits the
  state file already could. Deleting it blocks.
- One piece of runtime data now lives outside `.ezpowers/`, under the Git
  directory.
- A session that commits changes HEAD and is blocked as before.
- A read-only session is blocked when another session changes the same
  worktree meanwhile, because the fingerprint describes the worktree.
- A check or test run that leaves a file Git does not ignore counts as a
  change.
- Forked sessions, sessions resumed in a project that had no baseline for
  them, and sessions started any other way than `startup` are blocked as
  before.
- Each fresh Claude session start computes the freshness bindings once.
- `install --refresh` now changes `.claude/settings.json` once in a project
  that enabled the Claude completion hook, without a new host version check:
  the entry it adds needs nothing the existing Stop entry did not. A session
  that is already running has no baseline and is blocked as before.
- Not observed: whether the host finishes a SessionStart command hook before
  the session's first tool call, `/clear`, `--continue`, and an interactive
  session.
- Codex blocks in every case in which it blocked before. Whether its
  SessionStart and Stop share a session id was not recorded.
- An installed project gets none of this until its kit is refreshed. The
  project of the reported incident runs an older kit and was not refreshed.
