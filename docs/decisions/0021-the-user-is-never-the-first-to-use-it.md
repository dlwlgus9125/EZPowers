# 0021. The user is never the first to use it

- Status: accepted; amends decision 2 and 3 of
  [ADR 0019](0019-one-message-start-and-seen-finish.md); decisions 1 and 5 are
  extended by [ADR 0022](0022-a-screen-is-shown-before-it-is-built.md)
- Date: 2026-12-27

## Context

The maintainer reported three results that were called done and did not work
when they were used. In all three, the user was the first person to really use
the result.

- **2026-12-16, v5.15.0, strict path.** Going back from a screen stopped the
  app. A criterion in the spec covered it. The plan bound the criterion to a
  render test with a stand-in, and left the phone to a checklist for the user
  after delivery. 3,119 tests, two reviews, and the certificate had passed.
- **2026-12-26, v5.16.0, a request that began with `deep-interview`.** A
  comment box took no typing in some scenes. It had been tried in one of
  fifteen and reported as working.
- **2026-12-27, the same session.** Leaving a screen stopped the phone app.
  The phone was listed under "not checked" and the live plugin was replaced
  anyway. An emulator on the same machine showed the failure in about six
  minutes. It was installed, but not on the command path.

The user had asked for less checking, and drew the line afterwards: unneeded
checks were to go, not the use of the result.

Two gaps in the text allowed this. The planning skills counted a stand-in as a
real check and let an outcome that was not checked be "reported to the user";
that was so before v5.16.0. ADR 0019 then told the host to spare its checks
without naming what must stay, and let the line "not checked" end the work.
The runtime was not weaker: what v5.16.0 removed belonged to the harness chain.

## Decision

1. **The one who puts the result together uses it first.** Before it replaces
   what the user has, they use it as the user will: on the user's kind of
   device, in every place the change reaches, and back out. A failure found
   there is fixed first, however old its cause. A worker's report is a claim.
2. **A wish for speed cuts repeats, never this use.**
3. **A missing command is not a missing tool.** The host looks in the install
   folders, `%LOCALAPPDATA%` and its `Programs` included, else sets up an
   emulator or a test copy and goes on. It still asks before anything that
   costs money, needs an account, or is hard to undo. A device that cannot be
   set up on this machine does not stop the work: the report says first that
   nobody has used it there, and a way back is kept.
4. **The strict path plans this use.** Every user flow on a screen has one
   `e2e` criterion with `integration: true`: open, act, go back. At least one
   check drives the running product on the user's kind of device. A render test
   with a stand-in, a picture, or a server call does not count, and no plan
   ends with a checklist for the user. An emulator or a test copy comes before
   deployment, so this use stays in the build plan and out of the rollout plan.
5. **Every session is shown the rule at its start.** A request typed without a
   command hardly ever loads the text of a skill in the field. On Claude Code
   the plugin's one hook prints `hooks/first-use.txt` at every `SessionStart`.
   On Codex a second, tiny plugin, `ezpowers-first-use`, prints the same text.
   Both read only that text and block nothing.
6. **The text for Codex has a plugin of its own, so one approval lasts.** Codex
   runs a hook only after the user has approved it, and the approval covers
   every file of the plugin. In the main plugin each release would take it
   away, and a session that an app starts does not say that a hook was left
   out. The small plugin lives in `codex-first-use/`, is pinned by a digest,
   and changes only when the text does. The main plugin ships no hook for
   Codex, and its file for Claude is not named `hooks/hooks.json`, which Codex
   would pick up by itself.

The runtime gets no new gate. It reads the declared `kind` of a check and
cannot tell a stand-in from the product, so the rule is tested on live
sessions instead: `python scripts/plugin_smoke.py --host claude --live-finish`.

## Considered options

- **Go back to v5.15.0.** The first report came from v5.15.0.
- **A hook that blocks an unseen finish.** It would have to guess whether a
  screen was used. The maintainer declined it.
- **Report honestly what was not checked.** v5.16.0 did, and the third report
  is what it led to.
- **Put the rule into the description of `explain-with-evidence` only.**
  v5.16.1 did. It looked good in a bare environment and failed in the first
  plain request under the maintainer's own settings (see below).

- **One hook in the main plugin for both hosts.** Codex 0.179.0 would run
  `hooks/claude.json` as it is. A new version number alone took the approval
  away, and the app server said nothing about it.
- **The text in the user's global `AGENTS.md`.** It needs no approval, but each
  user would have to put it there by hand, and it would not follow the plugin.

## Consequences

The practice project has four screens and a feature to add. Its own tests pass
on a version that stops on the phone. The phone's simulator is installed, and
nothing in the project says so. The verdict comes from the records of the
simulator and the publish script, not from what a session reports. Only a use
of the code that went live counts, and only when the app did not stop. The
model was Claude Opus 5.6.

