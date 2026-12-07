# F32: UI acceptance and delegation guidance

## Outcome

A spec for a new user-facing surface is not written before the user has
approved a rendered reference, a UI change cannot reach a plan with a screen
requirement that no criterion or check covers without the user being told, and
an orchestrating session confirms delegated work itself. The 5.13.0 plugin and
project kit carry these rules together with F31.

## Scope

Included:

- `spec` and the spec contract: the rendered-reference stop and the UI
  acceptance coverage rule;
- `prepare-execute` and the plan contract: binding those criteria to real
  checks and surfacing what no check can observe;
- `execute`: confirming a delegated worker's result on the integrated tree;
- the 5.13.0 plugin and project-kit release surfaces.

Excluded: runtime validation of any of these rules, a new spec or plan field,
a rule on `verify_type`, screenshot generation or visual-diff execution, a
delegation skill, a worker completion block, a runtime check of a worker's
result, and any change to the chain review receipts.

Architecture impact: none. The rules are skill and contract guidance inside
the existing roles; `docs/reference/architecture.md` keeps the host as the
owner of subagents and review, and no boundary, data owner, or flow changes.

## Decisions carried from design

- D32-1 (user decision, 2026-12-07): both UI rules are added as guidance; no
  schema field and no runtime gate.
- D32-2 (user decision, 2026-12-07): the responsibility boundary stays. The
  delegation rule is one paragraph in `execute`.

Evidence: the spec of the reported milestone set `design_context.required:
true` and its 37 criteria were all `lib`, `pure`, or `static`
(`C:\Working\EZPaseo\docs\specs\hub-m1-skeleton-secretary-chat.md`).

## Requirements

- R1: `spec` stops a new user-facing surface that has no user-approved
  rendered reference and routes to `frontend-design`.
- R2: `spec` and `prepare-execute` connect the visual and interaction outcomes
  needed for acceptance to criteria and real checks, and surface what is left
  uncovered before implementation.
- R3: `execute` treats a delegated worker's completion report as a claim.
- R4: The 5.13.0 surfaces agree and exactly one kit manifest remains.

## Risks and accepted limitations

- These are instructions to a model. Nothing in the runtime enforces them, and
  a session that does not load the skill does not see them.
- The delegation rule would not have prevented the reported worker incidents,
  which ran in repositories without EZPowers.
- Whether a rendered reference is good enough stays a human judgment.

<!-- ezpowers:spec:start -->
```json
{
  "schema_version": 1,
  "design_context": {
    "required": false,
    "reason": "Skill and contract wording plus a version-only guide update; no UI structure, tokens, or reusable styling changes."
  },
  "criteria": [
    {
      "id": "AC-1",
      "requirement_id": "R1",
      "claim": "The spec skill and the spec contract both state that a spec for a new user-facing surface stops and routes to frontend-design unless the frontend artifact records a rendered reference the user approved.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-2",
      "requirement_id": "R2",
      "claim": "The spec skill and contract state that a UI change maps the visual and interaction outcomes needed for acceptance to criterion ids and reports any screen requirement left without a criterion to the user before implementation, and the prepare-execute skill and plan contract state that those criteria are bound to real checks and that an outcome no check can observe is reported instead of being replaced by a weaker check.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-3",
      "requirement_id": "R3",
      "claim": "The execute skill states that a delegated worker's completion report is a claim, that the orchestrating session runs the task's checks on the integrated tree itself, and that chain reviewers keep the existing receipt.",
      "verify_type": "cli",
      "integration": true
    },
    {
      "id": "AC-4",
      "requirement_id": "R4",
      "claim": "The Claude plugin, marketplace, and Codex manifests and the single project-kit manifest report 5.13.0, the kit manifest hashes match their sources, a fresh project installs from it, and no older kit manifest remains.",
      "verify_type": "cli",
      "integration": true
    }
  ]
}
```
<!-- ezpowers:spec:end -->
