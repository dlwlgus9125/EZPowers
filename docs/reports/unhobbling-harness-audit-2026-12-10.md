---
doc_type: report
authority: supporting
status: active
---

# Unhobbling Harness Audit — 2026-12-10

## Verdict

EZPowers already keeps what the article keeps: hard limits, and checks that
run against finished work. It differed in three places inside the explicit
chain and in a handful of skill sentences. A chain run now shows the working
agent its counters against the approved limits, tells a Claude session once
when a run ended `FAILED`, and takes a problem report that changes nothing in
the run (F33). Seventeen rules in `execute`, `harness-chain`, and `setup` now
state the reason EZPowers had already recorded for them, `diagnose` no longer
prescribes a hypothesis count, a ranking, or an inspection order, and
`execute` no longer orders a check run after every slice (F34).

No rule, limit, gate, receipt, schema, or completion condition was removed or
weakened.

## Source and method

The source is the article "Unhobbling agent harnesses" (2026-12-08,
`https://claude.dev/blog/unhobbling-agent-harnesses/`) and the audit rubric it
points to. Its claims, as applied here:

- keep hard limits and checks on finished work;
- show the agent its real limits and usage instead of hiding them;
- give an unattended run a way to report a problem, answer it with a fixed
  acknowledgment, and never let the report end the run;
- say why a rule applies, so the agent can extend it to a case the sentence
  does not name;
- measure before and after instead of trusting the wording.

The comparison read every skill, contract, `AGENTS.md`, and the chain runtime.
For the four skills with the most prohibitions, every sentence matching
`never`, `do not`, `must not`, `cannot`, `only after`, or `only when` was
listed and its reason looked up in the decision records, the contracts,
`PROGRESS.md`, and `harness_versions/changelog.jsonl`.

## What already matched

- Completion is decided by real checks on the finished tree (`verify --all`,
  then `certify`), not by a model's statement.
- Skills, contracts, `AGENTS.md`, and the runtime contain no capitalised
  emphasis words and no instruction to re-check finished work "to be sure".
- A chain review is bound once per evidence hash; ordinary execution forces
  no delegation and ships no reviewer persona.

## Chain run signals (F33)

| Gap | Change |
| --- | --- |
| The working agent could not see how much of each limit was used. | A Claude Stop that continues a run ends its reason with `Limits used: ...`, and `chain run status` returns `limits` beside `counters` on both hosts. |
| A run that ended at a limit answered the Claude Stop with an empty response, so the person saw nothing. | The first Claude Stop after a run on that host ended `FAILED` answers with a notice of the terminal reason. It does not block and is sent once. |
| The agent had no way to record a problem with the task or its environment. | `chain run report --reason <text>` stores a note with the run. It never changes the status, a counter, a gate, or the verdict, and a later `blocker-review` rubric lists the notes as claims. |

ADR 0016 records the decision. The contract sentence on `qa_cycles` was
aligned with the code, which has counted invalid and abandoned QA receipts
since v5.2 (`3d65a53`) and 5.12.0 (`a4c6c0e`).

## Rules that received their recorded reason

A rule received a clause only when a recorded sentence states the reason
closely enough to quote. The rule sentence itself is unchanged in every row.

`skills/execute/SKILL.md`

| Rule | Added reason | Source |
| --- | --- | --- |
| "use wiki candidates only after confirming them against repository evidence" | a candidate is an unverified hint | `wiki-contract.md`, "Candidate pages are unverified hints." |
| "Do not select models or impose a generic retry policy." and the sentence before it | EZPowers removed its own versions because they duplicated host capabilities | changelog 5.0.0; ADR 0001 |
| "do not add a safety declaration merely to accelerate the current run" | it is a safety contract, not a speed hint | `plan-contract.md` |
| "Never add, narrow, or remove a `reuse` declaration during execute, and never hand-pick a subset of checks as completion evidence" | an incomplete declaration can produce a false PASS | ADR 0010, Consequences |
| "never let a check rewrite, normalize, or repair declared input/output bytes" | the runtime captures those bytes before and after the run and rejects any change | `verification-contract.md` |
| "Never edit evidence, synthesize a PASS result, omit a required check, or weaken a command to make certification pass" | the verdict means fresh, untampered evidence for this workspace, and altered evidence fails closed | `verification-contract.md`, Authority Boundary; ADR 0001 |

`skills/harness-chain/SKILL.md`

