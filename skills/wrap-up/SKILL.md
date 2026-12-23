---
name: wrap-up
description: Use when the user ends a working session, for example "세션 마무리해줘", "오늘은 여기까지", "wrap up", or "let's stop here". Closes what this session opened, writes down what is left, keeps up to three of the user's corrections, and at most once a week offers one measured improvement that is applied only after a yes. Not for finishing one task while the session goes on.
---

# Wrap Up

Leave the work so that the next session starts quickly and repeats no mistake.
Do all of it in one turn.

## Close

- Stop only what this session started: servers, background commands, watchers,
  temporary files. Name anything that keeps running.
- Look at the Git state and say what is uncommitted or unpushed. Commit, push,
  deploy, or delete only when the user already asked for it.
- When work remains, write down what is done, what comes next, and what the
  user still has to decide, where the project keeps its progress notes.
  Without such a place, end the message with a prompt that starts the next
  session.

## Keep the corrections

Go back over the session for the points where the user corrected the result or
the way of working. Keep at most three that will matter again.

- Save each one in the host's own memory as three short lines: **Instead of**,
  **Do**, **Why**. The reason is the one the user gave, or "not given".
- Update the entry that already covers the point; do not add a second one.
- A correction that had to be repeated, or that holds for every project, needs
  a stronger place. Save it all the same, marked "needs a stronger place"; it
  is the first offer below when a review is due.
- Never save secrets, personal data, or pieces of the conversation.
- Nothing worth keeping is a normal result.

When the host gives you no memory to write, show the lines in the last
message.

## Once a week, one offer

Run `python <plugin-root>/scripts/session-review.py report`; the plugin root is
two folders above this one. It reads the hosts' local session logs, sends
nothing, and prints the week's numbers with the names behind them. When it
answers `"due": false`, skip this section without a word; when it fails, say
so in one line and skip it.

Otherwise make at most one offer, the first that fits:

1. a correction marked "needs a stronger place": a line in the project's or
   the user's instructions file, or a check;
2. taking back the last accepted change, only when `last_change.result` is
   `worse` or `about the same`;
3. the number with the most avoidable cost: a hook that costs time without a
   visible effect, a check that is slow or runs too often, or questions the
   user only agreed to.

Look at the cause first: open the hook, the check, or the rule.
Skip anything listed in `declined`. Nothing worth offering is a normal result.

Give the number, the exact change and its file, what gets better, and how to
undo it, and end with one yes-or-no question. Change nothing before a yes, and
never the files of an installed plugin. Apply it or leave it, and record the
answer either way:

`python <plugin-root>/scripts/session-review.py record --answer yes --metric check_hours --change "one line"`

Leave out `--metric` when no number shows the change; add `--takes-back` when
the offer was to undo one.

## Last message

A few short lines in the user's language, without the empty ones: what is
done, what is left, what was kept, and the offer.
