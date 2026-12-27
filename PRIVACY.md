# Privacy Policy

EZPowers is a local Claude Code and Codex workflow plugin. It does not collect,
transmit, sell, or share personal data on its own.

The plugin contains local instructions, skills, workflow guidance, a
repository documentation registry, and an optional worktree-local wiki. At the
start of a session one fixed text is printed: on Claude Code by the plugin
itself, on Codex by the separate plugin `ezpowers-first-use`, which runs only
after the user has approved it. That entry reads no project or session data. Wiki
SessionEnd capture is disabled by default. When explicitly enabled, the local
runtime stores only a session identifier fingerprint, host/lifecycle metadata,
changed project-relative paths, active plan, and check IDs/statuses. It does
not store transcripts, prompts, responses, tool payloads, command output,
environment variables, credentials, or file contents.

`scripts/session-review.py`, run by the `wrap-up` skill at most once a week,
reads the session logs that Claude Code and Codex already keep on this
machine. It sends nothing. To the session that called it, it prints counts and
times, and the names behind the largest ones: check commands, hooks, project
folders, and titles of questions. Of a command it shows only the program or
script, file and test names, and a few fixed words such as `run`. The rest,
such as options, their values, and quoted text, can hold secrets and is left
out. Its own file, `session-review.json` in the user's local application data
folder, keeps weekly numbers, dates, and one line for each change the user
accepted or declined. It never stores conversation text or command lines.
Deleting that file resets it.

`wrap-up` may also save up to three of the user's corrections per session in
the host's own memory. It does not save secrets, personal data, or parts of
the conversation.

EZPowers makes no network call for documentation lint, wiki storage, or wiki
search. Any data sent to Claude Code, Codex, Anthropic, OpenAI, or another
service is governed by the user's host configuration and the services they
choose to use.

If future EZPowers features add telemetry, network calls, or external integrations, they must be documented here before release.