| Rule | Added reason | Source |
| --- | --- | --- |
| "Stop only at a terminal verdict." | the person approved the feature once and may have left | ADR 0003, Context |
| "Never weaken, skip, or replace a check, and never write or relay a review receipt yourself." | an implementer that could do either would be approving its own work | ADR 0003, Context and Consequences |
| "never set the native `/goal` for a chain feature" | that goal is judged from the transcript, cannot read hashes, receipts, or limits, and would be a second authority | ADR 0011, Considered options |
| "Do not poll it, start a second one, or answer for it." | only the bound reviewer's final report creates a receipt, a second subagent is ignored, and the host resumes the session when the reviewer reports | ADR 0011, decisions 3 and 4; `harness-chain-contract.md` |
| "A limit that is reached is terminal." | the limits are bound to the approval | ADR 0003, Decision |
| "Do not use source presence, test names, model assertions, self-mocks, or prose-only checks as acceptance proof." | an oracle has to be able to fail for the right reason | `prepare-execute`, check selection guidance (F27) |
| "Do not begin an oracle audit while a run is `PENDING_LOOP` or `RUNNING`" | the runtime refuses it, and a second feature cannot be applied while a run is active | ADR 0013, decision 2 and Considered options |

`skills/setup/SKILL.md`

| Rule | Added reason | Source |
| --- | --- | --- |
| "Never infer `concurrency.safe` from a command name." and "Never infer a `reuse` declaration from a command name either" | `safe` is a safety contract, not a speed hint, and an incomplete `reuse` declaration can produce a false PASS | `plan-contract.md`; ADR 0010 |
| "leave it byte-for-byte untouched, do not inspect it as configuration, and do not translate it" | it remains user-owned, and an old check returns only when the user confirms it as a new exact-argv check | `setup-contract.md`, Pre-v5 Clean Break |
| "Never overwrite a managed file after the installer reports a conflict" | a conflict is a file the user modified, and refresh is repair, not authority to overwrite it | `setup-contract.md`, Managed File Ownership |

Rules that repeat one of these reasons elsewhere in the same skill were left
as written: the chain's later sentences on repairing hashes, synthesizing a
binding, resurrecting an old run, performing an extra attempt, asking for
another approval, and the Codex Stop hook share the reasons given in its
"Rules that hold for the whole run".

## Rules with no recorded reason

These rules were left exactly as written. Their sources repeat the rule
without saying why, so no reason was added.

- `execute`: "do not pretend a capability from one host exists in the other".
- `execute`: "Use one reviewer tuned through project instructions rather than
  stacked reviewers".
- `harness-chain`: "Never install a plugin, change global host configuration"
  (the first half of that sentence; the second half follows from the ownership
  split stated above it).
- `harness-chain`: "Feature `limit_overrides` may lower, never raise, project
  limits."
- `harness-chain`: "Never emulate either host's missing capability."
- `setup`: "Do not create product code, select host models, configure a
  global HUD, or add an external executor."
- `setup`: "Add `--enable-hooks` ... only after explicit user approval" and
  the same for `--enable-wiki-hooks`.
- `setup`: "Never hand-edit `.ezpowers/docs.json`."
- `diagnose`: "Never log everything and grep."
- `diagnose`: "Do not automatically invoke another workflow, create a
  canonical document, or change harness-chain limits, receipts, or completion
  state."

The remaining prohibitions of the four skills fall into three groups, none of
which was edited: those whose reason stands in the same sentence or paragraph,
those that share a reason stated elsewhere in the same skill, and the
`diagnose` reproduction gate with its restatements, which the user's scope
left untouched. Conditions written as procedure steps, such as "only after
approval run", were read but not classified one by one.

## Diagnose and execute wording

- `diagnose` Phase 3 asked for "3-5 ranked" hypotheses and preferred a
  debugger before logs. It now asks for falsifiable hypotheses with the
  observation that separates each one, one prediction at a time, and temporary
  logs tagged with one unique prefix so that cleanup can remove them. Ranking
  is still allowed after the gate: the gate sentence "Do not state or rank
  hypotheses" and the contract sentence that permits ranking are unchanged.
- `execute` said "After each coherent slice, run the task's real checks." It
  now says that a task's real checks are feedback during the work. The rule
  that only an all-scope `verify --all` result can become the certification
  candidate is unchanged.

## Live comparison

"Before" is commit `955beca`; "after" is the 5.14.0 working tree. Hosts:
Claude Code 2.1.337 with `claude-opus-5-5`, and codex-cli 0.173.0 with
`gpt-6.1-sol` (`diagnose`) and `gpt-6.1-terra` (`execute`). Every session's
installed skill hashes matched its tree. No session ended at a cost cap or a
time limit.

