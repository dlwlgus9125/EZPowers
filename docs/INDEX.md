# EZPowers Documentation Index

## Product

- [PRD](product/PRD.md): canonical product intent and responsibility boundary.
- [Roadmap](product/ROADMAP.md): current release and deliberately deferred work.
- [Visual skill guide](ezpowers-skills-guide.html): Korean workflow atlas with
  host-aware invocation examples, decision paths, and all fifteen plugin
  skill roles.

## Live Reference

- [Architecture](reference/architecture.md): v5.16 repository map, project-profile boundaries, and maintenance triggers.
- [Host Plugin Discovery](reference/codex-plugin-discovery.md): Claude Code and Codex discovery, invocation, hook, worktree, and sandbox differences.
- [Setup Contract](reference/setup-contract.md): self-contained install, refresh, clean-break legacy boundary, conflicts, and optional hooks.
- [Documentation Contract](reference/documentation-contract.md): repository analysis, adaptive Markdown graph, ownership, preview/apply, and lint.
- [Wiki Contract](reference/wiki-contract.md): local knowledge, CJK search, promotion, pruning, and SessionEnd privacy.
- [Design Architecture Contract](reference/design-architecture-contract.md): project architecture and verification-design artifact.
- [Frontend Design Contract](reference/frontend-design-contract.md): frontend readiness and tool-conditional visual lanes.
- [DESIGN.md profile](reference/design-md-profile.json): pinned Google-derived format, local rules, and upstream review hashes.
- [Spec Contract](reference/spec-contract.md): managed acceptance-criteria schema.
- [Plan Contract](reference/plan-contract.md): managed task/check schema and coverage rules.
- [Verification Contract](reference/verification-contract.md): command execution, evidence, certification, freshness, resume, and host verdict adapters.
- [Engineering Practices Contract](reference/engineering-practices-contract.md): pinned provenance, diagnosis and deep-module disciplines, role boundaries, and the safe offline architecture-report schema.
- [Codex HUD](reference/codex-hud.md): explicit global native Codex footer utility.

## Decisions and Audit

- [ADR policy](decisions/README.md)
- [Host-native project-local core ADR](decisions/0001-host-native-project-local-core.md)
- [Managed documentation and local wiki ADR](decisions/0002-managed-documentation-and-local-wiki.md)
- [Explicit asymmetric harness chain ADR](decisions/0003-explicit-asymmetric-harness-chain.md)
- [Specialized engineering skills ADR](decisions/0004-specialized-engineering-skills.md)
- [Context-efficient evidence explanations ADR](decisions/0005-context-efficient-evidence-explanations.md)
- [Architecture artifact lifecycle ADR](decisions/0006-architecture-artifact-lifecycle.md)
- [Evidence-gated assurance graph ADR](decisions/0007-evidence-gated-assurance-graph.md)
- [Project profile and artifact assurance ADR](decisions/0008-project-profile-artifact-assurance.md)
- [Plugin-only teach skill ADR](decisions/0009-plugin-only-teach-skill.md)
- [Content-bound check reuse ADR](decisions/0010-content-bound-check-reuse.md)
- [Current-host chain adapter ADR](decisions/0011-current-host-chain-adapter.md)
- [Completion hook wait and failure ADR](decisions/0012-completion-hook-wait-and-failure.md)
- [Review gate lifecycle ADR](decisions/0013-review-gate-lifecycle.md)
- [Hooks during verification ADR](decisions/0014-hooks-during-verification.md)
- [Session-scoped completion hook ADR](decisions/0015-session-scoped-completion-hook.md)
- [Chain run signals ADR](decisions/0016-chain-run-signals.md)
- [Problem report hardening ADR](decisions/0017-problem-report-hardening.md)
- [Pinned-commit reuse and verification cost ADR](decisions/0018-pinned-commit-reuse-and-verification-cost.md)
- [One-message start and seen finish ADR](decisions/0019-one-message-start-and-seen-finish.md)
- [Retire the harness chain ADR](decisions/0020-retire-the-harness-chain.md):
  replaces ADR 0003, 0011, 0013, 0014, 0016, and 0017
- [The user is never the first to use it ADR](decisions/0021-the-user-is-never-the-first-to-use-it.md):
  amends ADR 0019
- [A screen is shown before it is built ADR](decisions/0022-a-screen-is-shown-before-it-is-built.md):
  amends ADR 0019, extends ADR 0021
- [2026-07-24 workflow harness audit](reports/workflow-harness-audit-2026-07-24.md)
- [2026-08-25 graph-engineering paper evaluation](reports/graph-engineering-paper-evaluation-2026-08-25.md)
- [2026-12-10 unhobbling harness audit](reports/unhobbling-harness-audit-2026-12-10.md)
- [Progress record through v5.15.0](reports/progress-through-v5.15.0.md)

## Generated Project Artifacts

- `docs/specs/`: feature acceptance contracts written by `spec`.
- `docs/plans/`: criterion-to-task/check mappings written by `prepare-execute`.
- [Skill guide frontend design](ux/frontend-design.md): selected visual
  direction, information architecture, responsive behavior, accessibility,
  and visual QA contract for the HTML guide.
- [Skill guide design system](../DESIGN.md): normative tokens and reusable
  component styling for the HTML guide.
- `.ezpowers/docs.json`: managed documentation graph and whole-file hashes in an installed project.
- `.ezpowers/wiki/`: optional untracked, worktree-local session knowledge.
