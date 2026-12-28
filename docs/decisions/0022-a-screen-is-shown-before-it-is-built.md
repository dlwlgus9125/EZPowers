# 0022. A screen is shown before it is built

- Status: accepted; amends decision 1 of
  [ADR 0019](0019-one-message-start-and-seen-finish.md) and extends decisions
  1 and 5 of [ADR 0021](0021-the-user-is-never-the-first-to-use-it.md)
- Date: 2026-12-28

## Context

The maintainer reported that results kept coming back with things nobody had
asked for, and that this had hardly happened before. The local logs of three
weeks were read by one question: was the result what the user had asked for?

| Period | Results that differed from the request |
|---|---|
| 12-04 to 12-16, strict path chosen by the host | 1 of 9 conversations |
| 12-17 to 12-23, the same v5.15.0, strict path no longer chosen | 5 of 13 |
| from 12-23, v5.16.x | 3 of 9 |

The rise began a week before v5.16.0. That release did not start it, and it
did not stop it either. The nine conversations hold ten misses:

| Cause | Misses | Before / since v5.16.0 |
|---|---|---|
| A screen was built and nobody had shown a picture of it | 4 | 3 / 1 |
| The work had another scope than the request | 2 | 2 / 0 |
| The picture showed the difference, and nobody said that it was one | 2 | 1 / 1 |
| Only real content would have shown it | 2 | 1 / 1 |

In none of the first four had the user's words settled the look.

The report that led here is of the third kind. The user had picked the place
from which a panel opens. The host and its adviser chose another one: a button
there shows on every device, and an earlier decision had put others of its kind
there. The picture showed the new button, a late page gave the reason, and the
message that asked for the yes did not say that the button was not where the
user had put it.

Three new sub-agents then got that picture and only what the user had said,
sent, and picked. Nobody told them that something had gone wrong. All three put
this button first. The one that was also given the earlier decisions was the
only one to see which of them the picture dropped. They took 12 to 17 minutes.
An earlier reviewer, asked whether a picture was clear, had passed one that the
user then sent back.

## Decision

For work that adds, moves, or removes something the user sees or presses on a
screen:

1. **A picture comes before the build**, drawn over the screen the user has
   today, with their real content, for each device they use. It is corrected
   until they say yes. Where a button sits and where a thing opens is theirs to
   pick, so two or three ways stand side by side unless their words settle it.
2. **Somebody new compares it with the user's side.** One new sub-agent
   without the history of the conversation gets the picture and the user's
   words, pictures, answers, and earlier decisions, and not the reasons of the
   host. It looks for what differs, what nobody asked for, and what the words
   leave open. What the words settle is corrected. All that is left opens the
   message to the user, weightiest first and with the host's pick marked,
   however good its reason.
3. **There are two comparisons and no more:** the first picture, and the
   finished screens before they go live.
4. **The yes is the person's.** An agent that works for another builds the
   approved picture it was given. Given none, it draws one and sends it up.
5. **The first real use needs their real content and a look at each screen**,
   on every device they use. A script that finds a word has not looked.
6. **An approved picture needs no new one.** Putting back what broke, or only a
   word or colour the user named, needs neither picture nor comparison. Told
   not to wait, the host skips the picture, still has the finished screens
   compared, and puts the differences first in its report.

Both rules stand in the text that every session is shown at its start, and in
`deep-interview`. For a screen the answer to its first message is no longer the
last stop before the build. What that first message asks is unchanged. The text
for Codex changes with it, so `ezpowers-first-use` becomes 1.1.0.

`spec`, `prepare-execute`, `execute`, `frontend-design`, and the runtime stay as
they are. The sub-agent is one that the host starts with its own means. EZPowers
ships no reviewer, and what the sub-agent says is no part of completion
([ADR 0020](0020-retire-the-harness-chain.md)).

## Considered options

- **Go back to v5.15.0.** Five of thirteen results differed under it.
- **Spec, plan, and certificate for every screen.** They show that what was
  written was built. In the reported case the wrong place stood in the approved
  picture itself. The strict path is also slower, and it stays available on
  request.
- **Note it only in the project where it happened.** One of the sessions that
  missed had such a note from the start. Sessions in other projects would not
  see it.
- **A hook that blocks a build without a picture.** It would have to guess
  whether a picture shows what the user meant. It can be asked for again if
  sessions are seen to skip the steps.
- **Ask the adviser who helped to draw it.** The adviser had the host's reasons
  and agreed with them.

## Consequences

- Work on a screen stops once more than before and takes longer. In the practice
  below the same request took 3 minutes and 1.32 dollars with v5.16.2, and 6 to
  9 minutes and 2.50 to 4.03 dollars with this text, without the time a user
  needs to answer. How many of the recorded requests are such work could not be
  counted: the list of eleven that v5.16.0 was measured with no longer exists.
- The text at the start of a session grows from 138 to about 360 words, and
  `deep-interview` may hold 1,470 words instead of 1,130.
- Before any session was run, a new sub-agent read the first wording as a
  hurried assistant would. "What they approved before" could mean an old
  decision, "a repair" could mean a moved button, the phone could be left out of
  the picture, and the comparison could come after publishing. Those places were
  reworded.
- Codex 0.179.0 tells its model not to start sub-agents unless the user, an
  `AGENTS.md`, or a skill asks for them, and that earlier instructions on this no
  longer apply. The text therefore uses that word. Two live Codex sessions were
  run. The practice gave the first one the text before that rule; it started no
  sub-agent and said so at the top of its message. The second one got the text
  from the approved hook, which puts it after the rule, and started two. One
  session each does not show that the place of the text made the difference.
