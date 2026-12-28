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
        for phrase in ("sessionstart", "startup", "ezpowers-sessions/", "git directory", "status of `fail`", "run verify --plan", "run certify --plan", "--disable-hooks"):
            self.assertIn(phrase, verification)
        setup = text("docs/reference/setup-contract.md")
        for phrase in ("--disable-hooks", "sessionstart"):
            self.assertIn(phrase, setup)
        architecture = text("docs/reference/architecture.md")
        for phrase in ("sessionstart", "starts fresh", "git directory", "invalid status is blocked", "block reason ends with the runtime commands", "remove the owned completion entries"):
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
            "wrap-up",
            "improve-codebase-architecture",
        }
        actual = {path.name for path in (REPO_ROOT / "skills").iterdir() if path.is_dir()}
        self.assertEqual(actual, expected)
        for name in expected:
            self.assertTrue((REPO_ROOT / "skills" / name / "SKILL.md").is_file())
            self.assertTrue((REPO_ROOT / "skills" / name / "agents" / "openai.yaml").is_file())
            self.assertEqual(
                name not in {"hud", "teach", "wrap-up"},
                (
                    REPO_ROOT
                    / "skills"
                    / name
                    / "agents"
                    / "project-openai.yaml"
                ).is_file(),
            )

    def test_skills_that_write_design_documents_open_only_when_named(self) -> None:
        # Codex opened `frontend-design` by itself in both recorded sessions on a
        # screen and left its documents in the project. Nobody had asked for them.
        for name in (
            "design-architecture",
            "frontend-design",
            "prepare-execute",
            "setup",
            "spec",
        ):
            with self.subTest(name):
                root = REPO_ROOT / "skills" / name
                front = (root / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
                self.assertIn("\ndisable-model-invocation: true\n", front)
                for metadata in ("openai.yaml", "project-openai.yaml"):
                    policy = (root / "agents" / metadata).read_text(encoding="utf-8")
                    self.assertIn("allow_implicit_invocation: false", policy)
        # A skill that is closed to the host cannot be handed work by another one.
        design = " ".join(
            (REPO_ROOT / "skills" / "design-architecture" / "SKILL.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertNotIn("delegate design direction", design)
        self.assertIn("`frontend-design`, which only the user opens", design)

    def test_deep_interview_sends_one_message_and_the_answer_starts_the_work(self) -> None:
        skill = (REPO_ROOT / "skills" / "deep-interview" / "SKILL.md").read_text(encoding="utf-8")
        normalized_skill = " ".join(skill.split())
        sections = [
            skill.index(heading)
            for heading in (
                "## Look before asking",
                "## Send one message",
                "## After the answer",
                "## Show a screen before you build it",
                "## Work at the size of the job",
                "## Finish with what you saw",
            )
        ]
        self.assertEqual(sections, sorted(sections))
        for phrase in (
            # what is asked, and what is not
            "Facts are yours to find; only preferences, priorities, and permission are the user's",
            "what could make a finished result wrong for this user: a reversed decision, "
            "people or systems touched, a step hard to undo",
            "at most four questions. Each of these that the request leaves open stands here or, "
            "when four are taken, in part 3 with its choices, however clear your recommendation is",
            "**Meaning** - a phrase has two readings with different results, or points to a model",
            "**Trouble** - the request is a complaint or a feeling: the causes you found, "
            "and what else the user saw or heard",
            "**Reach** - one place or all, and what may change: look and controls; numbers and rules; "
            "who decides what; features cut or merged; earlier decisions, by name",
            "Ask even when a file or your own caution sets a limit",
            "**Side effect** - the change also moves something they will feel (difficulty, time, cost): "
            "back to the original, as now, or let it move",
            "**Landing** - where it goes and who gets it: a copy to try, the real or the published one",
            "Your own design forks come last",
            "Let the user pick several where answers combine",
            "include today's way, mark your recommendation",
            "at most six lines, each \"this (or that)\": how you read a word, "
            "what else you settled that they could want otherwise, what stays as it is",
            "show two or three small sketches",
            # how it is asked
            "Leave out parts 4 and 5 and start in the same turn when: "
            "- nothing is left for the user to decide; or "
            "- the user is leaving and wants the result later",
            "keep their earlier decisions, and name a stopping point",
            "what stays undone because it needs permission",
            "put every question in one dialog and parts 1-3 in the text before it",
            "Do not switch modes to obtain a question tool",
            # what the answer allows
            "The answer starts the work; do not ask for another confirmation. "
            "Only a screen's picture, below, still needs its own yes",
            # A screen is drawn, compared by someone new, and approved (ADR 0022).
            "A picture comes before the build when the work adds, moves, or removes something "
            "the user sees or presses on a screen",
            "over the screen they have today, with their real content, for each device they use, "
            "in a form they can open where they are",
            "a sketch in a message is not one",
            "Where a button sits, where a thing opens, how one gets back: draw two or three ways "
            "side by side unless their words settle it. The way they named comes first; "
            "no adviser picks",
            # Codex starts a second agent only where a text asks for a "sub-agent".
            "**Have it compared once** by a new sub-agent without this conversation's history",
            "the user's side only: their words in full, their pictures, the answers they picked, "
            "earlier decisions; not your reasons",
            # Asked whether a mockup was clear, reviewers passed one that the user sent back.
            "Ask what differs, what nobody asked for, and what their words leave open; "
            "not whether it is clear",
            # Nothing that differs is left out, and a bare yes has one meaning.
            "Correct what their words settle. Open the message with all that is left, "
            "weightiest first, the first four as questions with your pick marked, "
            "however good your reason; if nothing differs, or nobody could compare, say so first",
            "until the person, not an adviser or agent, says yes; then build that and nothing else",
            # "What they approved before" also named an old decision, and "a repair" a moved button.
            "An approved picture needs no new one; putting back what broke, or only a word or "
            "colour they named, needs neither picture nor comparison",
            "Working for another agent, build the approved picture you were given; "
            "given none, draw one and send it up",
            "Told not to wait, skip the picture but not the comparison, and put the "
            "differences first in the report",
            "A question back, an objection, or \"wait\" is not an answer: respond, and do not start",
            "For a question the reply skips, take your recommendation",
            "puts a document, a plan, or a mockup before the build, show it and wait for "
            "the yes; when it asks for nothing more, stop there",
            "In Plan Mode an answer continues planning only and never authorizes implementation",
            "If the caller has fixed its own confirmation choices, use those",
            "hard to undo, leaves this machine, costs money, or touches real data, even when the goal is approved",
            "Silence and preselection are not an answer",
            "Leave anything that needs permission undone",
            # how the work goes and ends
            "only when the user or the project asks for it",
            "run the full suite once at the end",
            "A check the project requires for completion still runs",
            "one scene: where the user opens it and on which device, what they do, "
            "and what must appear",
            "Make the first real use of the joined result yourself; a worker's report is a claim",
            # speed cuts repeats, never the first real use
            "Asked for speed or fewer checks, cut these repeats, never the picture, "
            "the comparisons, or the real use",
            "Passing tests do not finish work the user will open: the user is never the first to use it",
            "Before they get it, use it as they will: on each device they use, "
            "with their real content, in every place the change reaches, and back out",
            # A search for a word passed while the screen was wrong (ADR 0022).
            "Script many places, but look at each screen: finding a word is not looking",
            "Fix what fails there first, however old the cause",
            "Have the finished screens compared the same way, with the approved picture, "
            "and correct what differs before going live",
            "A narrow browser window is not their phone; a picture or stand-in test is not a press",
            # Told only "the install folders", a session searched the whole disk and gave up.
            "A missing command is not a missing tool: look in the install folders, "
            "`%LOCALAPPDATA%` and its `Programs` included, "
            "else set one up (an emulator, a test copy) and go on",
            "**Did:** the action, and where",
            "**Not checked:** what you could not verify or set up, and why. "
            "If nobody could use it on their device, say so first; keep a way back",
        ):
            self.assertIn(phrase, normalized_skill)
        for plugin_specific_handoff in (
            "`design-architecture`",
            "`spec`",
            "`prepare-execute`",
            "`execute`",
        ):
            self.assertNotIn(plugin_specific_handoff, skill)
        self.assertLessEqual(
            len(skill.split()),
            1470,
            "deep-interview should strengthen reasoning by restructuring, not prompt bloat",
        )
        for phrase in (
            "exactly one question",
            "one question at a time",
            "show it once",
            "Confirm and proceed",
            "stress-test mode",
            "docs/interviews",
            "references/context-format.md",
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
            self.assertIn("in one message", metadata)
            self.assertIn("consequential blind spots", metadata)
            self.assertIn("each with a recommendation", metadata)
            self.assertIn("My answer starts the work in ordinary mode", metadata)
            self.assertIn("continues planning in Plan Mode", metadata)
            self.assertNotIn("one question at a time", metadata)
            self.assertNotIn("stress-test", metadata)

        manifest = json.loads(
            (REPO_ROOT / "project-kit" / "v5.16.4" / "manifest.json").read_text(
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
        self.assertTrue((REPO_ROOT / "project-kit" / "v5.16.4" / "manifest.json").is_file())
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
        self.assertIn("Do not add a second architecture manifest", decision)
        self.assertFalse((REPO_ROOT / "architecture-check.json").exists())
        self.assertFalse((REPO_ROOT / "scripts" / "architecture-check.py").exists())

    def test_retired_harness_chain_is_stated_in_every_authority(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        manifest = json.loads(
            (REPO_ROOT / "project-kit" / "v5.16.4" / "manifest.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            (12, 10, 3),
            tuple(len(manifest[group]) for group in ("skills", "contracts", "tools")),
        )
        self.assertNotIn("chain", json.dumps(manifest))

        setup = text("docs", "reference", "setup-contract.md")
        for phrase in (
            "exactly as 5.2 to 5.15 wrote them",
            "A handler that somebody extended, every other handler of the same event or group, "
            "and a host file that never names the runtime stay as they are",
            "the kit is complete, and the same command can be run again",
            "closes a run that had not finished as `NEEDS_REAPPROVAL` and says so",
            "answers `{}`",
        ):
            self.assertIn(phrase, setup)
        verification = text("docs", "reference", "verification-contract.md")
        for phrase in (
            "carries no binding of the harness chain",
            "It never says that somebody reviewed the work",
            "One bounded lock keeps that state consistent",
            "The completion hook reads state and takes no lock",
        ):
            self.assertIn(phrase, verification)
        architecture = text("docs", "reference", "architecture.md")
        self.assertIn("0020-retire-the-harness-chain.md", architecture)

        decision = text("docs", "decisions", "0020-retire-the-harness-chain.md")
        self.assertIn("Nothing the chain left behind can complete a feature", decision)
        for number in ("0003", "0011", "0013", "0014", "0016", "0017"):
            record = next((REPO_ROOT / "docs" / "decisions").glob(f"{number}-*.md"))
            with self.subTest(record=record.name):
                self.assertIn(number, decision)
                self.assertIn(
                    "0020-retire-the-harness-chain.md",
                    record.read_text(encoding="utf-8")[:600],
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
        # The body is loaded rarely; the description is in every session.
        description = next(
            line for line in skill.splitlines() if line.startswith("description: ")
        )
        self.assertIn(
            "Before work the user will open or run goes live or is called done, be the first to use "
            "it as they will: on their device (find or set up an emulator or a test copy), in every "
            "place it changed, beyond passing tests, even when asked for speed or fewer checks. "
            "Report what was checked, done, seen, and not checked",
            description,
        )
        for phrase in (
            "latest substantive natural-language user message",
            "explicit language instruction overrides inference",
            "too short or genuinely mixed",
            "The whole message follows it, the closing question included",
            "Ignore code, commands, paths, identifiers",
            "Result report",
            "Report on something the user will open or run",
            "**Checked:** the exact page, file, or build",
            "**Not checked:** what was not verified, and why",
            "Use the result first when safe",
            "**Did:** the action, and where",
            "Passing tests are not a sight of the result, nor is one place of all, "
            "or a narrow browser window of a phone",
            "A missing command is not a missing tool: search the install folders, "
            "`%LOCALAPPDATA%` and its `Programs` included, then set one up",
            "Failing that, say first that nobody has seen it work",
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
            510,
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
                / "v5.16.4"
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
            REPO_ROOT / "project-kit" / "v5.16.4" / "manifest.json"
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
        self.assertIn("`--no-reuse`", execute)
        self.assertIn("Never add, narrow, or remove a `reuse` declaration", execute)
        self.assertNotIn("rerun the complete verification set", execute)
        self.assertIn("Start from a broad selection", prepare)
        self.assertIn("Never infer a `reuse` declaration", setup)
        for skill in (execute, prepare, setup):
            self.assertIn("reuse", skill)

    def test_pinned_history_declaration_rules(self) -> None:
        for path, heading in (
            ("docs/reference/plan-contract.md", "### Declaring Reuse"),
            ("docs/reference/verification-contract.md", "## Content-Bound Check Reuse"),
            ("docs/reference/architecture.md", "## Workflow And Data Flow"),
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

        for path, pointer in (
            ("skills/prepare-execute/SKILL.md", "the pin rules under **Declaring Reuse** in the plan contract"),
            ("skills/setup/SKILL.md", "the pin rules in `verification-contract.md`"),
        ):
            with self.subTest(path=path):
                text = " ".join((REPO_ROOT / path).read_text(encoding="utf-8").split())
                self.assertIn("A check that reads Git history follows " + pointer, text)
                self.assertNotIn("full-length hexadecimal object name", text)

    def test_strict_path_is_requested_and_kept_small(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split())

        for path in (("skills", "spec", "SKILL.md"), ("docs", "reference", "spec-contract.md")):
            with self.subTest(path=path):
                body = text(*path)
                self.assertRegex(body, r"when the user or the project asks for")
                self.assertRegex(body, r"[Aa]bout twelve is a full feature")
                self.assertRegex(body, r"a check that already passed is not a criterion")
        for path in (("skills", "prepare-execute", "SKILL.md"), ("docs", "reference", "plan-contract.md")):
            with self.subTest(path=path):
                body = text(*path)
                self.assertIn("One check may prove several criteria", body)
                self.assertRegex(body, r"nothing in this work can change (?:its result)?|result nothing in this work can change")
                self.assertIn("A regression check is not one of these", body)
                self.assertIn("Link background instead of copying it", body)
        execute = text("skills", "execute", "SKILL.md")
        self.assertIn("While editing, run only the tests that cover the change", execute)
        self.assertIn("every declared and required check still runs or is carried by `reuse`", execute)
        self.assertIn("Setup ends there.", text("skills", "setup", "SKILL.md"))

    def test_wrap_up_is_implicit_plugin_only_and_changes_nothing_before_a_yes(self) -> None:
        skill_root = REPO_ROOT / "skills" / "wrap-up"
        skill = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        normalized = " ".join(skill.split())
        metadata = (skill_root / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertNotIn("disable-model-invocation", skill)
        self.assertIn("allow_implicit_invocation: true", metadata)
        self.assertIn("$ezpowers:wrap-up", metadata)
        self.assertFalse((skill_root / "agents" / "project-openai.yaml").exists())
        for phrase in (
            "세션 마무리해줘",
            "Stop only what this session started",
            "Commit, push, deploy, or delete only when the user already asked for it",
            "Keep at most three that will matter again",
            "**Instead of**, **Do**, **Why**",
            "Update the entry that already covers the point; do not add a second one",
            "Save it all the same",
            "when it fails, say so in one line and skip it",
            "only when `last_change.result` is `worse` or `about the same`",
            "Never save secrets, personal data, or pieces of the conversation",
            "Nothing worth keeping is a normal result",
            "make at most one offer",
            "Skip anything listed in `declined`",
            "Change nothing before a yes, and never the files of an installed plugin",
            "scripts/session-review.py report",
            "scripts/session-review.py record",
        ):
            self.assertIn(phrase, normalized)
        self.assertLessEqual(len(skill.split()), 600)
        self.assertTrue((REPO_ROOT / "scripts" / "session-review.py").is_file())
        manifest_text = (REPO_ROOT / "project-kit" / "v5.16.4" / "manifest.json").read_text(encoding="utf-8")
        self.assertNotIn("wrap-up", manifest_text)
        self.assertNotIn("session-review", manifest_text)
        privacy = " ".join((REPO_ROOT / "PRIVACY.md").read_text(encoding="utf-8").split())
        self.assertIn("`scripts/session-review.py`", privacy)
        self.assertIn("It never stores conversation text or command lines", privacy)
        self.assertIn("check commands, hooks, project folders, and titles of questions", privacy)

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

        verification = text("docs", "reference", "verification-contract.md")
        self.assertIn("does not replace machine evidence", verification)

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
                "Report an outcome no check can observe even then to the user "
                "instead of replacing it with a weaker check"
            ),
        ):
            self.assertIn(phrase, prepare_skill)

        plan_contract = text("docs", "reference", "plan-contract.md")
        for phrase in (
            "Bind every visual and interaction criterion to a real check",
            (
                "An outcome that no check can observe even then is "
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
        ):
            self.assertIn(phrase, execute_skill)

    def test_every_session_is_shown_the_two_rules(self) -> None:
        # A skill's description did not carry the first rule: none of 28 sessions
        # that edited a file, committed, or pushed had loaded the skill (ADR 0021).
        raw = (REPO_ROOT / "hooks" / "first-use.txt").read_text(encoding="ascii")
        shown = " ".join(raw.split())
        for phrase in (
            "the user gets what they asked for, and is never the first to use it",
            # the picture comes before the screen (ADR 0022)
            "Before you add, move, or remove anything they see or press on a screen, "
            "show a picture they can open, drawn over today's screen on each device they "
            "use, with real content, and wait for their yes",
            "Where a button sits or a thing opens is theirs to pick: draw two or three "
            "ways unless their words settle it",
            # Codex starts a second agent only where a text asks for a "sub-agent".
            "Before you first show it, have one new sub-agent, without this conversation's "
            "history, compare it with their exact words, pictures, answers, and earlier "
            "decisions, not your reasons",
            "Correct what their words settle. Open your message with what is left, weightiest "
            "first, as questions with your pick marked, however good your reason; if nobody "
            "could compare it, say so first",
            "Build only what they approved, and have the screens compared the same way "
            "before they go live",
            "The yes is the person's: working for another agent, build the approved picture "
            "you were given; given none, draw one and send it up",
            "An approved picture needs no new one; putting back what broke, or only a word or "
            "colour they named, needs neither picture nor comparison",
            "If the person said not to wait, skip the picture but not the comparison, and put "
            "the differences first in the report",
            # the first real use comes before the user's (ADR 0021)
            "Before anything they will open or run goes live, replaces what they have, "
            "or is called done, use that exact version yourself as they will: on each "
            "kind of device they use, with real content, in every place the change "
            "reaches, and back out, looking at each screen",
            "Fix what fails there first, however old the cause",
            "Asked for speed or fewer checks, cut repeated checks, never the above",
            "Tests, a script that finds a word, the code run outside its app, a narrow "
            "browser window, or one place out of many are not this use",
            "A missing command is not a missing tool: look in the install folders (on "
            "Windows %LOCALAPPDATA% and its Programs), else set one up (an emulator, a "
            "test copy) and go on",
            "If nobody could use it there, say that first and keep a way back",
        ):
            self.assertIn(phrase, shown)
        # Every session pays for it, also after each compaction.
        self.assertLessEqual(len(shown.split()), 365)

    def test_the_user_is_never_the_first_to_use_a_screen(self) -> None:
        def text(*parts: str) -> str:
            return " ".join(
                REPO_ROOT.joinpath(*parts).read_text(encoding="utf-8").split()
            )

        spec_skill = text("skills", "spec", "SKILL.md")
        spec_contract = text("docs", "reference", "spec-contract.md")
        prepare_skill = text("skills", "prepare-execute", "SKILL.md")
        plan_contract = text("docs", "reference", "plan-contract.md")
        for guidance in (spec_skill, spec_contract):
            self.assertIn(
                "every user flow on a screen one `e2e` criterion with "
                "`integration: true` for its real use: open it where the user "
                "will, act, and go back. Never leave that use to the user.",
                guidance,
            )
        # A test with a stand-in passed while going back stopped the real app (ADR 0021).
        for guidance in (prepare_skill, plan_contract):
            for phrase in (
                "For each user flow, at least one check drives the running "
                "product on the kind of device the user has: open, act, go back",
                "A render test with a stand-in, a gallery picture, or a server "
                "call is not that check",
                "A missing command is not a missing tool: look in the install "
                "folders, `%LOCALAPPDATA%` and its `Programs` included, and when "
                "there is none, setting one up (an emulator, a test copy) is the "
                "first task",
                "never end a plan with a checklist for the user",
            ):
                self.assertIn(phrase, guidance)
        self.assertIn(
            "Fewer checks never means leaving out the real use of a screen",
            plan_contract,
        )
        # The rollout split must not carry the first real use out of the build.
        for guidance in (spec_skill, spec_contract, prepare_skill, plan_contract):
            self.assertIn(
                "For a screen a person uses, an emulator or a test copy comes "
                "before deployment, so its real use stays in the build plan.",
                guidance,
            )
        self.assertIn(
            "on the real running system with the host's own means, through the "
            "surface the user touches, on their kind of device, in every changed "
            "flow and back out, and before it replaces what they are using",
            text("skills", "execute", "SKILL.md"),
        )
        self.assertIn(
            "a symptom seen in an app is gone in that app too: repeat the user's "
            "steps there, on their kind of device; a test with a stand-in does "
            "not show it, and asking the user to try is not a check;",
            text("skills", "diagnose", "SKILL.md"),
        )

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
        self.assertIn("12 project skills", guide)
        self.assertIn("../project-kit/v5.16.4/manifest.json", guide)
        kit_skills = json.loads(
            (REPO_ROOT / "project-kit" / "v5.16.4" / "manifest.json").read_text(encoding="utf-8")
        )["skills"]
        for stated in (
            f"플러그인의 {len(expected)}개 스킬",
            f"플러그인: {len(expected)}개",
            f"프로젝트 키트: {len(kit_skills)}개",
            f"나머지 {len(kit_skills)}개 스킬",
        ):
            self.assertIn(stated, guide)
        self.assertNotIn("v5.2.0/manifest.json", guide)

    def test_plugin_manifests_expose_the_same_version_and_current_workflow(self) -> None:
        claude = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        marketplace = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        codex = json.loads((REPO_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude["version"], "5.16.4")
        self.assertEqual(marketplace["plugins"][0]["version"], "5.16.4")
        self.assertTrue(codex["version"].startswith("5.16.4+codex."))
        combined = json.dumps([claude, marketplace, codex])
        self.assertIn("deep-interview", combined)
        self.assertIn("execute", combined)
        self.assertIn("wiki", combined)
        self.assertIn("wrap-up", combined)
        self.assertNotIn("harness-chain", combined)
        self.assertIn("diagnose", combined)
        self.assertIn("explain-with-evidence", combined)
        self.assertIn("codebase-design", combined)
        self.assertIn("improve-codebase-architecture", combined)
        self.assertNotIn("choice-execute", combined)


if __name__ == "__main__":
    unittest.main()
