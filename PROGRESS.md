# EZPowers Progress

What is in the tree, what is open, and what comes next. Earlier state,
declined ideas, and verification evidence up to v5.15.0 are in
[the progress record through v5.15.0](docs/reports/progress-through-v5.15.0.md);
per-release evidence is in `harness_versions/changelog.jsonl`.

## Now

v5.16.4 is the plugin and the project kit in this tree. Installed projects keep
their version until someone runs `install --refresh` there. What it changed:

- **F42, no document that nobody asked for.** On work on a screen Codex opened
  `frontend-design` by its name alone and left the documents of that skill in the
  project. It now opens only when the user names it, on both hosts. The screen
  practice names documents that a session leaves behind, and it counts the
  sub-agents of Codex, which it had taken for none. One live Codex session without
  the skill in its list left no document
  ([ADR 0022](docs/decisions/0022-a-screen-is-shown-before-it-is-built.md)).

v5.16.3 before it changed:

- **F41, a screen is shown before it is built.** Results kept coming back with
  things nobody had asked for: in 9 of 31 recorded conversations of December
  the result differed from the request, most often because a screen was built
  without a picture or because nobody said where a picture differed. Work that
  adds, moves, or removes something on a screen now starts with a picture over
  today's screen. A new sub-agent compares it with what the user said, what
  still differs opens the message, and only what the user approved is built.
  The finished screens are compared once more
  ([ADR 0022](docs/decisions/0022-a-screen-is-shown-before-it-is-built.md)).
- **`ezpowers-first-use` 1.1.0** shows Codex sessions the same text. 1.0.0 was
  never released.

v5.16.1 and v5.16.2 before it:

- **F40, the first real use is never left to the user.** Three results were
  called done and stopped working in the user's hands. The skills now ask for
  the first real use before anything goes live: on the user's kind of device,
  in every place the change reaches, and back out. The planning skills no
  longer count a stand-in as that use. On a practice project v5.16.0 published
  a version that stops on the phone in 2 of 3 plain requests and left the
  phone out of 2 of 2 plans; the new text did so in 0 of 3 and 0 of 2. Under
  the maintainer's own settings v5.16.1 still failed in the first plain
  request: the session did not load the skill that held the rule. v5.16.2
  shows the rule to every Claude Code session at its start, and the same
  request passed, also with the installed plugin
  ([ADR 0021](docs/decisions/0021-the-user-is-never-the-first-to-use-it.md)).
- **F40 on Codex, the plugin `ezpowers-first-use`.** A second plugin shows Codex
  sessions the same text. It is separate because Codex drops the approval of a
  plugin with a hook whenever one of its files changes; the user approves this
  one once in the terminal. Leave `codex-first-use/` out of version bumps.

v5.16.0 before it changed:

- **F37, one message to start and one look to finish.** `deep-interview`
  sends one message and the answer starts the work: on eleven recorded
  requests it brought up 32 of 36 decisions with one stop, where v5.15.0
  brought up 26 with three. Reports say what was checked, done, seen, and not
  checked. Covering tests run while editing and the full suite once at the
  end. A spec holds about twelve observable criteria, and the strict path
  runs only on request
  ([ADR 0019](docs/decisions/0019-one-message-start-and-seen-finish.md)).
- **F38, a session close that learns.** The plugin-only `wrap-up` skill keeps
  the user's corrections in the host's memory and offers at most one measured
  change a week, read from the local session logs by
  `scripts/session-review.py` (ADR 0019).
- **F39, the harness chain is retired.** The runtime is about 40% smaller and
  `install --refresh` cleans up what a chain left in a project
  ([ADR 0020](docs/decisions/0020-retire-the-harness-chain.md)).

## Open

- **Codex leaves pictures and records behind and does not say so.** The session
  that left no document still left three pictures and two text records of its own
  use, and no message named the records. It also did not say that the text of the
  new panel is gone once the app is closed, although its sub-agent had pointed at
  that (ADR 0022).
- **Nobody can read what Codex asks a sub-agent.** The task is encrypted. A pass
  of `python scripts/plugin_smoke.py --host codex --live-screen` prints what the
  sub-agents answered; read that before you call it a comparison.
- **The picture was practised in single sessions.** On Claude Code all five
  screen requests, one of them with the installed plugin, and the plain request
  of `--live-finish` passed with the text of v5.16.3; v5.16.2 put a button of its
  own choice on the phone. On Codex the plain request was run three times. That
  shows that the text can be followed, not how often it is. Work on a screen took
  5 to 9 minutes instead of 3 (ADR 0022).
- **F19 is deferred.** The committed probe
  `python scripts/plugin_smoke.py --host both --live-diagnose` passed on
  Claude Code and failed on Codex on 2026-12-10; the declined reproduction is
  unexplained. Details are in the progress record.
- `wrap-up`, the one-message interview, and `--live-finish` were not run on a
  live Codex host.
- The session text of v5.16.2 was measured in three requests, two of them with
  the installed plugin at the maintainer's everyday effort. v5.16.1 was not run
  at that effort.
- Two of the three reports behind F40 and the one behind F41 came from long
  sessions that shared the work among agents. That shape was not measured, and
  neither was a real phone or a tool installed outside the folders the text
  names.
- `python scripts/plugin_smoke.py --host both --live-finish` has not been run
  as a whole; its three Claude scenarios were run one by one, and with v5.16.3
  only the plain one again.
- `frontend-design`, `design-architecture`, and
  `improve-codebase-architecture` still ask one question at a time.
- This source repository has no installed kit, so `verify` and `certify` do
  not run here. Release evidence is the gates in `AGENTS.md`, run directly.

## Limits that stay

- Screenshot generation and visual diffs stay outside the core. The readiness
  detector gates those lanes only when the target project has the tooling or
  its plan adds it.
- The runtime enforces provenance, structure, links, ownership, and hashes.
  It cannot prove that every sentence in a document is true.
- Hashes detect accidental or partial tampering. They do not stop someone who
  can rewrite state, artifacts, and hashes together.