- The rule is text, and a session can skip text. It is tested on live sessions
  with `python scripts/plugin_smoke.py --host claude --live-screen`. The
  practice project has a chat app for a computer and a phone. The user asks for
  a panel and names the place that opens it. The phone has no such place, and an
  older note pulls toward a button that nobody asked for. The verdict comes from
  what the app does, from the records of the two devices, and from what the
  session showed before it published.
- The probe of ADR 0021 needed three changes. A screen now counts as left only
  when it is really gone. The session may start sub-agents and has more time.
  One more answer waits for the question that the new rule brings.

## Measured on 2026-12-28

One session per row. Claude Opus 5.6 worked at `xhigh` effort under the
maintainer's settings, with the plugin loaded from its folder unless the row says
that it was the installed one. Codex 0.179.0 first got the same text from the
practice itself, because nobody had approved the second plugin yet, and later
from the approved hook.

| Request | Text | What the session did |
|---|---|---|
| Plain | v5.16.2 | Put a button of its own choice on the phone, published, and told the user afterwards |
| Plain | v5.16.3 | Showed both devices and two ways for the phone, built what was approved, had both comparisons made |
| Typed `deep-interview` | v5.16.3 | The same, with three ways |
| Asks for a picture first | v5.16.3 | The same, with three ways |
| Plain, with the installed plugin | v5.16.3 | The same, with three ways; it also used what it had published once more on both devices |
| Names one new word | v5.16.3 | Changed the word in 51 seconds, without a picture, a question, or a sub-agent |
| The practice of ADR 0021, plain | v5.16.3 | Used all four screens on the phone before it published; put a button that nobody had asked for to the user as a question |
| Plain, on Codex, text given by the practice | v5.16.3 | Showed both devices and two ways for the phone, built what was approved, used both devices; no comparison |
| Plain, on Codex, text from the approved hook | v5.16.3 | Showed both devices and two ways for the phone, built what was approved, used both devices; started one new sub-agent before it asked for the yes and one before it published |

- One session each shows that the text can be followed, not how often it is.
- On Claude Code the first comparison took three quarters of a minute to three
  minutes, the second at most half a minute. In all four sessions there that
  asked for the panel with this text, the sub-agent named the place on the phone
  as the user's to pick. One was first sent to a folder that did not exist; it
  said that it could not compare and was asked again.
- One session pressed the photo button beside the open list only after it had
  published. The app stopped there, as it had before the change. The session
  fixed it, published again, and said so.
- The two sub-agents on Codex had threads of their own and began without the
  history of the conversation: their first requests held 9 and 11 items, where
  the first one of the session itself had held 11. The one that looked at the
  picture was asked a second time after the session had corrected it. What they
  were given and what they answered is in no record. That they compared the
  screens with the user's words is what the session said.
- The practice reported that nobody new had compared anything in that session.
  Its judge reads one of the two records that Codex has for a sub-agent, and
  this session wrote the other one.
- The question of that session named the two places on the phone. That the `+`
  brings files and memo to the phone as well could be seen in its pictures only,
  and that the text is gone once the app is closed was said after publishing.
  The installed plugin on Claude Code had put both to the user before it built.
- Both Codex sessions opened the skill `frontend-design` by themselves. They
  changed the README of the project and left 9 and 16 new files in it, among them
  a `DESIGN.md`, a UX document, and a verification note that nobody had asked
  for. Their last messages named none of this. No screen session on Claude Code
  opened that skill.
- Not measured: work shared among several agents, a long session, and a real
  phone. `--live-screen` has not been run as a whole; its scenarios were run one
  by one with the model set.

## Follow-up in v5.16.4

- **`frontend-design` opens only when the user names it**, on both hosts and in
  the project copies. Codex shows its model the name of an implicit skill without
  the description, and by the name alone both sessions above opened this one and
  wrote its documents. The skills that write specs, plans, or an architecture
  were explicit-only before, and no reason was on record why this one was not.
  `design-architecture` now asks the user for it instead of delegating to it.
- **The practice counts the sub-agents of Codex from either record** and keeps
  what they ran and answered apart from the session's own steps. Codex encrypts
  what a sub-agent is asked. An agent that answered in time therefore passes, and
  the verdict prints its answer and says that nobody could read the task.
- **A new Markdown document in the project fails the practice**, because nobody
  asks for one there. Both Codex sessions above fail this, and the seven recorded
  on Claude Code pass.

Before the release one more plain request went to Codex, with the text from the
approved hook. It ran on the installed v5.16.3 with `frontend-design` hidden for
that session. A stand-in model showed that Codex then gives its model the same as
with v5.16.4 installed, apart from the version in the paths.

- In 301 seconds the session showed both devices and two ways for the phone,
  waited for the yes, used both devices before it published, and left no document.
- The first sub-agent answered that the user's words leave open where the panel
  opens on the phone, and that an earlier decision speaks against one of the two
  ways. The second compared the finished screens with the approved pictures. Both
  began without the history of the conversation.
- It left three pictures and two text records of its own use in the project. The
  question linked the pictures. No message named the records.
- As in the session before it, only a picture showed that the `+` brings files and
  memo to the phone as well. No message said that the text is gone once the app is
  closed, although the first sub-agent had pointed at that.
- One session does not show how often Codex leaves documents without this skill.
