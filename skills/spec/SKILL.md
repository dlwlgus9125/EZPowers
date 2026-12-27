---
name: spec
description: Use when settled decisions must be written as a project-local feature acceptance contract with traceable, machine-verifiable criteria. Not for interviewing an ambiguous request or implementing code.
disable-model-invocation: true
---

# Spec

Convert settled decisions into a feature acceptance contract. This is narrower
than general specification writing: `deep-interview` can clarify ambiguous
intent inside the current conversation; an explicitly invoked `spec` records
what this project must prove before a feature is complete. Use this strict
path when the user or the project asks for a certified feature contract.
Ordinary work does not need it.

## Load and inspect

Read `.ezpowers/contracts/spec-contract.md` and
`.ezpowers/contracts/verification-contract.md`; they are the source of truth
for artifact shape, managed markers, fields, identifiers, and validation. If
the local kit is absent, route to `setup`.

Read settled decisions from the current conversation, repository instructions,
the registered documentation graph when present, `CONTEXT.md`, relevant ADRs,
architecture and frontend-design artifacts, every applicable nearest
`DESIGN.md`, existing specs, public entry points, and tests. Treat local wiki
candidates as hints only and verify them
against repository sources. If a material product decision remains open, stop
and recommend an explicit `deep-interview` invocation rather than interviewing
inside `spec`. Return to `design-architecture` when implementation would
otherwise invent a boundary, data flow, lifecycle, deployment, or verification
decision.

## Write and validate

Create one feature spec under `docs/specs/`. Keep purpose, scope, settled
requirements, exclusions, risks, and design references in readable Markdown.
Link decisions, architecture, and earlier specs instead of copying them.

Write a criterion only for a result someone can observe in the product or for
a failure that would matter. About twelve is a full feature; when more are
needed, split it into features that each reach a usable end. A commit that was
used, a document that was updated, or a check that already passed is not a
criterion.

Include `Architecture impact: none` with evidence or name the settled canonical
architecture paths and decision IDs. Return to `design-architecture` if that
impact is not settled; do not defer a boundary decision to implementation.
Add exactly one managed JSON block using the canonical spec contract. Every
criterion must be binary, observable, host-independent, and traceable to one
requirement. Mark real boundary-crossing behavior as integration evidence and
include failure criteria when rejection behavior is part of the requirement.
For a planning-profile project, state the observable business or artifact
outcome without prescribing a file-format parser; `prepare-execute` maps each
criterion to both one logical deliverable and a real project-owned check.
Every new spec records `design_context`: UI work names the broad frontend
artifact and all mapped `DESIGN.md` files; non-UI work records `required:
false` with a reason. Do not treat a legacy spec's missing field as a template
for new work.

For a new user-facing surface, stop and route to `frontend-design` unless the
frontend artifact records a rendered reference the user approved; do not write
criteria for a screen nobody has seen. For any UI change, map the visual and
interaction outcomes needed for acceptance to criterion ids, and report every
screen requirement left without a criterion to the user before implementation.
Give every user flow on a screen one `e2e` criterion with `integration: true`
for its real use: open it where the user will, act, and go back. Never leave
that use to the user.

Put any criterion that needs a deployed system or a later observation into a
separate rollout spec and plan so the build plan can be certified before
deployment. For a screen a person uses, an emulator or a test copy comes before
deployment, so its real use stays in the build plan.

Run:

```text
python .ezpowers/ezpowers.py validate --spec <spec-path> --json
```

Validation failure or an unresolved material decision is blocking. Report the
spec path, requirement-to-criterion mapping, integration criteria, exclusions,
design references, and remaining risks. Before approval, report each criterion
whose proof depends on a past commit or a post-deployment observation so the
user can see when and against what the proof runs. Continue to
`prepare-execute` only with a valid spec.
