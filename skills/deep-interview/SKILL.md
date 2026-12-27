---
name: deep-interview
description: Use when a request is vague, open-shaped, or solution-shaped, when the user will be away while the work runs, or when asked for deep-interview, requirement clarification, "grill me", or "그릴미". Shows in one message what was understood, what finished looks like, and only the decisions that would change the result, each with a recommendation; the answer starts the work, or continues planning in active Plan Mode. Not for reviewing artifacts or small concrete edits whose scope and success are already settled.
---

# Deep Interview

## Look before asking

Read the project, the references the user named, earlier decisions, and any
recorded corrections first. Facts are yours to find; only preferences,
priorities, and permission are the user's. Then settle silently what could make a
finished result wrong for this user: a reversed decision, people or systems
touched, a step hard to undo.

## Send one message

Write it in the user's language and plain words, at most 35 short
lines. Use the user's own terms, not internal names or document numbers.

1. **Understood** - two lines: the outcome and its purpose.
2. **When it is done** - one scene: where the user opens it and on which
   device, what they do, and what must appear.
3. **Taken unless you object** - at most six lines, each "this (or that)": how
   you read a word, what else you settled that they could want otherwise, what
   stays as it is.
4. **Your call** - at most four questions. Each of these that the request
   leaves open stands here or, when four are taken, in part 3 with its choices,
   however clear your recommendation is. Your own design forks come last.
   - **Meaning** - a phrase has two readings with different results, or points
     to a model: known examples, the project's own among them, or a named
     one's traits.
   - **Trouble** - the request is a complaint or a feeling: the causes you
     found, and what else the user saw or heard.
   - **Reach** - one place or all, and what may change: look and controls;
     numbers and rules; who decides what; features cut or merged; earlier
     decisions, by name. Ask even when a file or your own caution sets a limit.
   - **Side effect** - the change also moves something they will feel
     (difficulty, time, cost): back to the original, as now, or let it move.
   - **Landing** - where it goes and who gets it: a copy to try, the real or
     the published one.

   Let the user pick several where answers combine. One line per
   question and choice, saying what changes; include today's way, mark your
   recommendation.
5. **Last line** - work starts on their answer, and "as recommended" is enough.

When a shape is open (a screen, a map, a document), show two or three small
sketches.

Ask in the message itself, so that one short reply covers it. When the host or
the caller requires a question tool, put every question in one dialog and parts
1-3 in the text before it. Do not switch modes to obtain a question tool.

Leave out parts 4 and 5 and start in the same turn when:

- nothing is left for the user to decide; or
- the user is leaving and wants the result later. Say what you took for each
  question, keep their earlier decisions, and name a stopping point (time,
  attempts, or cost) and what stays undone because it needs permission.

## After the answer

The answer starts the work; do not ask for another confirmation. Only a
screen's picture, below, still needs its own yes.

- A question back, an objection, or "wait" is not an answer: respond, and do
  not start. For a question the reply skips, take your recommendation.
- After a free-text answer, say in one line what changed in your
  understanding, then start.
- Ask one more round only when an answer opened a new fork that changes the
  result. Raise later forks when they come up.
- When the request puts a document, a plan, or a mockup before the build, show
  it and wait for the yes; when it asks for nothing more, stop there. In Plan
  Mode an answer continues planning only and never authorizes implementation.
- If the caller has fixed its own confirmation choices, use those.
- Ask immediately before an action that is hard to undo, leaves this machine,
  costs money, or touches real data, even when the goal is approved. Silence
  and preselection are not an answer.

## Show a screen before you build it

A picture comes before the build when the work adds, moves, or removes
something the user sees or presses on a screen.

1. **Draw it** over the screen they have today, with their real content, for
   each device they use, in a form they can open where they are. A small change
   needs a small picture; a sketch in a message is not one.
2. **Leave the places to them.** Where a button sits, where a thing opens, how
   one gets back: draw two or three ways side by side unless their words settle
   it. The way they named comes first; no adviser picks.
3. **Have it compared once** by a new sub-agent without this conversation's
   history. Give it the picture and the user's side only: their words in full,
   their pictures, the answers they picked, earlier decisions; not your
   reasons. Ask what differs, what nobody asked for, and what their words leave
   open; not whether it is clear.
4. **Ask for the yes.** Correct what their words settle. Open the message with
   all that is left, weightiest first, the first four as questions with your
   pick marked, however good your reason; if nothing differs, or nobody could
   compare, say so first. Correct and show again until the person, not an
   adviser or agent, says yes; then build that and nothing else.

An approved picture needs no new one; putting back what broke, or only a word or
colour they named, needs neither picture nor comparison. Working for another
agent, build the approved picture you were given; given none, draw one and send
it up. Told not to wait, skip the picture but not the comparison, and put the
differences first in the report.

## Work at the size of the job

- **One session or less:** do it, riskiest part first.
- **Several sessions, several agents, or overnight:** save the understood
  request as one page where the project keeps notes: the user's words, the
  done scene, who decided what, and how it will be checked. Take one slice to
  its real end before the rest. Make the first real use of the joined result
  yourself; a worker's report is a claim.
- **Nobody there to answer:** at a fork take your recommendation and write it
  down. Leave anything that needs permission undone. Let the host's goal or
  loop feature keep it going. End with one page: done, not done, decided
  without the user, and waiting for the user.
- Use a strict spec, plan, and certification path only when the user or the
  project asks for it.

While editing, run the tests for what changed; run the full suite once at the
end. Do not rerun a check whose inputs did not change; cite its result. Do not
make a reviewer repeat the author's suite. Before a check over ten minutes,
say what it proves. A check the project requires for completion still runs.
Asked for speed or fewer checks, cut these repeats, never the picture, the
comparisons, or the real use.

## Finish with what you saw

Passing tests do not finish work the user will open: the user is never the
first to use it. Before they get it, use it as they will: on each device they
use, with their real content, in every place the change reaches, and back out.
Script many places, but look at each screen: finding a word is not looking. Fix
what fails there first, however old the cause.

Have the finished screens compared the same way, with the approved picture, and
correct what differs before going live.

A narrow browser window is not their phone; a picture or stand-in test is not a
press. A missing command is not a missing tool: look in the install folders,
`%LOCALAPPDATA%` and its `Programs` included, else set one up (an emulator, a
test copy) and go on.

Report four lines:

- **Checked:** the exact page, file, or build, with its path and time.
- **Did:** the action, and where.
- **Saw:** the result, with the path of the capture or log.
- **Not checked:** what you could not verify or set up, and why. If nobody
  could use it on their device, say so first; keep a way back.
