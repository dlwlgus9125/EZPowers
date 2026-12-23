# F34: Skill rules carry their recorded reasons

## Outcome

A host that loads `execute`, `harness-chain`, or `setup` reads beside a rule
the reason EZPowers recorded for it, so it can apply the rule to a case the
sentence does not name. `diagnose` no longer prescribes how many hypotheses to
state, a ranking, or an inspection order, and `execute` no longer orders a
check run after every slice. The 5.14.0 plugin and project kit carry these
wordings together with F33.

## Scope

Included:

- `skills/execute/SKILL.md`, `skills/setup/SKILL.md`, and the `harness-chain`
  skill, which ADR 0020 retired later: a reason clause beside a rule whose reason a
  decision record, contract, or changelog entry states;
- `skills/diagnose/SKILL.md`: the hypothesis paragraph of Phase 3 and one word
  of Phase 5;
- `skills/execute/SKILL.md`: the sentence about running a task's checks;
- the audit record `docs/reports/unhobbling-harness-audit-2026-12-10.md`;
- the 5.14.0 plugin and project-kit release surfaces.

Excluded: any rule, limit, gate, or schema change; the `diagnose` reproduction
gate, phase order, and three-failed-patch rule; the retry policy of ordinary
`execute`; the two checkpoints of `deep-interview`; the mandatory independent
chain reviewer; skill descriptions; deleting text to shorten a skill; a reason
for a rule that has none on record.

Architecture impact: none. Only skill wording changes; no boundary, data
owner, flow, or authority moves, and `docs/reference/architecture.md` is
changed by F33 alone.

## Decisions carried from design

- D34-1 (user decision, 2026-12-10): the change covers skill wording and the
  chain runtime (F33). Earlier decisions are not reopened.
- D34-2 (user decision, 2026-12-10): the evidence is a comparison of real
  sessions before and after the change, on Claude Code and on Codex.
- D34-3: a rule receives a reason only when a decision record, contract, or
  changelog entry states one that the clause can quote closely. A rule whose
  sources only repeat it stays as written and is listed in the audit record.
- D34-4: the gate sentence "Do not state or rank hypotheses" and the contract
  sentence that permits ranking after the gate stay. Ranking remains allowed;
  it is no longer required.

Evidence: the article "Unhobbling agent harnesses" (2026-12-08) and the rule
table in the audit record.

## Requirements

- R1: The listed rules in `execute`, `harness-chain`, and `setup` state their
  recorded reason beside the rule.
- R2: Phase 3 of `diagnose` asks for falsifiable hypotheses, the observation
  that separates each, one prediction at a time, and tagged temporary logs
  with the reason for the tag, without a count, a ranking, or an inspection
  order.
- R3: `execute` describes a task's checks as feedback during the work and
  keeps the all-scope result as the only certification candidate.
- R4: The audit record states what was compared, what changed, what was left
  on purpose, and which rules have no recorded reason, and the documentation
  index links it.
- R5: The 5.14.0 surfaces agree and exactly one kit manifest remains.

## Risks and accepted limitations

- These are instructions to a model. A phrase test proves the wording is
  present, not that a model follows it; the live comparison uses three
  sessions per side and shows only large differences.
- The `execute` scene of the comparison cannot show that the reworded check
  sentence improves behavior, because sessions on both sides mostly implement
  every task before the first check. On Claude Code every session on both
  sides reached `CERTIFIED`. On Codex the scene cannot rank the two sides: the
  nested `codex review` could not start inside the sandbox in any session, and
  whether a session then certified (two of three before, one of three after)
  followed from a review paragraph this change did not touch.
- No live session exercises the `setup` wording.

<!-- ezpowers:spec:start -->
```json
{
  "schema_version": 1,
  "design_context": {
    "required": false,
    "reason": "Skill wording, one audit record, and a version-only guide update; no UI structure, tokens, or reusable styling changes."
  },
  "criteria": [
    {
      "id": "AC-1",
      "requirement_id": "R1",
      "claim": "The execute, harness-chain, and setup skills each state the recorded reason beside the rules the audit record lists as changed, and every rule sentence that was there before is still present.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-2",
      "requirement_id": "R2",
      "claim": "Phase 3 of the diagnose skill asks for falsifiable hypotheses with the observation that separates each, one prediction at a time, and temporary logs tagged with one unique prefix so that cleanup can remove them, and the skill names no hypothesis count, required ranking, or inspection order while the gate, the phase headings, and the three-failed-patch rule are unchanged.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-3",
      "requirement_id": "R3",
      "claim": "The execute skill states that a task's real checks are feedback during the work and that only an all-scope verify --all result can become the certification candidate, and it no longer orders a check run after each slice.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-4",
      "requirement_id": "R4",
      "claim": "The audit record exists, names the compared article, lists the rules that received a reason and the rules that have no recorded reason, and is linked from docs/INDEX.md.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-5",
      "requirement_id": "R5",
      "claim": "The Claude plugin, marketplace, and Codex manifests and the single project-kit manifest report 5.14.0, the kit manifest hashes match their sources, a fresh project installs from it, and no older kit manifest remains.",
      "verify_type": "cli",
      "integration": true
    }
  ]
}
```
<!-- ezpowers:spec:end -->
