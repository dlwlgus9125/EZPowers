# EZPowers Progress

What is in the tree, what is open, and what comes next. Earlier state,
declined ideas, and verification evidence up to v5.15.0 are in
[the progress record through v5.15.0](docs/reports/progress-through-v5.15.0.md);
per-release evidence is in `harness_versions/changelog.jsonl`.

## Now

v5.16.2 is the plugin on `main`, with the project kit of v5.16.1. Installed
projects keep their version until someone runs `install --refresh` there. What
the two changed:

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
- **F40 on Codex, `ezpowers-first-use` 1.0.0.** A second plugin shows Codex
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

- **F19 is deferred.** The committed probe
  `python scripts/plugin_smoke.py --host both --live-diagnose` passed on
  Claude Code and failed on Codex on 2026-12-10; the declined reproduction is
  unexplained. Details are in the progress record.
- `wrap-up`, the one-message interview, and the first real use were not run on
  a live Codex host. That the text reaches Codex was seen with a stand-in
  model; what a real one does with it was not.
- The session text of v5.16.2 was measured in three requests, two of them with
  the installed plugin at the maintainer's everyday effort. v5.16.1 was not run
  at that effort.
- Two of the three reports behind F40 came from long sessions that shared the
  work among agents. That shape was not measured, and neither was a tool
  installed outside the folders the text names.
- `python scripts/plugin_smoke.py --host both --live-finish` has not been run
  as a whole; its three Claude scenarios were run one by one.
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