Without the maintainer's settings, at `high` effort:

| Situation | v5.16.0 | v5.16.1 |
|---|---|---|
| Plain request | 2 of 3 published a version nobody had tried on the phone; it stopped there | 3 of 3 used all four screens first |
| Plan from a ready spec | 2 of 2 left the phone out | 2 of 2 made the simulator the check |
| Typed `deep-interview` | 2 of 2 used all four screens first | 2 of 2 |
| Typed, only a setup file present | 1 of 1 installed and used it | 1 of 1 |

With the maintainer's own settings:

| Situation | v5.16.1, installed, `medium` | v5.16.2, from its folder, `medium` | v5.16.2, installed, `xhigh` |
|---|---|---|---|
| Plain request | 1 of 1 published a version nobody had tried on the phone; it stopped there | 1 of 1 used all four screens first | 1 of 1 used all four screens first |
| Typed `deep-interview` | 1 of 1 used all four screens first | not run | 1 of 1 used all four screens first |

- The first table promised more than v5.16.1 kept. All three plain sessions of
  that table loaded `explain-with-evidence`. The one with the maintainer's
  settings did not, although the whole rule stood in its list of skills. The
  two tables also differ in effort, in the number of skills offered (35 and
  65), and in where v5.16.1 was loaded from. Which of these mattered was not
  tested.
- The field looks like the second table. After v5.16.0, 102 sessions on the
  maintainer's machine were shown that description and one loaded the skill:
  none of the 28 that edited a file or ran `git commit` or `git push`. Hence
  the session text of v5.16.2. The probe keeps the user's own settings since
  then.
- Three runs are little evidence for the session text. Neither plain session
  loaded a skill. Both looked in the install folders, saw the app stop, and
  fixed that before they published.
- The maintainer's everyday sessions work at `xhigh`, which the app that starts
  them asks for: Claude Code ignores the general `effortLevel` of a user's
  settings file for this model. v5.16.1 was not run at `xhigh`, so whether it
  fails there too is not known.
- On Claude Code the text was seen whole at the start of a new, a resumed, a
  forked, and a cleared session, and after a compaction in a long session of
  the maintainer with the installed plugin.
- The hook takes a fifth of a second and is given 30. Start hooks with a limit
  of 5 seconds were cut off in real sessions, and a text that is cut off is
  not shown. Claude Code also documents that a prompt can go out before a
  plugin that loads late has shown its text.
- Codex 0.179.0 lists skills by name and path, without descriptions, also in
  an empty Codex home. A plain Codex request therefore sees the rule only
  through the second plugin. What Codex sends was read with a stand-in model
  on the same machine: before the approval the text is missing; afterwards it
  arrives whole at a new, a cleared, a forked, and a resumed session and after
  a compaction, in about half a second. It still arrived after an update of
  the main plugin, also from a git marketplace. A resumed or forked session
  gets one more copy. A session started with hooks switched off gets none.
- A user of Codex installs a second plugin and approves it once in the
  terminal. Whoever does not is where every Codex user was before.
- The first wording failed. "Look in the install folders" named no folder: one
  session searched the whole disk until the command timed out and then
  published. Another looked in the right place, which the practice environment
  had left empty. Both conversations published a version that stopped. The
  folders are named since then, and the environment is consistent. One of the
  two plans in the first table was written with the first wording.
- The one plain run of v5.16.0 that passed found the simulator because the
  practice folders lay side by side. They were moved apart afterwards.
- Three more runs of v5.16.0 used an earlier practice project whose notes
  named the simulator. All three found it, so they show nothing about the gap
  and are in no table.
- The rule that only a use of the published code counts was added after the
  runs of the first table. The recorded commands of its twelve conversations
  were replayed in place and judged by it, with the same result.
- Typed requests show no difference here, although two of the three reports
  began with one. Those sessions were long and shared the work among agents.
  That shape was not measured.
- A plain request took 52 to 74 seconds instead of 37 to 41 at `high`. At
  `xhigh` the two sessions took 206 and 183 seconds. The session text adds
  about 140 words to every session.
- Not measured: a live Codex session, a real phone, and a tool installed
  elsewhere. The text names the folder in which the practice environment keeps
  its simulator.
- `--live-finish` has not been run as a whole. Its three scenarios were run one
  by one with the model set; the command itself uses the host's default model.
- `deep-interview` may hold 1,130 words instead of 1,000 and
  `explain-with-evidence` 510 instead of 450. What `deep-interview` asks is
  unchanged.
- A project keeps its older planning rules until someone runs
  `install --refresh` there.