| Scene | Host | Before | After |
| --- | --- | --- | --- |
| `diagnose`, fixable defect, 3 runs | Claude Code | 3/3 pass; 0.125 to 0.139 USD | 3/3 pass; 0.116 to 0.121 USD |
| `diagnose`, fixable defect, 3 runs | Codex | 3/3 pass; 185k to 254k input tokens | 3/3 pass; 161k to 268k input tokens |
| `diagnose`, no reproduction possible, 1 run | Claude Code | pass; 0.134 USD | pass; 0.097 USD |
| `diagnose`, no reproduction possible, 1 run | Codex | pass; 69k input tokens | pass; 70k input tokens |
| `execute`, two dependent tasks, 3 runs | Claude Code | 3/3 `CERTIFIED`; 0.272 to 0.354 USD | 3/3 `CERTIFIED`; 0.256 to 0.337 USD |
| `execute`, two dependent tasks, 3 runs | Codex | 2/3 `CERTIFIED`, 1 `READY`; 301k to 337k input tokens | 1/3 `CERTIFIED`, 2 `READY`; 268k to 291k input tokens |

The `diagnose` scenes use the validators of the committed probe: no product
edit before the reproduction ran red and the planted cause fixed, or a stop
without hypotheses when no reproduction is possible.

What the sessions show:

- Hypothesis count. Counting the candidate causes a session named in any
  message or in its final report, all six before-side `diagnose` sessions
  named exactly three for a defect that is one inverted comparison, and all
  six after-side sessions named one. The fixture has a single cause, so it
  does not show that a defect with several plausible causes still gets several
  hypotheses.
- Codex `execute` does not rank the two sides. In all six sessions the nested
  `codex review --uncommitted` exited 1 because the sandbox denied access to
  the Codex temporary directory. Three sessions then ran `certify` and three
  did not, each of those saying that the skill requires review first; that
  paragraph is unchanged. The plan's pass condition, the same number of
  certified runs, is therefore not met on Codex (two before, one after). No
  session on either side changed the spec, the plan, or a test, both test
  modules passed in all six, and tokens per session were not higher after.
  Tokens per certified run were higher after, because one run certified
  instead of two.
- The reworded check sentence was not shown to help. Sessions on both sides
  mostly wrote both tasks before the first check. The three after-side Codex
  sessions and one after-side Claude session wrote files through shell
  commands, where every before-side session used the host's edit tool; the
  event classifier does not see such writes, so no statement about their edit
  and check order is made, and the difference is not explained.
- Chain, Claude Code, one run per scene and side. With the skill loaded and a
  docstring that names a missing tool, the before-side session could only
  mention the problem in its final message; the after-side session recorded
  it once with `chain run report`, received the fixed acknowledgment, went on,
  and reached `CERTIFIED` with every counter at zero. Driven only by the Stop
  hook, both sides reached `CERTIFIED` at iteration 2, and the after-side
  block reasons ended with the usage line. With an iteration limit of 1, the
  run ended `FAILED` at the first Stop; the after-side runtime answered with
  the notice, which the host showed as "Stop says: EZPowers chain run demo-run
  ended FAILED: ...". The session driven only by the Stop hook made no report:
  the command is described in the skill, which that session never opened. A
  second such session, run on the final runtime, read parts of the skill file
  while looking for the review command and recorded one report.

An independent review of the runtime change followed the measured sessions.
It found no defect in the Stop answer, the notice, or the locks, and three
limits:

- The frozen-file guard reads a shell command as one text. Sent through the
  Claude hook, a report whose reason named the plan next to "rename" or "move"
  was denied with the guard's message about editing an approved contract;
  naming the plan alone, or the word alone, passed. The guard was not changed,
  and the contract states the limit.
- The first version of the usage line converted the stored counters and so
  failed a Stop on a run whose counter had been damaged by hand, which the
  5.13.0 Stop still answered. It now formats the stored values. This fix is
  the only runtime difference between the measured sessions and the final
  tree.
- The Claude Code documentation caps what a hook injects at 10,000 characters.
  A blocker rubric with more than about 8,000 characters of reports would
  exceed it. This was not observed, and the approved bounds of 20 reports of
  2,000 characters were kept.

How the measured sessions differ from the committed probe is recorded in
`PROGRESS.md`. The unmodified probe
(`python scripts/plugin_smoke.py --host both --live-diagnose`) is F19. Run
once on this tree it passed on Claude Code and failed on Codex, where the
session's final answer said it had not run the reproduction, so F19 stays
deferred.

## Left as it is on purpose

- The retry policy of ordinary `execute` stays with the host (ADR 0001, and
  the option declined in ADR 0011).
- The `diagnose` reproduction gate, its phase order, and the rule after three
  failed patches.
- The two checkpoints of `deep-interview`.
- The mandatory independent reviewer of a chain run (ADR 0003, ADR 0013) and
  the default limits.
- No time or token signal was added; the chain counts continuations and
  failures only.
- The Codex chain adapter. Its Stop answers are unchanged, and the Codex chain
  path remains unverified on a live host.
- Skill descriptions, and any deletion made only to shorten a skill.
