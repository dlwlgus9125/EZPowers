---
name: prepare-execute
description: Use when a valid EZPowers feature spec must be mapped into a dependency-valid implementation plan with exact project-local checks and complete criterion coverage. Not for implementing the plan.
disable-model-invocation: true
---

# Prepare Execute

Map a valid acceptance contract to a small implementation plan. The plan owns
dependencies, criterion coverage, and exact checks; the active host owns how it
edits, delegates, isolates, reviews, and retries the work.

## Load and inspect

Read `.ezpowers/contracts/plan-contract.md` and
`.ezpowers/contracts/verification-contract.md`; they are the source of truth
for the managed schema and check rules. Read the selected spec and its
`design_context`, architecture and frontend-design artifacts, every applicable
nearest `DESIGN.md`, repository instructions, the documentation graph when
present, source, tests, CI commands, and `.ezpowers/config.json`.
When the plan changes product-code module boundaries, read
`.ezpowers/contracts/engineering-practices-contract.md` and preserve the
focused `codebase-design` seams and regression checks in the task mapping.

Validate the spec first with the exact command in the plan contract. Return to
`spec` when a criterion is ambiguous or cannot be automated without weakening
its observable claim. Return to `design-architecture` when planned work would
contradict the spec's architecture impact or introduce an unrecorded boundary.

## Plan and validate

Create one plan under `docs/plans/`. Explain ordered vertical slices,
dependencies, expected files, constraints, prerequisites, non-goals, and risks
in Markdown. Carry settled architecture paths and constraints as inputs; do
not add a tail-end task that merely makes documentation resemble the code.
Add exactly one managed JSON block using the canonical plan
contract. New software plans use schema v2 and new planning-profile plans use
schema v3. Both give every task an explicit `depends_on`
array, and declare check concurrency only when independence has reproducible
evidence; unproven checks remain unsafe barriers. Map every criterion exactly once and bind it to real named or inline
project checks. Declare `reuse` only for a check whose outcome is determined by the
check contract, selected Git-visible files, and any history fixed by the pins
below. Start from a broad selection such as `**` minus
documentation and narrow it only with repository evidence; always select the
check's own script, runner configuration, and lockfiles. Leave a check
undeclared when it depends on the network, the clock, environment variables,
or another check's ignored output. Split a coarse command only
into real existing commands whose union covers the original scope. An
undeclared check referenced by several tasks runs once per reference. Preserve frontend, accessibility, integration, and visual
oracles; missing tooling becomes an explicit prerequisite. Bind every visual
and interaction criterion to a real check, and report an outcome no check can
observe to the user instead of replacing it with a weaker check. For UI work,
include code-to-DESIGN.md alignment and `check-project`. Reuse the exact
required `ezpowers.design` check when registered; otherwise add it as a
plan-local static check. Add the pinned official CLI command only when that
package is already installed locally, always with `npx --no-install`.

A check that reads Git history may declare `reuse` only when pins alone
determine what history it reads. Each pin is a full-length hexadecimal object
name for the repository's object format (40 characters for SHA-1, 64 for
SHA-256) in argv or a tracked file selected by `reuse.paths` because the key
binds argv and selected tracked bytes. The check may read pinned commit
objects, their trees and recorded parents, and reachable ancestors (including
comparisons of pinned commits) when its selection includes its script, runner
configuration, lockfiles, every pin file, and every current-tree file it
reads. Use object-only reads such as `git show <sha>:<path>` or
`git cat-file`. Display options that mix ref contents into output are outside
the pin. Suppress notes with `--no-notes` and ref decoration with
`--no-decorate` when showing commits. A check stays undeclared if it reads
HEAD, a branch, a tag, a remote ref, notes (`refs/notes/*`), the reflog, an
abbreviated name, a relative reference from a moving name, or a relation
between a pinned commit and a moving name, or takes a commit from an
environment variable, a Git-ignored file, or an unselected file.

Use one named config check with a valid `reuse` declaration for a command
used by several plans so its PASS can carry between plans. Set the timeout
from measured execution time with margin for normal variation. Put check
inputs in argv or selected tracked files because evidence records argv and
the reuse key binds selected content.

Put any criterion that needs a deployed system or a later observation into a
separate rollout spec and plan so the build plan can be certified before
deployment.

Choose checks that can fail for the right reason. Prefer a check that observes
behavior at a real boundary, such as an end-to-end flow, over one that only
proves something exists. Where they fit, add a property-based check (round
trip, invariant, idempotency, or equivalence with a naive implementation) or a
differential check that feeds the old and new implementation the same inputs
and names every approved difference. Order cheap deterministic checks before
slow ones. Fix a known-flaky check before it becomes a required check. A slow
check is a `reuse` candidate only under the correctness rules above.

For the planning profile, declare every existing source artifact in `inputs`
and map every criterion to exactly one logical `deliverable`. A deliverable
may own multiple explicit file paths. Use `direct` review for directly
inspectable bytes and `inspected` review only with named project-owned,
read-only checks that expose the artifact through deterministic logs. Do not
add a format whitelist, directory/glob artifact, built-in spreadsheet parser,
or hidden external action. The project owns validator dependencies; EZPowers
owns their exact argv and resulting evidence.

Run:

```text
python .ezpowers/ezpowers.py validate --plan <plan-path> --json
python .ezpowers/ezpowers.py trace --plan <plan-path> --json
```

Before plan approval, report the summed timeout, always-executing occurrences
and check ids, and recorded durations from `validate --plan --json` so the
user can judge the cost of an all-scope run.

Missing, duplicate, unknown, cyclic, or weakened coverage is blocking. Report the plan
path, topological task waves, assurance-graph hash, exact criterion coverage, configured and plan-local checks,
including required `ezpowers.docs` and applicable `ezpowers.design` checks when
documentation is ready, and unresolved prerequisites. Continue to `execute`
only with a valid plan.
