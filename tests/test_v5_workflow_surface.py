import json
import pathlib
import tempfile
import unittest

from tests.test_ezpowers_runtime import RuntimeProject


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


class V5WorkflowSurfaceTests(unittest.TestCase):
    def test_session_completion_contracts_capture_decision(self) -> None:
        def text(path: str) -> str:
            return " ".join((REPO_ROOT / path).read_text(encoding="utf-8").split()).lower()

        verification = text("docs/reference/verification-contract.md")
        for phrase in ("sessionstart", "startup", "ezpowers-sessions/", "git directory", "status of `fail`", "run verify --plan", "run certify --plan", "--disable-hooks", "chain command is never an owned completion command"):
            self.assertIn(phrase, verification)
        setup = text("docs/reference/setup-contract.md")
        for phrase in ("--disable-hooks", "chain command is never an owned completion command", "sessionstart"):
            self.assertIn(phrase, setup)
        architecture = text("docs/reference/architecture.md")
        for phrase in ("sessionstart", "starts fresh", "git directory", "invalid status is blocked", "block reason ends with the runtime commands", "remove the owned completion entries", "chain hook entry is never a completion entry"):
            self.assertIn(phrase, architecture)
        decision = text("docs/decisions/0015-session-scoped-completion-hook.md")
        for phrase in ("startup", "ezpowers-sessions/", "`fail`", "--disable-hooks", "chain hook entry is never a completion entry"):
            self.assertIn(phrase, decision)

    def test_live_skill_surface_is_small_and_host_metadata_is_complete(self) -> None:
        expected = {
            "codebase-design",
            "setup",
            "deep-interview",
            "diagnose",
            "explain-with-evidence",
            "design-architecture",
            "spec",
            "prepare-execute",
            "execute",
            "frontend-design",
            "hud",
            "teach",
            "wiki",
            "harness-chain",
            "improve-codebase-architecture",
        }
        actual = {path.name for path in (REPO_ROOT / "skills").iterdir() if path.is_dir()}
        self.assertEqual(actual, expected)
        for name in expected:
            self.assertTrue((REPO_ROOT / "skills" / name / "SKILL.md").is_file())
            self.assertTrue((REPO_ROOT / "skills" / name / "agents" / "openai.yaml").is_file())
            self.assertEqual(
                name not in {"hud", "teach"},
                (
                    REPO_ROOT
                    / "skills"
                    / name
                    / "agents"
                    / "project-openai.yaml"
                ).is_file(),
            )

    def test_deep_interview_contract_finds_consequential_blind_spots_without_bloat(self) -> None:
        skill = (REPO_ROOT / "skills" / "deep-interview" / "SKILL.md").read_text(encoding="utf-8")
        normalized_skill = " ".join(skill.split())
        for phrase in (
            "current conversation",
            "decision-ready request",
            "stated ambiguity",
            "Explicit-gap pass",
            "Blind-spot pass",
            "Before every question and before stopping",
            "Try to falsify",
            "alternative frames",
            "omitted people, systems, or dependencies",
            "failure, misuse, or compatibility",
            "hard-to-reverse consequences",
            "reasoning lenses, not a questionnaire",
            "bare possibility",
            "internal blind-spot pass is mandatory",
            "external blind-spot question is not",
            "Rank explicit gaps and eligible blind spots together",
            "exactly one question",
            "recommended answer or alternative",
            "numerical ambiguity or risk score",
            "Do not expose the candidate list",
            "Clarified request",
            "explicit confirmation",
            "native structured question surface",
            "plain-text question",
            "Do not create or update",
            "Confirm and continue planning",
            "Confirm and proceed",
            "Confirm and finish with summary",
            "do not add a second continuation question",
            "source of truth for clarified user intent",
            "immediately resume the host's native planning process",
            "Do not repeat settled product questions",
            "native final plan",
            "Plan Mode is no longer active",
        ):
            self.assertIn(phrase, normalized_skill)
        self.assertIn(
            "Do not assume that any companion skill, workflow, runtime, "
            "contract, or project artifact exists",
            normalized_skill,
        )
        for plugin_specific_handoff in (
            "`design-architecture`",
            "`spec`",
            "`prepare-execute`",
            "`execute`",
        ):
            self.assertNotIn(plugin_specific_handoff, skill)
        self.assertLessEqual(
            len(skill.split()),
            1000,
            "deep-interview should strengthen reasoning by restructuring, not prompt bloat",
        )
        for phrase in (
            "stress-test mode",
            "docs/interviews",
            "references/context-format.md",
            "## Stress-test",
            "Write the decision brief",
        ):
            self.assertNotIn(phrase, normalized_skill)
        self.assertFalse(
            (REPO_ROOT / "skills" / "deep-interview" / "references" / "context-format.md").exists()
        )

        spec = (REPO_ROOT / "skills" / "spec" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("docs/interviews", spec)
        self.assertIn("current conversation", spec)
        self.assertIn("explicit `deep-interview` invocation", spec)
        self.assertIn("settled decisions", spec)

        for metadata_name in ("openai.yaml", "project-openai.yaml"):
            metadata = (
                REPO_ROOT
                / "skills"
                / "deep-interview"
                / "agents"
                / metadata_name
            ).read_text(encoding="utf-8")
            self.assertIn("one question at a time", metadata)
            self.assertIn("consequential blind spots", metadata)
            self.assertIn("continue planning", metadata)
            self.assertIn("Plan Mode", metadata)
            self.assertIn("If I choose to proceed", metadata)
            self.assertIn("ordinary mode", metadata)
            self.assertIn("proceed, correct, or finish with the summary", metadata)
            self.assertNotIn("stress-test", metadata)

        manifest = json.loads(
            (REPO_ROOT / "project-kit" / "v5.15.0" / "manifest.json").read_text(
                encoding="utf-8"
            )
        )
        deep_interview = next(
            entry for entry in manifest["skills"] if entry["name"] == "deep-interview"
        )
        self.assertEqual(
            {entry["path"] for entry in deep_interview["files"]},
            {"SKILL.md", "agents/openai.yaml"},
        )
        self.assertEqual(
            {entry["source"] for entry in deep_interview["files"]},
            {
                "skills/deep-interview/SKILL.md",
                "skills/deep-interview/agents/project-openai.yaml",
            },
        )

    def test_removed_execution_and_reviewer_layers_are_absent(self) -> None:
        self.assertFalse((REPO_ROOT / "agents").exists())
        self.assertFalse((REPO_ROOT / "harness-kit").exists())
        self.assertFalse((REPO_ROOT / "phases").exists())
        self.assertFalse((REPO_ROOT / ".harness").exists())
        self.assertTrue((REPO_ROOT / "project-kit" / "v5.15.0" / "manifest.json").is_file())
        self.assertTrue((REPO_ROOT / ".ezpowers" / "config.json").is_file())
        self.assertTrue((REPO_ROOT / ".ezpowers" / "state.json").is_file())

    def test_execute_explicitly_activates_while_plan_authoring_is_read_only(self) -> None:
        execute = (REPO_ROOT / "skills" / "execute" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        prepare = (
            REPO_ROOT / "skills" / "prepare-execute" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("validate --plan <plan-path> --activate", execute)
        self.assertIn("validate --plan <plan-path> --json", prepare)
        self.assertNotIn("--activate", prepare)

    def test_architecture_lifecycle_uses_standard_markdown_and_existing_state(self) -> None:
        documentation = (
            REPO_ROOT / "docs" / "reference" / "documentation-contract.md"
        ).read_text(encoding="utf-8")
        architecture = (
            REPO_ROOT / "docs" / "reference" / "design-architecture-contract.md"
        ).read_text(encoding="utf-8")
        spec = (
            REPO_ROOT / "docs" / "reference" / "spec-contract.md"
        ).read_text(encoding="utf-8")
        chain = (
            REPO_ROOT / "docs" / "reference" / "harness-chain-contract.md"
        ).read_text(encoding="utf-8")
        decision = (
            REPO_ROOT
            / "docs"
            / "decisions"
            / "0006-architecture-artifact-lifecycle.md"
        ).read_text(encoding="utf-8")

        self.assertIn("root `ARCHITECTURE.md`", documentation)
        self.assertIn("ordinary Markdown", documentation)
        self.assertIn("leave the graph `incomplete`", documentation)
        self.assertIn("`Maintenance` section", architecture)
        self.assertIn("`Architecture impact` statement", spec)
        self.assertIn("role `architecture`", chain)
        self.assertIn("Do not add a second architecture manifest", decision)
        self.assertFalse((REPO_ROOT / "architecture-check.json").exists())
        self.assertFalse((REPO_ROOT / "scripts" / "architecture-check.py").exists())

    def test_harness_chain_is_explicit_asymmetric_and_project_installed(
        self,
    ) -> None:
        skill = (
            REPO_ROOT / "skills" / "harness-chain" / "SKILL.md"
        ).read_text(encoding="utf-8")
        metadata = (
            REPO_ROOT
            / "skills"
            / "harness-chain"
            / "agents"
            / "openai.yaml"
        ).read_text(encoding="utf-8")
        contract = (
            REPO_ROOT / "docs" / "reference" / "harness-chain-contract.md"
        ).read_text(encoding="utf-8")
        manifest = json.loads(
            (
                REPO_ROOT
                / "project-kit"
                / "v5.15.0"
                / "manifest.json"
            ).read_text(encoding="utf-8")
        )

        self.assertIn("disable-model-invocation: true", skill)
        self.assertIn("allow_implicit_invocation: false", metadata)
        self.assertIn("one native Codex goal", contract)
        self.assertIn("sole continuation loop", contract)
        self.assertIn("NEEDS_REAPPROVAL", contract)
        self.assertIn("bound independent", contract)
        self.assertEqual(13, len(manifest["skills"]))
        self.assertEqual(11, len(manifest["contracts"]))
        self.assertEqual(3, len(manifest["tools"]))
        self.assertIn(
            "harness-chain",
            {entry["name"] for entry in manifest["skills"]},
        )
        self.assertIn(
            ".ezpowers/contracts/harness-chain-contract.md",
            {entry["target"] for entry in manifest["contracts"]},
        )

    def test_specialized_engineering_skills_preserve_authority_and_safety(self) -> None:
        diagnose = (
            REPO_ROOT / "skills" / "diagnose" / "SKILL.md"
        ).read_text(encoding="utf-8")
        design = (
            REPO_ROOT / "skills" / "codebase-design" / "SKILL.md"
        ).read_text(encoding="utf-8")
        improve = (
            REPO_ROOT / "skills" / "improve-codebase-architecture" / "SKILL.md"
        ).read_text(encoding="utf-8")
        contract = (
            REPO_ROOT
            / "docs"
            / "reference"
            / "engineering-practices-contract.md"
        ).read_text(encoding="utf-8")
        normalized_diagnose = " ".join(diagnose.split())
        normalized_improve = " ".join(improve.split())
        normalized_contract = " ".join(contract.split()).lower()

        for phrase in (
            "Root cause is a milestone, not completion",
            "Hard gate — exact red before theory or product edits",
            "Do not state or rank hypotheses",
            "A proposed command or a command believed capable of failing is not evidence",
            "Do not proceed to hypotheses until both EXACT-RED and MINIMISED-RED",
            "Do not include hypotheses, root cause, or fix sections",
            "FIX-COMPLETE",
            "ANALYSIS-ONLY",
            "Do not ask for another authorization",
            "Lack of a good seam does not cancel FIX-COMPLETE",
            "the original Phase 1 loop against the unminimised scenario",
            "Do not stop FIX-COMPLETE at reproduction",
            "End only with the verified fix",
        ):
            self.assertIn(phrase, normalized_diagnose)
        self.assertNotIn(
            "After three failed fix attempts, stop changing code",
            diagnose,
        )
        self.assertIn("at least two materially different", design)
        self.assertIn("deletion test", design)
        self.assertIn("one adapter as a hypothetical seam", design)
        self.assertIn("disable-model-invocation: true", improve)
        self.assertIn("Do not implement the refactor", improve)
        self.assertIn("OS temporary path", improve)
        for phrase in (
            "directory containing this `SKILL.md`",
            "Do not widen a user-named scope",
            "Do not propose interfaces during the scan",
            "Delete the temporary input JSON",
            "Ask exactly one question at a time",
            "at least two materially different",
            "Refactor brief",
        ):
            self.assertIn(phrase, normalized_improve)

        for name in ("diagnose", "codebase-design"):
            metadata = (
                REPO_ROOT / "skills" / name / "agents" / "openai.yaml"
            ).read_text(encoding="utf-8")
            self.assertIn("allow_implicit_invocation: true", metadata)
        for metadata_name, invocation in (
            ("openai.yaml", "$ezpowers:diagnose"),
            ("project-openai.yaml", "$diagnose"),
        ):
            metadata = (
                REPO_ROOT
                / "skills"
                / "diagnose"
                / "agents"
                / metadata_name
            ).read_text(encoding="utf-8")
            self.assertIn(invocation, metadata)
            self.assertIn(
                "before forming hypotheses or changing product behavior",
                metadata,
            )
            self.assertIn("instead of guessing", metadata)
            self.assertIn("implement the source-cause fix", metadata)
            self.assertIn("end to end", metadata)
        improve_metadata = (
            REPO_ROOT
            / "skills"
            / "improve-codebase-architecture"
            / "agents"
            / "openai.yaml"
        ).read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: false", improve_metadata)

        self.assertIn("ed37663cc5fbef691ddfecd080dff42f7e7e350d", contract)
        self.assertIn("never fetch upstream content", normalized_contract)
        self.assertIn(
            "root cause is an intermediate result",
            normalized_contract,
        )
        self.assertIn(
            "must not hand control back merely because",
            normalized_contract,
        )
        self.assertIn("hard reproduction gate", normalized_contract)
        self.assertIn(
            "hypotheses consume reproduction evidence; they never substitute for it",
            normalized_contract,
        )
        self.assertIn(
            "stops without hypotheses or a product patch",
            normalized_contract,
        )
        self.assertIn("schema_version", contract)
        self.assertIn("schema version 2", normalized_contract)
        self.assertIn("scope_basis", contract)
        self.assertIn("top_recommendation", contract)
        self.assertIn("source_sha256", contract)
        self.assertIn("1-8 candidates", contract)
        self.assertIn(
            "restrictive content security policy",
            normalized_contract,
        )

    def test_diagnose_fix_complete_path_cannot_stop_at_root_cause(self) -> None:
        diagnose = (
            REPO_ROOT / "skills" / "diagnose" / "SKILL.md"
        ).read_text(encoding="utf-8")
        execute = (
            REPO_ROOT / "skills" / "execute" / "SKILL.md"
        ).read_text(encoding="utf-8")
        chain = (
            REPO_ROOT / "skills" / "harness-chain" / "SKILL.md"
        ).read_text(encoding="utf-8")
        normalized_diagnose = " ".join(diagnose.split())

        phases = [
            "## Hard gate — exact red before theory or product edits",
            "## Phase 1 — Build and run the exact-red loop",
            "## Phase 2 — Reproduce and minimise",
            "## Phase 3 — Use hypotheses to find the first divergence",
            "## Phase 4 — Lock the regression",
            "## Phase 5 — Fix and iterate",
            "## Phase 6 — Prove completion",
        ]
        positions = [diagnose.index(phase) for phase in phases]
        self.assertEqual(positions, sorted(positions))
        for required in (
            "explicitly invokes this skill",
            "red regression signal",
            "source-cause patch",
            "original, unminimised scenario",
            "relevant module, caller, integration, and configured project checks",
            "intermediate findings are progress updates",
            "Root cause is a milestone, not completion",
            "Wrong bug means wrong fix",
            "before EXACT-RED",
        ):
            self.assertIn(required, normalized_diagnose)
        self.assertIn("Root cause is not a handoff point", execute)
        self.assertIn(
            "Reproduction and root cause are intermediate chain work",
            chain,
        )

    def test_explain_with_evidence_is_compact_grounded_and_non_authoritative(
        self,
    ) -> None:
        skill_root = REPO_ROOT / "skills" / "explain-with-evidence"
        skill = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(skill.split())

        language = skill.index("## Match the user's language")
        shape = skill.index("## Choose the smallest useful shape")
        grounding = skill.index("## Ground every stage")
        boundaries = skill.index("## Preserve fixed contracts")
        self.assertEqual(
            [language, shape, grounding, boundaries],
            sorted((language, shape, grounding, boundaries)),
        )
        for phrase in (
            "latest substantive natural-language user message",
            "explicit language instruction overrides inference",
            "too short or genuinely mixed",
            "Ignore code, commands, paths, identifiers",
            "Result report",
            "Deep explanation",
            "actually considered or observed",
            "Never invent a measurement",
            "Do not reshape code, commands, specs, plans, JSON",
            "Never soften or narratively reinterpret exact states",
            "adds no tools, workflow transition, write authority",
        ):
            self.assertIn(phrase, normalized)
        self.assertLessEqual(
            len(skill.split()),
            450,
            "explanation guidance should stay cheaper than the upstream skill "
            "and mandatory sample context",
        )
        self.assertFalse((skill_root / "references").exists())
        self.assertNotIn("read the sample", skill.lower())

        plugin_metadata = (
            skill_root / "agents" / "openai.yaml"
        ).read_text(encoding="utf-8")
        project_metadata = (
            skill_root / "agents" / "project-openai.yaml"
        ).read_text(encoding="utf-8")
        self.assertIn("allow_implicit_invocation: true", plugin_metadata)
        self.assertIn("$ezpowers:explain-with-evidence", plugin_metadata)
        self.assertEqual(
            plugin_metadata.replace(
                "$ezpowers:explain-with-evidence",
                "$explain-with-evidence",
            ),
            project_metadata,
        )

        license_text = (skill_root / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("08c368e4e0a63b3c4c40abbb3fab22913d1518f6", license_text)
        self.assertIn("substantially modified", license_text)
        self.assertIn("upstream examples are not distributed", license_text)
        self.assertIn("Apache License", license_text)

        manifest = json.loads(
            (
                REPO_ROOT
                / "project-kit"
                / "v5.15.0"
                / "manifest.json"
            ).read_text(encoding="utf-8")
        )
        entry = next(
            item
            for item in manifest["skills"]
            if item["name"] == "explain-with-evidence"
        )
        self.assertEqual(
            {"SKILL.md", "LICENSE", "agents/openai.yaml"},
            {item["path"] for item in entry["files"]},
        )

    def test_teach_is_explicit_plugin_only_with_pinned_mit_provenance(self) -> None:
        skill_root = REPO_ROOT / "skills" / "teach"
        skill = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(skill.split())
        metadata = (skill_root / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("disable-model-invocation: true", skill)
        self.assertIn("allow_implicit_invocation: false", metadata)
        self.assertIn("$ezpowers:teach", metadata)
        self.assertFalse((skill_root / "agents" / "project-openai.yaml").exists())

        for phrase in (
            "`<skill-root>` is the directory containing this `SKILL.md`",
            "Never write a workspace file under `<skill-root>`",
            "never fetch an upstream file at runtime",
            "do not improvise its format",
            "If that root contains a `.ezpowers/` directory",
            "make its completion evidence stale",
            "only when the user explicitly chooses it",
            "must shuffle the answer options in the browser",
            "adds no workflow transition, verification, completion authority",
        ):
            self.assertIn(phrase, normalized)

        references = {
            "mission-format.md",
            "resources-format.md",
            "learning-record-format.md",
            "glossary-format.md",
        }
        self.assertEqual(
            references,
            {path.name for path in (skill_root / "references").iterdir()},
        )
        for name in references:
            self.assertIn(f"<skill-root>/references/{name}", skill)

        license_text = (skill_root / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("5863806dd4e15c63174bee4e7515a4256792ecfa", license_text)
        self.assertIn("MIT License", license_text)
        self.assertIn("Copyright (c) 2026 Matt Pocock", license_text)

        manifest_text = (
            REPO_ROOT / "project-kit" / "v5.15.0" / "manifest.json"
        ).read_text(encoding="utf-8")
        manifest = json.loads(manifest_text)
        self.assertNotIn("teach", {entry["name"] for entry in manifest["skills"]})
        self.assertNotIn("skills/teach/", manifest_text)

    def test_assurance_graph_release_contracts_share_the_bounded_decision(self) -> None:
        plan_contract = (
            REPO_ROOT / "docs" / "reference" / "plan-contract.md"
        ).read_text(encoding="utf-8")
        verification_contract = (
            REPO_ROOT / "docs" / "reference" / "verification-contract.md"
        ).read_text(encoding="utf-8")
        chain_contract = (
            REPO_ROOT / "docs" / "reference" / "harness-chain-contract.md"
        ).read_text(encoding="utf-8")
        architecture = (
            REPO_ROOT / "docs" / "reference" / "architecture.md"
        ).read_text(encoding="utf-8")
        decision = (
            REPO_ROOT
            / "docs"
            / "decisions"
            / "0007-evidence-gated-assurance-graph.md"
        ).read_text(encoding="utf-8")
        evaluation = (
            REPO_ROOT
            / "docs"
            / "reports"
            / "graph-engineering-paper-evaluation-2026-08-25.md"
        ).read_text(encoding="utf-8")
        combined = " ".join(
            " ".join(value.split())
            for value in (
                plan_contract,
                verification_contract,
                chain_contract,
                architecture,
                decision,
                evaluation,
            )
        )
        for phrase in (
            "assurance graph",
            "trace --plan",
            "depends_on",
            "max_parallel_checks",
            "resource locks",
            "global barrier",
            "NEEDS_REAPPROVAL",
            "at least 30%",
            "not an editable source of truth",
            "host implementation scheduling remains out of scope",
        ):
            self.assertIn(phrase, combined)
        self.assertIn("https://arxiv.org/abs/2608.21156", evaluation)
        self.assertIn("Dynamic agent/team/capability graphs | Defer", evaluation)
        self.assertIn("Automatic capability/model routing", evaluation)

    def test_content_bound_reuse_is_described_consistently(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        verification = text("docs", "reference", "verification-contract.md")
        plan_contract = text("docs", "reference", "plan-contract.md")
        setup_contract = text("docs", "reference", "setup-contract.md")
        chain_contract = text("docs", "reference", "harness-chain-contract.md")
        architecture = text("docs", "reference", "architecture.md")
        decision = text("docs", "decisions", "0010-content-bound-check-reuse.md")

        for phrase in (
            "## Content-Bound Check Reuse",
            '"reuse": {"paths":',
            "`*` and `?` never cross `/`",
            "Git HEAD is not part of the key",
            "neither consumes nor produces a candidate",
            "Only a really executed entry is a source",
            "A failed result is never carried into another run",
            "runs at most once per verification run",
            "`verify --no-reuse` executes every occurrence",
            "never rehash inputs or revisit a source run",
            "an incomplete declaration can carry a PASS that a real run would fail",
        ):
            self.assertIn(phrase, verification)
        self.assertIn("a correctness contract, not a speed hint", plan_contract)
        self.assertIn("Start broad", plan_contract)
        self.assertIn("`reuse_candidates`", setup_contract)
        self.assertIn("bound to the same approved run", chain_contract)
        self.assertIn("never carries a recorded PASS", chain_contract)
        self.assertIn("select every one of its oracle's `artifact_paths`", chain_contract)
        self.assertIn("content-bound reuse", architecture)
        self.assertIn("0010-content-bound-check-reuse.md", architecture)
        for phrase in (
            "Single hop",
            "Stable runs only",
            "Failure revokes",
            "What the key does not bind",
            "the one intended visible change",
        ):
            self.assertIn(phrase, decision)

        execute = text("skills", "execute", "SKILL.md")
        prepare = text("skills", "prepare-execute", "SKILL.md")
        setup = text("skills", "setup", "SKILL.md")
        chain = text("skills", "harness-chain", "SKILL.md")
        self.assertIn("`--no-reuse`", execute)
        self.assertIn("Never add, narrow, or remove a `reuse` declaration", execute)
        self.assertNotIn("rerun the complete verification set", execute)
        self.assertIn("Start from a broad selection", prepare)
        self.assertIn("Never infer a `reuse` declaration", setup)
        self.assertIn("executed in this same run", chain)
        for skill in (execute, prepare, setup, chain):
            self.assertIn("reuse", skill)

    def test_pinned_history_declaration_rules(self) -> None:
        for path, heading in (
            ("docs/reference/plan-contract.md", "### Declaring Reuse"),
            ("docs/reference/verification-contract.md", "## Content-Bound Check Reuse"),
            ("docs/reference/architecture.md", "## Workflow And Data Flow"),
            ("skills/prepare-execute/SKILL.md", "## Plan and validate"),
            ("skills/setup/SKILL.md", "## Install or refresh"),
            (
                "docs/decisions/0018-pinned-commit-reuse-and-verification-cost.md",
                "## Decision",
            ),
        ):
            with self.subTest(path=path):
                section = (REPO_ROOT / path).read_text(encoding="utf-8").split(
                    heading + "\n", 1
                )[1].split("\n##", 1)[0]
                rule = next(
                    " ".join(paragraph.split())
                    for paragraph in section.split("\n\n")
                    if "A check that reads Git history may declare" in paragraph
                )
                self.assertIn(
                    "Display options that mix ref contents into output are outside the pin. "
                    "Suppress notes with `--no-notes` and ref decoration with `--no-decorate`",
                    rule,
                )
                self.assertIn("`git show <sha>:<path>`", rule)
                self.assertIn("`git cat-file`", rule)
                self.assertNotIn("`git show <sha>`", rule)
                self.assertNotIn("`git log <sha>`", rule)
                if path.startswith("docs/decisions/"):
                    for phrase in (
                        "A check that reads Git history may declare `reuse` only when "
                        "every commit it starts from is named by a full-length "
                        "hexadecimal object name for the repository's object format "
                        "(40 characters for SHA-1, 64 for SHA-256) that stands in its "
                        "argv or in a tracked file its `reuse.paths` select.",
                        "Its selection includes the check's own script and runner "
                        "configuration, every pin file, and every file of the current tree "
                        "it reads.",
                    ):
                        self.assertIn(phrase, rule)
                    self.assertIn("determined by pinned full object names alone", rule)
                    self.assertIn("tree, and recorded parents, and the ancestors reachable", rule)
                    self.assertIn("ancestry or diff between two pinned commits", rule)
                    self.assertIn(
                        "A check stays undeclared when it reads HEAD, a branch, a "
                        "tag, a remote ref, notes (`refs/notes/*`), the reflog, "
                        "an abbreviated name, a relative "
                        "reference from a moving name such as `HEAD~1` or `main^`, or "
                        "a relation between a pinned commit and a moving name "
                        "(`merge-base <sha> HEAD`, `<sha>..HEAD`), or when it takes a "
                        "commit from an environment variable, a Git-ignored file, or "
                        "an unselected file.",
                        rule,
                    )
                else:
                    self.assertIn(
                        "only when pins alone determine what history it reads. Each "
                        "pin is a full-length hexadecimal object name for the "
                        "repository's object format (40 characters for SHA-1, 64 for "
                        "SHA-256) in argv or a tracked file selected by `reuse.paths` "
                        "because the key binds argv and selected tracked bytes. The "
                        "check may read pinned commit objects, their trees and recorded "
                        "parents, and reachable ancestors (including comparisons of "
                        "pinned commits) when its selection includes its script, runner "
                        "configuration, lockfiles, every pin file, and every current-tree "
                        "file it reads.",
                        rule,
                    )
                    self.assertIn(
                        "A check stays undeclared if it reads HEAD, a branch, a tag, "
                        "a remote ref, notes (`refs/notes/*`), the reflog, "
                        "an abbreviated name, a relative "
                        "reference from a moving name, or a relation between a pinned "
                        "commit and a moving name, or takes a commit from an environment "
                        "variable, a Git-ignored file, or an unselected file.",
                        rule,
                    )

        for path in (
            *REPO_ROOT.glob("docs/reference/*.md"),
            *REPO_ROOT.glob("skills/**/*.md"),
        ):
            with self.subTest(path=path.relative_to(REPO_ROOT)):
                text = " ".join(path.read_text(encoding="utf-8").lower().split())
                self.assertNotRegex(
                    text,
                    r"git[- ]history[- ]dependent[^.]*undeclared"
                    r"|(?:leave|stay|remain)[^.]*undeclared[^.]*depend[^.]*git[- ]history"
                    r"|depend[^.]*git[- ]history[^.]*undeclared"
                    r"|key does not bind git history[^.]*\. do not declare reuse",
                )

    def test_verification_workflow_handoff_rules(self) -> None:
        def section(path: str, heading: str) -> str:
            body = (REPO_ROOT / path).read_text(encoding="utf-8").split(
                heading + "\n", 1
            )[1].split("\n##", 1)[0]
            return " ".join(body.split())

        rollout = (
            "Put any criterion that needs a deployed system or a later observation "
            "into a separate rollout spec and plan so the build plan can be "
            "certified before deployment."
        )
        plan = "docs/reference/plan-contract.md"
        spec = section("skills/spec/SKILL.md", "## Write and validate")
        prepare = section("skills/prepare-execute/SKILL.md", "## Plan and validate")
        for guidance in (
            section(plan, "## Human-Readable Plan"),
            section("docs/reference/spec-contract.md", "## Human-Readable Contract"),
            spec,
            prepare,
        ):
            self.assertIn(rollout, guidance)
        self.assertIn(
            "Before approval, report each criterion whose proof depends on a past "
            "commit or a post-deployment observation",
            spec,
        )
        for guidance in (section(plan, "## Validation And Handoff"), prepare):
            self.assertIn(
                "Before plan approval, report the summed timeout, always-executing "
                "occurrences and check ids, and recorded durations from "
                "`validate --plan --json` so the user can judge the cost of an "
                "all-scope run.",
                guidance,
            )
        for guidance in (section(plan, "### Declaring Reuse"), prepare):
            self.assertIn(
                "Use one named config check with a valid `reuse` declaration for a "
                "command used by several plans so its PASS can carry between plans. "
                "Set the timeout from measured execution time with margin for normal "
                "variation. Put check inputs in argv or selected tracked files because "
                "evidence records argv and the reuse key binds selected content.",
                guidance,
            )
        self.assertIn(
            "Use `verify --plan <plan-path> --task <task-id> --json` for task feedback. "
            "Only a reuse-declared check's task-scope PASS can carry into an all-scope "
            "run because carry requires the same reuse key and an eligible source entry.",
            section("skills/execute/SKILL.md", "## Implement"),
        )

    def test_plan_validation_cost_contract(self) -> None:
        contract = (REPO_ROOT / "docs/reference/verification-contract.md").read_text(
            encoding="utf-8"
        )
        section = contract.split("### Plan Validation Cost\n", 1)[1].split("\n##", 1)[0]
        example = json.loads(section.split("```json\n", 1)[1].split("```", 1)[0])
        self.assertEqual(set(example), {"cost"})
        cost = example["cost"]
        self.assertEqual(
            set(cost), {"occurrences", "timeout_seconds_total", "always_executes", "checks"}
        )
        checks = cost["checks"]
        self.assertEqual(len({check["check_id"] for check in checks}), len(checks))
        self.assertEqual(cost["occurrences"], sum(check["occurrences"] for check in checks))
        self.assertEqual(
            cost["timeout_seconds_total"],
            sum(check["occurrences"] * check["timeout_seconds"] for check in checks),
        )
        always = [check for check in checks if check["always_executes"]]
        self.assertEqual(cost["always_executes"], {
            "occurrences": sum(check["occurrences"] for check in always),
            "check_ids": [check["check_id"] for check in always],
        })
        for check in checks:
            self.assertEqual(set(check), {
                "check_id", "occurrences", "timeout_seconds", "reuse_declared",
                "always_executes", "last_executed",
            })
            self.assertEqual(check["always_executes"], not check["reuse_declared"])
            last = check["last_executed"]
            if last is not None:
                self.assertEqual(
                    set(last), {"run_id", "finished_at", "duration_ms", "status", "timed_out"}
                )
                if last["timed_out"]:
                    self.assertEqual(last["status"], "FAIL")
        for phrase in (
            "gains one top-level field, `cost`. It is `null` when the plan is invalid.",
            "every task check occurrence in plan order, then every `required_checks` entry",
            "one entry per distinct check id, in the order of its first occurrence",
            "listed with `reuse_declared` true and `always_executes` true",
            "`check_ids` lists them in `checks` order",
            "`last_executed` is `null` or the latest really executed entry",
            "match its `result.json.sha256` sidecar and whose entry has the same check "
            "id, argv, and cwd and no `reuse` record or one with `mode` `executed`",
            "greatest run id wins, and within it the last such entry in record order",
            "the entry's own `finished_at` when it has one and otherwise the record's "
            "top-level `finished_at`",
            "Reading evidence never changes `status`, `errors`, the exit code, or "
            "any other field",
            "a missing, unreadable, malformed, or mismatched record only leaves "
            "`last_executed` `null`",
            "Without `--activate` the command writes nothing.",
        ):
            self.assertIn(phrase, " ".join(section.split()))

    def test_installed_verification_guidance_matches_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            project = RuntimeProject(pathlib.Path(temp_dir))
            result = project.install()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name in ("spec", "plan", "verification"):
                source = f"docs/reference/{name}-contract.md"
                target = f".ezpowers/contracts/{name}-contract.md"
                with self.subTest(target=target):
                    self.assertEqual(
                        (REPO_ROOT / source).read_bytes(), (project.root / target).read_bytes()
                    )
            for name in ("spec", "prepare-execute", "execute", "setup"):
                source = f"skills/{name}/SKILL.md"
                for root in (".ezpowers/kit", ".claude", ".agents"):
                    target = f"{root}/{source}"
                    with self.subTest(target=target):
                        self.assertEqual(
                            (REPO_ROOT / source).read_bytes(),
                            (project.root / target).read_bytes(),
                        )

    def test_current_host_flow_guidance_is_described_consistently(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        execute = text("skills", "execute", "SKILL.md")
        for phrase in (
            "run the change",
            "It is never completion evidence",
            "An intermittent failure is a defect",
            "the host's own review feature",
            "EZPowers supplies no reviewer",
        ):
            self.assertIn(phrase, execute)

        prepare = text("skills", "prepare-execute", "SKILL.md")
        for phrase in (
            "observes behavior at a real boundary",
            "property-based check",
            "differential check",
            "Fix a known-flaky check before it becomes a required check",
        ):
            self.assertIn(phrase, prepare)

        chain = text("skills", "harness-chain", "SKILL.md")
        for phrase in (
            "`auto`, `dontAsk`, or `bypassPermissions`",
            "never set the native `/goal`",
            "let the host deliver its result",
            "while a background subagent is running",
            "An oracle audit allows that once",
            "`.codex/hooks.json`",
        ):
            self.assertIn(phrase, chain)
        # After compaction a host may keep only the start of an invoked skill,
        # so the rules that hold for the whole run come before the procedure.
        self.assertLess(
            chain.index("## Rules that hold for the whole run"),
            chain.index("## Choose one mode"),
        )
        self.assertNotIn("v5.14 refresh", chain)

        chain_contract = text("docs", "reference", "harness-chain-contract.md")
        for phrase in (
            "first hook event of that session that reports one",
            "`auto`, `dontAsk`, or `bypassPermissions`",
            "SubagentHandback",
            "a second rejected hand-back closes that preview",
            "A finished run left in state does not end a pending oracle audit",
            "neither blocks nor counts",
            "missing or changed",
            "native `/goal`",
        ):
            self.assertIn(phrase, chain_contract)

        verification = text("docs", "reference", "verification-contract.md")
        self.assertIn("neither blocks nor counts", verification)
        self.assertIn("does not replace machine evidence", verification)

        architecture = text("docs", "reference", "architecture.md")
        self.assertIn("0011-current-host-chain-adapter.md", architecture)
        decision = text("docs", "decisions", "0011-current-host-chain-adapter.md")
        for phrase in (
            "Permission mode source",
            "Receipt source",
            "Replacement is bounded",
            "Stop deferral",
            "Guard precision",
            "Hook currency",
            "Declined by the user",
        ):
            self.assertIn(phrase, decision)

    def test_completion_hook_wait_and_failure_rules_are_described_consistently(
        self,
    ) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        verification = text("docs", "reference", "verification-contract.md")
        for phrase in (
            "a running background subagent is a wait and is not blocked",
            "Codex reports no background tasks and keeps blocking",
            '| the adapter could not evaluate | `{"systemMessage":"<notice>"}` |',
            "A status the runtime can read as invalid",
            "ASCII-only JSON",
            "An event that cannot be read defers nothing",
        ):
            self.assertIn(phrase, verification)

        setup = text("docs", "reference", "setup-contract.md")
        self.assertIn("the notice for an adapter failure", setup)

        discovery = text("docs", "reference", "codex-plugin-discovery.md")
        for phrase in (
            "lists a running subagent is a wait and is not blocked",
            "Codex's Stop input has no such list",
            'answers `{"systemMessage":"..."}` and does not block',
        ):
            self.assertIn(phrase, discovery)

        architecture = text("docs", "reference", "architecture.md")
        self.assertIn("0012-completion-hook-wait-and-failure.md", architecture)
        self.assertIn("warns the user instead of blocking", architecture)
        decision = text(
            "docs",
            "decisions",
            "0012-completion-hook-wait-and-failure.md",
        )
        for phrase in (
            "**Wait.**",
            "**Adapter failure.**",
            "**Encoding.**",
            "Declined by the user",
            "Deleting or breaking the plan would open the gate",
        ):
            self.assertIn(phrase, decision)

    def test_review_gate_lifecycle_is_described_consistently(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        contract = text("docs", "reference", "harness-chain-contract.md")
        for phrase in (
            "### Challenge lifecycle",
            "belongs to the run that was `RUNNING` when it began",
            "A rejected audit receipt never counts against a run",
            "An oracle audit cannot begin while a run is `PENDING_LOOP` or `RUNNING`",
            "The gate of a run that has ended is dropped by the next `chain gate begin`",
            "a `FAIL` that arrived cannot be abandoned away",
            "`chain gate abandon` is for a bound reviewer that cannot report",
            "`previous_receipt` with a `next_step`",
            "wait before they mention abandoning",
        ):
            self.assertIn(phrase, contract)

        chain = text("skills", "harness-chain", "SKILL.md")
        for phrase in (
            "reports it as `previous_receipt` with the reason and a `next_step`",
            "python .ezpowers/ezpowers.py chain gate abandon --json",
            "abandoning is not a way around a review",
            "Do not begin an oracle audit while a run is `PENDING_LOOP` or `RUNNING`",
            "is dropped by the next `chain gate begin`",
        ):
            self.assertIn(phrase, chain)

        architecture = text("docs", "reference", "architecture.md")
        self.assertIn("0013-review-gate-lifecycle.md", architecture)
        self.assertIn("has an owner and an end", architecture)
        decision = text("docs", "decisions", "0013-review-gate-lifecycle.md")
        for phrase in (
            "**Owner.**",
            "**One feature at a time.**",
            "**No silent ending.**",
            "**A stored report is judged, not dropped.**",
            "**Explicit abandonment.**",
            "**The main agent is told.**",
            "Declined by the user as a stopgap",
        ):
            self.assertIn(phrase, decision)

    def test_hooks_during_verification_are_described_consistently(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        verification = text("docs", "reference", "verification-contract.md")
        for phrase in (
            "`.ezpowers/runtime.lock` is the command lock",
            "`.ezpowers/state.lock` guards each read-modify-write",
            "only from each read of state to the save that follows",
            "Host hooks need the state lock alone to bind a reviewer",
            "a Stop and a review verdict also take the command lock",
            "the temporary file of a state write are excluded from the workspace fingerprint",
            "Neither does a Stop that meets a running command",
            "a review verdict is taken only under the command lock",
        ):
            self.assertIn(phrase, verification)

        setup = text("docs", "reference", "setup-contract.md")
        self.assertIn("the only lock most host hook events take", setup)
        self.assertIn(
            "`.ezpowers/runtime.lock` and `.ezpowers/state.lock` paths",
            setup,
        )

        contract = text("docs", "reference", "harness-chain-contract.md")
        for phrase in (
            "### Reports during a verification",
            "Chain hooks keep working while a verification runs its checks",
            "A verdict is taken only under the command lock",
            "recorded on the challenge and judged afterwards",
            "after it recorded its own result",
            "No receipt and no rework requirement stores a workspace snapshot taken while a check runs",
            "A recorded report can no longer be corrected",
            "is stored but does not satisfy the run's gate",
            "A Stop that meets a running command of the project",
            "cannot take the state lock within one second",
        ):
            self.assertIn(phrase, contract)

        chain = text("skills", "harness-chain", "SKILL.md")
        self.assertIn(
            "is kept and judged when that verification ends",
            chain,
        )
        self.assertIn("its receipt is for the earlier evidence", chain)

        architecture = text("docs", "reference", "architecture.md")
        self.assertIn("0014-hooks-during-verification.md", architecture)
        self.assertIn(
            "only a Stop and a review verdict also take the command lock",
            architecture,
        )
        self.assertIn("A verdict is never taken while checks run", architecture)
        decision = text("docs", "decisions", "0014-hooks-during-verification.md")
        for phrase in (
            "**Two locks.**",
            "**Hooks work during verification.**",
            "**No verdict while checks run.**",
            "**A stored report cannot be corrected.**",
            "**Stop during a command.**",
            "**A receipt for superseded evidence.**",
            "**The lock file is runtime state.**",
            "Declined by the user in favour of the lock split",
        ):
            self.assertIn(phrase, decision)

    def test_chain_run_signals_are_described_consistently(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        contract = text("docs", "reference", "harness-chain-contract.md")
        for phrase in (
            (
                "every adversarial-QA review that fails, returns an invalid "
                "receipt, or is abandoned with a reviewer bound increments "
                "`qa_cycles`, and counts as a review failure as well"
            ),
            (
                "`Limits used: iterations 3/10, validation failures 1/3, review "
                "failures 0/3, identical failures 1/3, QA cycles 0/5.`"
            ),
            "`chain run status` returns `limits` next to `counters` on both hosts",
            "they are not a second limit",
            "## Problem reports",
            "`chain run report --reason <text>`",
            "at most 20 distinct reasons of at most 2,000 characters",
            "Every accepted report gets the same acknowledgment",
            (
                "It never changes the run's status, a counter, a gate, a "
                "pending challenge, or the verdict"
            ),
            "lists the run's reports as the main agent's claims, not as evidence",
            "A reason must not contain a secret value or the contents of a file",
            (
                "the first Stop after a run on that host ended `FAILED` answers "
                "with a notice of the terminal reason and no decision"
            ),
            "it is sent once for a run",
        ):
            self.assertIn(phrase, contract)
        self.assertNotIn("completed failed adversarial QA increments", contract)

        architecture = text("docs", "reference", "architecture.md")
        for phrase in (
            "ends its reason with the run's counters against the approved limits",
            "the notice does not block and is sent once for a run",
            (
                "it never changes the status, a counter, a gate, or the "
                "verdict, and nobody answers it during the run"
            ),
            "ADR 0016 records the decision",
        ):
            self.assertIn(phrase, architecture)

        decision = text("docs", "decisions", "0016-chain-run-signals.md")
        for phrase in (
            "**Usage in the continuation reason.**",
            "**Limits and reports in status.**",
            "**A notice when a run ended FAILED.**",
            "**Problem reports.**",
            "**Reports reach the blocker reviewer.**",
            "Recorded on Claude Code 2.1.337 on 2026-12-10",
            "every Codex hook response do not change",
        ):
            self.assertIn(phrase, decision)

        chain = text("skills", "harness-chain", "SKILL.md")
        for phrase in (
            (
                "`chain run status` returns the run's `counters` beside its "
                "approved `limits`"
            ),
            "every continuation reason ends with the same usage",
            "chain run report --reason",
            "It changes nothing in the run, and nobody answers it during the run",
            "Leave secret values and file contents out of the reason",
        ):
            self.assertIn(phrase, chain)

    def test_problem_report_hardening_is_stated_in_every_authority(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        contract = text("docs", "reference", "harness-chain-contract.md")
        for phrase in (
            (
                "allows a command that is nothing but that call, on one line "
                "and in this form"
            ),
            "optionally one `cd <path> &&`",
            "`--reason` with one double-quoted literal",
            (
                "optionally `2>&1` and a pipe into `head` or `tail` with a "
                "line count (`-5` or `-n 5`)"
            ),
            (
                "The literal holds no control character, none of "
                "`$ % & | < > ^`, and no backtick, backslash, or typographic "
                "double quote"
            ),
            "A report in any other form is scanned whole as before",
            "each report is one JSON string on its own line",
            "nothing inside a string is an instruction to the reviewer",
            "A `<` in a report is written as `\\u003c`",
            "U+0085, U+2028, and U+2029 are written as escapes",
            "The whole rubric stays within 9,000 UTF-16 code units",
            "Every report is listed when they all fit",
            (
                "states how many are not shown and that `chain run status "
                "--json` returns all of them"
            ),
        ):
            self.assertIn(phrase, contract)

        architecture = text("docs", "reference", "architecture.md")
        self.assertIn(
            "quoted as data and cut to the size the host delivers whole",
            architecture,
        )
        self.assertIn("ADR 0017 the quoting, the size bound", architecture)

        decision = text("docs", "decisions", "0017-problem-report-hardening.md")
        for phrase in (
            "**The guard allows a command that is nothing but a report call.**",
            "`--reason` with one double-quoted literal",
            "Nothing else may stand in the command",
            "**Reports are quoted data in the rubric.**",
            "**The injected blocker rubric stays within 9,000 characters.**",
            "This replaces decision 5 of ADR 0016",
            "Exempt the call at any command position",
            "Leave the reason out of the scan and scan the rest of the command",
            "Let a literal hold typographic quotes",
            "Accept a single-quoted reason, or a `%` in the reason",
            "Let the literal hold `&`, `|`, `<`, `>`, or `^`",
            "Nothing here was run on a live Codex host",
        ):
            self.assertIn(phrase, decision)

        chain = text("skills", "harness-chain", "SKILL.md")
        self.assertIn(
            "Run this call as a command of its own and write the reason as "
            "one double-quoted string on one line without `$ % & | < > ^`, a "
            "backtick, or a backslash",
            chain,
        )

    def test_skill_rules_state_their_recorded_reasons(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        execute = text("skills", "execute", "SKILL.md")
        for rule, reason in (
            (
                "use wiki candidates only after confirming them against "
                "repository evidence",
                "a candidate is an unverified hint",
            ),
            (
                "Do not select models or impose a generic retry policy.",
                "because they duplicated host capabilities",
            ),
            (
                "do not add a safety declaration merely to accelerate the "
                "current run",
                "it is a safety contract, not a speed hint",
            ),
            (
                "never hand-pick a subset of checks as completion evidence",
                "an incomplete declaration can produce a false PASS",
            ),
            (
                "never let a check rewrite, normalize, or repair declared "
                "input/output bytes",
                "captures those bytes before and after the run and rejects "
                "any change",
            ),
            (
                "Never edit evidence, synthesize a PASS result, omit a required "
                "check, or weaken a command to make certification pass",
                "fresh, untampered evidence for this workspace",
            ),
        ):
            self.assertIn(rule, execute)
            self.assertIn(reason, execute)
        self.assertIn("A task's real checks are feedback while you work", execute)
        self.assertIn(
            "only an all-scope `verify --all` result can become the "
            "certification candidate",
            execute,
        )
        self.assertNotIn("After each coherent slice", execute)

        chain = text("skills", "harness-chain", "SKILL.md")
        for rule, reason in (
            (
                "Stop only at a terminal verdict",
                "approved the feature once and may have left",
            ),
            (
                "never write or relay a review receipt yourself",
                "would be approving its own work",
            ),
            (
                "never set the native `/goal` for a chain feature",
                "cannot read hashes, receipts, or limits",
            ),
            (
                "Do not poll it, start a second one, or answer for it",
                "Only the bound reviewer's final report creates a receipt",
            ),
            (
                "A limit that is reached is terminal",
                "the limits are bound to the approval",
            ),
            (
                "prose-only checks as acceptance proof",
                "able to fail for the right reason",
            ),
            (
                "Do not begin an oracle audit while a run is `PENDING_LOOP` or "
                "`RUNNING`",
                "a second feature cannot be applied while a run is active",
            ),
        ):
            self.assertIn(rule, chain)
            self.assertIn(reason, chain)

        setup = text("skills", "setup", "SKILL.md")
        for rule, reason in (
            (
                "Never infer `concurrency.safe` from a command name",
                "`safe` is a safety contract, not a speed hint",
            ),
            (
                "Never infer a `reuse` declaration from a command name either",
                "an incomplete `reuse` declaration can produce a false PASS",
            ),
            (
                "do not inspect it as configuration, and do not translate it",
                "It remains user-owned",
            ),
            (
                "Never overwrite a managed file after the installer reports a "
                "conflict",
                "refresh is repair, not authority to overwrite it",
            ),
        ):
            self.assertIn(rule, setup)
            self.assertIn(reason, setup)

        diagnose = text("skills", "diagnose", "SKILL.md")
        for phrase in (
            "state falsifiable hypotheses and the observation that separates "
            "each one",
            "Test one prediction at a time",
            "prefix so that cleanup can find and remove all of them",
            "Never log everything and grep.",
            "Do not state or rank hypotheses",
            "After three failed patch experiments, make no fourth edit",
            "Revise the hypotheses, change one variable, and continue",
        ):
            self.assertIn(phrase, diagnose)
        for phrase in (
            "3-5",
            "ranked",
            "Share the ranking",
            "Re-rank",
            "Prefer debugger",
        ):
            self.assertNotIn(phrase, diagnose)

        report = text("docs", "reports", "unhobbling-harness-audit-2026-12-10.md")
        for phrase in (
            "Unhobbling agent harnesses",
            "## Rules that received their recorded reason",
            "## Rules with no recorded reason",
            "## Left as it is on purpose",
        ):
            self.assertIn(phrase, report)
        self.assertIn(
            "reports/unhobbling-harness-audit-2026-12-10.md",
            text("docs", "INDEX.md"),
        )

    def test_ui_acceptance_and_delegation_guidance_is_described_consistently(
        self,
    ) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        spec_skill = text("skills", "spec", "SKILL.md")
        for phrase in (
            (
                "stop and route to `frontend-design` unless the frontend "
                "artifact "
                "records a rendered reference the user approved"
            ),
            "do not write criteria for a screen nobody has seen",
            (
                "map the visual and interaction outcomes needed "
                "for acceptance to criterion ids"
            ),
            (
                "report every screen requirement left without a criterion to "
                "the user before implementation"
            ),
        ):
            self.assertIn(phrase, spec_skill)

        spec_contract = text("docs", "reference", "spec-contract.md")
        for phrase in (
            (
                "requires a rendered reference the user approved, "
                "recorded in the frontend artifact"
            ),
            "Without one, stop and route to `frontend-design`",
            (
                "map the visual and interaction outcomes needed "
                "for acceptance to criterion ids"
            ),
            (
                "reported to the user before implementation; "
                "it is never left only in prose or deferred silently "
                "to a human check"
            ),
        ):
            self.assertIn(phrase, spec_contract)

        prepare_skill = text("skills", "prepare-execute", "SKILL.md")
        for phrase in (
            "Bind every visual and interaction criterion to a real check",
            (
                "report an outcome no check can observe to the user "
                "instead of replacing it with a weaker check"
            ),
        ):
            self.assertIn(phrase, prepare_skill)

        plan_contract = text("docs", "reference", "plan-contract.md")
        for phrase in (
            "Bind every visual and interaction criterion to a real check",
            (
                "An outcome that no available check can observe is "
                "reported to the user before implementation instead of "
                "being replaced by a weaker check"
            ),
        ):
            self.assertIn(phrase, plan_contract)

        execute_skill = text("skills", "execute", "SKILL.md")
        for phrase in (
            (
                "When the host delegates a task to a worker or subagent, "
                "treat its completion report as a claim"
            ),
            (
                "Run the task's checks yourself on the integrated tree "
                "before you build on it"
            ),
            "Chain reviewers keep the receipt the chain contract defines",
        ):
            self.assertIn(phrase, execute_skill)

    def test_korean_skill_guide_covers_the_v57_catalog(self) -> None:
        guide = (
            REPO_ROOT / "docs" / "ezpowers-skills-guide.html"
        ).read_text(encoding="utf-8")
        expected = {
            path.name
            for path in (REPO_ROOT / "skills").iterdir()
            if path.is_dir()
        }
        for name in expected:
            self.assertIn(f'id="skill-{name}"', guide)
            self.assertIn(f"../skills/{name}/SKILL.md", guide)
        self.assertEqual(15, guide.count('class="skill-card"'))
        self.assertIn("15 plugin skills", guide)
        self.assertIn("13 project skills", guide)
        self.assertIn("../project-kit/v5.15.0/manifest.json", guide)
        self.assertNotIn("v5.2.0/manifest.json", guide)

    def test_plugin_manifests_expose_the_same_version_and_current_workflow(self) -> None:
        claude = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        marketplace = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        codex = json.loads((REPO_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude["version"], "5.15.0")
        self.assertEqual(marketplace["plugins"][0]["version"], "5.15.0")
        self.assertTrue(codex["version"].startswith("5.15.0+codex."))
        combined = json.dumps([claude, marketplace, codex])
        self.assertIn("deep-interview", combined)
        self.assertIn("execute", combined)
        self.assertIn("wiki", combined)
        self.assertIn("harness-chain", combined)
        self.assertIn("diagnose", combined)
        self.assertIn("explain-with-evidence", combined)
        self.assertIn("codebase-design", combined)
        self.assertIn("improve-codebase-architecture", combined)
        self.assertNotIn("choice-execute", combined)


if __name__ == "__main__":
    unittest.main()
