# 0019. One message to start, one look to finish

- Status: accepted; decisions 2 and 3 are amended by
  [ADR 0021](0021-the-user-is-never-the-first-to-use-it.md), decision 1 by
  [ADR 0022](0022-a-screen-is-shown-before-it-is-built.md)
- Date: 2026-12-23

## Context

The maintainer asked for a harness that leads a request to the wanted result
quickly, without unneeded steps, and that improves by itself without adding
to what the user has to keep in mind. Local session logs of both hosts were
measured first:

- An interview stopped the work a median of six times, and a median of 21
  minutes passed before the first edit (37 interviews).
- When a recommendation was marked, 258 of 370 answers took it. The closing
  choice to proceed, correct, or finish got a plain yes in 62 of 77 cases.
  Ten answers changed the direction, so the content of the question mattered
  and the ceremony did not.
- Work was reported as finished after passing tests while the thing the user
  opened did not work. This was the most frequent repeated complaint.
- Specs held a median of about 33 criteria. One session spent 76 minutes on
  checks whose results were already known.
- The same corrections were given again in later sessions. A global hook ran
  28,102 times and cost 4.9 hours without an effect, and nobody noticed until
  the logs were read by hand.

## Decision

1. **One message starts the work.** `deep-interview` shows what was
   understood, what finished looks like, what was settled for the user or
   stays as it is, and at most four decisions that are the user's. The answer
   starts the work without a second confirmation; in Plan Mode it continues
   planning only. The questions go first to what only the user can say,
   however clear the recommendation is: what a phrase or a model means, which
   troubles to solve, how far the change may reach (limits in files and
   earlier decisions included), where a side effect such as difficulty or time
   should end up, and where the result goes. A fork of the host's own design
   comes last. What does not fit in four, and what the host settled, is shown
   as "this (or that)", so that one word turns it around. A second round
   follows only when an answer opened a new fork that changes the result. When
   the user says they are leaving, the work does not wait: the message states
   what was taken for them, and earlier decisions are kept. A document, plan,
   or mockup that the request puts before the build is shown once before
   anything is built on it.
2. **Finished work is seen.** The host opens what the user will open, performs
   the action, and reports four lines: checked, did, saw, not checked. Passing
   tests alone are reported as "not seen yet". The rule also stands in the
   description of `explain-with-evidence`, which a host shows in every
   session: in a month of 1,188 sessions the model had loaded that skill by
   itself three times, so a rule in its body alone would rarely be read.
3. **Checks have a budget.** Covering tests while editing, the full suite once
   at the end, no rerun when no input changed, and no reviewer repeating the
   author's suite. A check that a project requires still runs. The budget
   stands in the skills only: in a small trial the model ran the full suite
   at most once without it, so no always-shown line was spent on it.
4. **The strict path is requested.** `spec`, `prepare-execute`, and `execute`
   serve a feature that must be certified. A spec holds about twelve
   observable criteria; more means two features. The validator does not count
   them.
5. **`wrap-up` closes the session and learns.** It keeps up to three
   corrections in the host's own memory. At most once a week
   `scripts/session-review.py` reads the local session logs and the skill
   makes at most one offer, which is applied only after a yes. The answers and
   the weekly numbers are kept, so a declined idea is not offered again and an
   accepted change whose number did not improve is offered once for taking
   back. A correction that had to be repeated is saved like the others and
   comes first when an offer is due: a line in an instructions file reaches
   more sessions than a memory entry.
6. **A rule is written once.** The pinned-commit reuse rule lives in the plan
   and verification contracts; `setup` and `prepare-execute` point to it.

`wrap-up` is plugin-only because it covers the sessions of every project on
the machine. It adds no verification, completion, or workflow authority.

## Considered options

- **Keep one question at a time and shorten it.** Fewer words, the same number
  of stops.
- **Decide everything and only tell the user.** In prototypes this removed
  properties of the product that the user would have noticed, without asking.
- **Learn without asking**, by a hook that writes rules when a session ends.
  Rejected: rules pile up unseen, and a wrong one is hard to trace.
- **Keep corrections in the local wiki.** Rejected: a host loads its own
  memory at the start of a session, and the wiki is searched only on request.
- **Count complaints or repeated checks from the logs.** Tried and dropped:
  neither could be counted reliably from text patterns.

## Consequences

- One message stops the user less often and brings up no fewer decisions than
  the interview it replaces. Eleven recorded requests held 36 decisions that
  the recorded interviewer had asked about. Both versions ran on all of them
  with a simulated user who gave the recorded answers, and two readers judged
  every run; a decision counts when both saw it asked or shown with another
  choice. v5.15.0 brought up 26 and stopped the user a median of three times.
  This version brought up 32 and stopped once, with a median of 1,518
  characters to read instead of 3,133. On the four requests that nobody had
  read while the text was being written, v5.15.0 brought up 3 of 7 and this
  version 6. Two decisions counted for v5.15.0 only: which technology to
  build with, which neither reader saw here, and one that one reader saw.
- The measurement has limits. Each version ran once per request, and a real
  user volunteers more than the simulated one, so an interview of many turns
  can still bring up more. The recommended choice differed from the recorded
  answer in 21 of the 36 decisions (17 with v5.15.0): "as recommended" is an
  answer to give after reading the choices.
- Four earlier wordings were dropped. Their questions went to forks of the
  host's own design, and they listed limits as untouched without another
  choice; the one that ran on all eleven requests brought up 21 of the 36.
- The rule that decided is the second one. The first asked that the recorded
  answer itself stand among the choices, and it was missed: 21 of 36 here, 14
  with v5.15.0. The maintainer then accepted another rule before the last
  runs: at least as many decisions as v5.15.0, with fewer stops.
- The parts of F15 and F18 that required exactly one question per turn and a
  closing choice are superseded. Their boundary stays: planning confirmation,
  silence, and preselection never authorize implementation, and hard-to-undo
  or outward actions are asked immediately before they happen.
- A caller that fixes its own confirmation choices keeps them.
- A host without a writable memory shows the corrections instead of saving
  them.
- The completion verdict, evidence, freshness, and hooks are unchanged.
