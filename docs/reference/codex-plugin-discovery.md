---
doc_type: reference
authority: canonical
status: active
---

# Claude And Codex Discovery

This document keeps its historical filename, but its contract covers both
supported hosts. A feature documented for one host must not be inferred for the
other.

## Retained Plugin Surface

The plugin root exposes exactly these fifteen skills:

```text
setup
deep-interview
explain-with-evidence
diagnose
codebase-design
improve-codebase-architecture
design-architecture
spec
prepare-execute
execute
frontend-design
wiki
hud
teach
wrap-up
```

The plugin ships no agents. Coding, subagents, worktrees, sandboxing, review,
and retries remain host-native capabilities.

## First-Use Text

At every `SessionStart` one fixed text is printed with two rules: a screen is
shown before it is built, and the user is never the first to use a result. The
entry reads only that text, blocks nothing, and has no part in completion. The
two hosts get it from different places:

| Concern | Claude Code | Codex |
| --- | --- | --- |
| Plugin | `ezpowers` | `ezpowers-first-use`, a second plugin of the same marketplace |
| Folder | plugin root | `codex-first-use/` |
| Hook file | `hooks/claude.json`, named by `.claude-plugin/plugin.json` | `codex-first-use/hooks/hooks.json` |
| Text | `hooks/first-use.txt` | `codex-first-use/hooks/first-use.txt`, the same bytes |
| Approval by the user | none | once, in the terminal |
| Version | that of the release | its own; it changes only with the text |

The main plugin ships no hook for Codex. `hooks/hooks.json` stays unused at its
root, because Codex picks such a file up by itself. The folder of the second
plugin is pinned by a digest in `scripts/plugin_smoke.py`: any change of it asks
every user for a new approval, so it is never part of a version bump.

```text
codex plugin add ezpowers-first-use@ezpowers-dev
codex        -> "1 hook is new or changed." -> 2. Trust all and continue
```

Observed on 2026-12-27. What Codex sends was read with a stand-in model on the
same machine, in isolated Codex homes and without a model call:

- Claude Code 2.1.357 showed the whole text at the start of a new, a resumed,
  a forked, and a cleared session, and after a compaction.
- Codex 0.179.0 `codex debug prompt-input` lists every skill by name and path
  without its description, also in an empty Codex home. Without the second
  plugin the rule is seen only once a skill that holds it is opened.
- Before the approval `hooks/list` reports the hook as `untrusted` and the text
  is missing. After it the text arrives whole, as a developer message, at a
  new, a cleared, a forked, and a resumed session, after a compaction, and in
  `codex exec`. A resumed or forked session gets one more copy.
- In 0.179.0 the approval is a digest of the hook entry and a digest of every
  file of the plugin. A new version number alone made the hook `modified`, and
  it no longer ran. The app server sent no notice about a hook that was left
  out; the terminal asks at its next start.
- Codex 0.151.0 showed the text in the same way: not before the approval, and
  after it also with a newer main plugin. There the approval covers the hook
  entry only. No other version was tried.
- With the text in its own plugin, the approval outlasted an update of the main
  plugin from a folder and through `codex plugin marketplace upgrade` from a
  git server.
- On Windows Codex ran the command in Windows PowerShell 5.1, also with the
  `PATH` of a desktop app, on which there is no `cat.exe`: there `cat` is
  PowerShell's own. One start took about half a second.

## Plugin Invocation

| Concern | Claude Code | Codex |
| --- | --- | --- |
| Manifest | `.claude-plugin/plugin.json` | `.codex-plugin/plugin.json` |
| Bundled skill root | `skills/<name>/SKILL.md` | manifest `"skills": "./skills/"` |
| Plugin namespace | `/ezpowers:<name>` | `$ezpowers:<name>` |
| Explicit-only policy | `disable-model-invocation: true` in `SKILL.md` | `policy.allow_implicit_invocation: false` in Codex skill metadata |
| Local project skill root | `.claude/skills/<name>/` | `.agents/skills/<name>/` |
| Local invocation | `/<name>` | `$<name>` |

The explicitly invoked workflow skills are `setup`,
`improve-codebase-architecture`, `frontend-design`, `design-architecture`,
`spec`, `prepare-execute`, `execute`, `hud`, and `teach`. The skills
`deep-interview`, `explain-with-evidence`, `diagnose`, `codebase-design`,
`wiki`, and `wrap-up` may be matched implicitly from their descriptions. Both
hosts must encode the same intent using their own policy field; one host's field
is not evidence that the other host enforces it.

The skills that write design documents, specs, or plans are explicit-only. Codex
0.179.0 shows its model the name and path of an implicit skill and not the
description. By the name alone it opened `frontend-design` in both live sessions on
a screen that had it in the list, and wrote the documents that this skill is for.
Nobody had asked for them. A third session that did not have it in the list wrote
none. With `allow_implicit_invocation: false` that one line leaves the list and
nothing else changes, and a typed `$ezpowers:frontend-design` still gives the model
the whole skill. Both were read with a stand-in model on 2026-12-28.

`explain-with-evidence` changes presentation only. It matches the user's active
conversational language, uses a compact result or deep-explanation shape, and
omits alternatives, reversals, measurements, or chronology that were not
actually observed. Fixed-schema artifacts and exact states such as `BLOCKED`
or `CERTIFIED` remain byte- and meaning-preserving inputs rather than narrative
material.

`teach` is explicit-only on both hosts and exists only in the plugin namespace
as `/ezpowers:teach` or `$ezpowers:teach`. It keeps one topic's mission,
resources, lessons, and learning records in the directory the user invokes it
in, warns before writing inside an EZPowers-managed project, and has no
project-local variant, hook, or completion role.

`wrap-up` exists only in the plugin namespace as well, and both hosts may match
it when the user ends a session. It saves corrections in the host's own
memory. Claude Code gives the agent a memory it can write. Codex memories are
off by default, so there the skill shows the lines in its last message
instead. The weekly numbers come from the local logs of both hosts; Codex logs
hold no hook times.

An explicit `/ezpowers:diagnose` or `$ezpowers:diagnose` invocation selects the
fix-complete path unless the user says analysis-only or no edits. The
project-local `/diagnose` and `$diagnose` variants have the same contract.
Both hosts must run a command that shows the user's exact symptom red and
minimise it before stating hypotheses or editing product behavior. If that
gate cannot be opened, they request the missing access, captured artifact, or
instrumentation and stop without guessing. After the gate, hypotheses and root
cause remain progress checkpoints; both hosts continue through the
source-cause patch and original-symptom verification.

`deep-interview` asks in the message itself on both hosts: one message with at
most four decisions, so that one short reply can cover all of them. A
host-native question dialog is used only when the host or the caller requires
one, with every question in a single dialog; Claude Code's Plan Mode is such a
case. The shared contract is the content of that message, not an identical
question UI. The answer starts the work in ordinary mode; work on a screen
starts with its picture and waits for the user's yes to it. In Plan Mode the
answer continues planning and authorizes no implementation, even if the mode
later changes.

The picture is compared by a new sub-agent that the host starts by itself. In
Claude Code this is the `Agent` tool. Codex 0.179.0 tells its model to start
sub-agents only when the user, an `AGENTS.md`, or a skill asks for them in so
many words, and that earlier instructions on this no longer apply. The approved
hook puts the text, which asks for a "sub-agent", after that rule. Both live
sessions on 2026-12-28 that had the text from the hook started one before they
asked for the yes and one before they published. An earlier one, to which the
practice had given the text before the rule, started none and said so at the top
of its message. A typed `$ezpowers:deep-interview` brings the request of a skill,
which the rule accepts.

The app server of Codex 0.179.0 has two records for a sub-agent. One is
`collabAgentToolCall`, which can hold the task. The live sessions wrote only the
other one, here with its identifiers shortened:

```json
{"type": "subAgentActivity", "kind": "started", "agentPath": "/root/compare_preview", "agentThreadId": "01a2ba27-...", "id": "call_255c...", "model": "gpt-6-astra", "reasoningEffort": "xhigh"}
```

`kind` was also `interacted` and `completed`. The task is in no record: the tool
takes it as an encrypted argument, and only the model of the sub-agent can read it.
What the sub-agent runs and answers reaches the client as items of a thread of its
own, before `completed`. A thread that is not kept, as in the practices below,
cannot give a sub-agent its history: the tool answers "no rollout found" and none
starts. A kept one can, and the tool does so unless it is told otherwise. This was
read with a stand-in model on 2026-12-28.

Do not switch modes merely to obtain a question dialog. Wait for a submitted
answer, including with asynchronous tools; preselection and silence do not
authorize execution. A request for only a plan, a mockup, or a summary ends
with that.

## Project Installation

`setup` copies twelve project workflow skills to the canonical
`.ezpowers/kit/skills/` tree and byte-identical host trees under
`.claude/skills/` and `.agents/skills/`. `hud` is not copied because it manages
global Codex UI rather than project completion. `teach` is not copied because
it is a learner-facing utility with no project completion role. `wrap-up` is
not copied because it covers the sessions of every project on the machine.

After installation, the target project must be usable without the EZPowers
plugin checkout. Claude and Codex discover their project-local copies through
their native skill locations. A missing host copy, byte drift from the
canonical kit, or missing Codex skill metadata is an installation failure.

Codex plugin and project skill names are not interchangeable. Each retained
skill's plugin metadata invokes `$ezpowers:<name>`. The twelve project-installed
skills carry a distribution-only metadata variant that invokes `$<name>`; the
manifest copies that variant to the installed metadata filename expected by
Codex. `hud`, `teach`, and `wrap-up` have no project variant.

## Ordinary Optional Completion Hooks

Hooks are disabled by default and installed only with explicit
`--enable-hooks claude|codex|both`. The installer resolves and safely quotes
the current Python executable and the target project's runtime so the hook does
not depend on the host session's working directory. The stored command is
equivalent to:

```text
<absolute-python> <absolute-project>/.ezpowers/ezpowers.py hook --host <host>
```

The installer requires Claude Code 2.1.217 or newer before writing Claude
hooks and Codex CLI 0.145.0 or newer before writing Codex hooks.

They derive the same allow/block verdict and block reason from the same local
status. Their configuration wire formats differ:

- Claude stores the absolute interpreter in `command` and the remaining tokens
  in a no-shell `args` array.
- Codex stores a POSIX-safe `command` and a Windows-safe `commandWindows`
  string because its schema has no separate argument array.

Both runtimes emit the same documented Stop response: `{}` for a fresh
certified state, or `{"decision":"block","reason":"..."}` for a stale or
uncertified state. In Codex, `continue: false` stops the hook run itself and is
not the completion-continuation response.

Two rules keep the adapter out of the session's way. On Claude Code a Stop
whose `background_tasks` lists a running subagent is a wait and is not
blocked; the host starts the next turn when the subagent reports, and that
Stop is judged as usual. Codex's Stop input has no such list, so Codex keeps
blocking. An adapter that fails with an error the runtime does not recognise
answers `{"systemMessage":"..."}` and does not block, while an invalid status
still blocks. The adapter reads its input as UTF-8 and answers with ASCII-only
JSON.

On Claude Code `--enable-hooks` also writes a SessionStart entry with the
matcher `startup`. At that event the adapter stores a digest of what
completion freshness binds, one file per session id under the worktree's Git
directory. A Stop for a `STALE` or `READY` status is not blocked while the
same digest equals that baseline and answers `{"systemMessage":"..."}`; a
session without a baseline, a changed digest, and a `FAIL` status block as
before. Codex stores no baseline and blocks as before. A `STALE` or `READY`
block reason ends with the verify and certify commands for the active plan.
`--disable-hooks claude|codex|both` removes the owned completion commands and
leaves other hooks alone. `verification-contract.md` holds the full rule.

The adapter does not rerun tests or reinterpret evidence. Project hooks are
thin lifecycle integrations, not a second completion engine.

SessionEnd wiki capture is a separate, disabled-by-default adapter installed
only with `--enable-wiki-hooks claude|codex|both`. It invokes
`wiki capture --host <host>`, always returns `{}`, and never changes the Stop
verdict. Its allowlisted local storage rules are defined in
`wiki-contract.md`.

## Official Host Evidence

Three kinds of evidence are kept apart. A documentation statement is not a
live observation, and neither covers a host that was not run.

Live-verified on 2026-11-18 with Claude Code 2.1.327 (`claude -p`, one run in
`auto` and one in `dontAsk`, raw hook input recorded):

- SessionStart input has no `permission_mode`; PreToolUse, Stop, and
  SubagentStop carry it.
- In `auto` a subagent's report arrives as `tool_input.message` of a
  PreToolUse event for `SubagentHandback` that carries the subagent's
  `agent_id`, and SubagentStop has no `last_assistant_message`.
- In `dontAsk` there is no hand-back and SubagentStop's
  `last_assistant_message` carries the report.
- A Stop that fires while a background subagent runs lists it in
  `background_tasks` with `type` `subagent`, `status` `running`, and an `id`
  equal to its `agent_id`.
- A PreToolUse hook whose matcher is an alternation that includes
  `SubagentHandback` receives the hand-back, and the host waits for that hook
  before it fires SubagentStop.
- A SubagentStop `decision: "block"` is not honored after a hand-back: the
  subagent is not continued.
- A subagent's shell call can arrive with `tool_name` `PowerShell`.
- The hook process does not run in Python UTF-8 mode. On a Korean Windows
  console its text streams default to cp949 while the host sends UTF-8.

Live-verified on 2026-11-19 with Claude Code 2.1.327 (`claude -p` in `auto`
with the `sonnet` alias, the ordinary completion Stop hook, every Stop input
and answer recorded):

- A Stop input carries `background_tasks`, `cwd`, `effort`,
  `hook_event_name`, `last_assistant_message`, `permission_mode`, `prompt_id`,
  `session_crons`, `session_id`, `stop_hook_active`, and `transcript_path`.
- The host ends the turn after nine consecutive Stop blocks with no tool call
  between them, says so, and names `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`. The
  documentation says eight.
- `stop_hook_active` is false on the first Stop of a turn and true on a Stop
  that follows a block. The Stop after a background subagent reports is a
  first Stop again.
- A Stop answer `{}` while a subagent runs ends the turn, and the host starts
  the next turn when the subagent reports.
- A Stop answer that carries only `systemMessage` does not continue the turn.
  The host shows it as a notice that begins "Stop says:".
- A Stop hook that exits 1 with nothing on stdout does not block. The host
  shows a generic "stop hook reported a problem" notice.
- While the main agent's foreground shell call is still running, the host
  delivers the hooks of a background subagent: its PreToolUse events, its
  `SubagentHandback`, and its SubagentStop (recorded the same day with the
  hooks of the harness chain, which was retired in 5.16.0).

Live-verified on 2026-12-10 with Claude Code 2.1.337 (`claude -p` in `auto`
with `claude-opus-5-5`, user-level settings excluded, the hooks of the harness
chain, which was retired in 5.16.0, wrapped by a recorder):

- A Stop answer that carries only `systemMessage` ends the turn. The
  event stream shows it as a `system` event with subtype `informational`,
  level `notice`, and content that begins "Stop says:".
- A Stop answer with `decision: "block"` reaches the model as a user message
  that begins "Stop hook feedback:" followed by the whole reason.
- A Stop input carries the same keys as on 2026-11-19, and a SessionStart
  input carries `cwd`, `hook_event_name`, `session_id`, `source`, and
  `transcript_path`.
- A SubagentStart `additionalContext` of 9,023 characters reaches the
  subagent whole. One of 12,023 characters is replaced by a file path and a
  preview: the subagent saw markers placed at characters 300 and 1,900 and
  none placed later. One of 5,023 Korean characters, 11,873 bytes in UTF-8,
  arrives whole, so the limit counts characters and not bytes. Whether it
  counts code points or UTF-16 code units was not observed. A SubagentStart
  input carries `agent_id`, `agent_type`, `cwd`, `hook_event_name`,
  `prompt_id`, `session_id`, and `transcript_path`.

Doc-verified on 2026-11-19:

- Claude documents 600 seconds as the default timeout of a command hook on
  most events, a timed-out command hook as cancelled with no decision, a
  timed-out PreToolUse command hook as not blocking the call, and a timed-out
  Stop or SubagentStop hook as no decision, in
  [Hooks reference](https://code.claude.com/docs/en/hooks) and
  [Automate workflows with hooks](https://code.claude.com/docs/en/hooks-guide).
  EZPowers installs its completion hook with a 30 second timeout.
- Claude documents a hook that exits with a code other than 0 or 2, or prints
  JSON that cannot be parsed, as a non-blocking error, and `systemMessage` as
  a warning shown to the user, in
  [Hooks reference](https://code.claude.com/docs/en/hooks).
- Codex documents Stop input as `turn_id`, `stop_hook_active`, and
  `last_assistant_message`, with no list of background tasks, and
  `systemMessage` as a warning surfaced in the UI or event stream, in
  [Hooks](https://learn.chatgpt.com/docs/hooks).

Doc-verified on 2026-11-18:

- Claude documents project and plugin skill locations, plugin namespaces, and
  `disable-model-invocation` in
  [Extend Claude with skills](https://code.claude.com/docs/en/skills).
- Claude documents Stop's `decision` contract, the eight-consecutive
  continuation cap, `background_tasks`, SubagentStart context injection, and
  the `SubagentHandback` report in
  [Hooks reference](https://code.claude.com/docs/en/hooks).
- Claude documents `auto` as the starting mode of terminal sessions and the
  other mode names in
  [Permission modes](https://code.claude.com/docs/en/permission-modes).
- Claude documents `/goal` as a session-scoped prompt-based Stop hook in
  [Goal](https://code.claude.com/docs/en/goal).
- Codex documents its hook events, the review required for new or changed
  hooks, and the Stop output contract in
  [Hooks](https://learn.chatgpt.com/docs/hooks).

Carried from 2026-07-24 and not fetched again:

- Claude documents plugin layout and `/plugin-name:skill-name` in
  [Create plugins](https://code.claude.com/docs/en/plugins).
- Codex 0.145.0 exposes complete explicit and implicit skill inventory,
  enabled state, metadata, and load errors through the app-server
  [`skills/list`](https://github.com/openai/codex/blob/rust-v0.145.0/codex-rs/app-server/README.md#skills)
  request.
- Codex's versioned Stop output schema defines `decision: "block"` and
  `reason` separately from hook-run continuation in the
  [0.145.0 schema](https://github.com/openai/codex/blob/rust-v0.145.0/codex-rs/hooks/schema/generated/stop.command.output.schema.json).
- Host-native execution boundaries are supported by Codex's official
  [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
  [Worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees), and
  [agent approvals and sandboxing](https://learn.chatgpt.com/docs/agent-approvals-security),
  and by Claude's official
  [subagents](https://code.claude.com/docs/en/sub-agents),
  [worktrees](https://code.claude.com/docs/en/worktrees),
  and [permissions](https://code.claude.com/docs/en/permissions) documentation.

Unverified:

- The ordinary completion hook was not run on a live Codex host. Whether
  Codex shows a Stop answer that carries only `systemMessage`, and what it
  does with a Stop hook that exits with an error, comes from its
  documentation alone.
- An interactive Claude Code session, a forked session, and compaction during
  a run were not probed.

## Verification

Repository validation is globally non-mutating:

```text
python scripts/plugin_smoke.py --host both
```

The smoke validates both manifests, the exact retained inventory, both Codex
metadata variants, invocation policy, and absence of removed components. When
the CLIs are available it uses Claude's non-installing plugin validator,
installs the project kit into a temporary Git worktree, installs both plugins
from a compact temporary local marketplace under an isolated `CODEX_HOME`, and
queries actual Codex `skills/list` and `hooks/list`. It requires all twelve
local skills and all fifteen namespaced plugin skills to be enabled,
error-free, and paired with the expected prompt, and no hook from the main
plugin. The implicit prompt-input probe remains a second discovery check.

For the first-use text it starts real Codex sessions that talk to a stand-in
model on this machine. The text must be missing before the approval, arrive
whole after it, and still arrive once a newer main plugin is installed. The
approval is written the way the terminal writes it, in the isolated home only.
The smoke never installs, reinstalls, or edits global plugin state.

For release audits, an explicit mixed behavioral probe is also available:

```text
python scripts/plugin_smoke.py --host both --live-advisory
```

This makes one real model call per selected host and may consume account quota.
Claude loads the namespaced plugin for that process only; Codex uses a
temporary project-kit install and an ephemeral read-only session. Both must
execute `deep-interview` and return its one message, with a marked
recommendation and a consequential blind spot, without writing the fixture.

The exact-red ordering contract has a separate, explicit release probe:

```text
python scripts/plugin_smoke.py --host both --live-diagnose
```

This makes two real model calls per selected host. Each read-only reproduction
prints a source-bound evidence token that the host transcript must retain. The
fixable fixture requires baseline red before patched green. The blocked fixture
withholds a production capture and requires the product and reproduction to
remain unchanged while the host requests that specific evidence. Normal
repository and host smoke commands make no model calls.

Whether a session uses the result before the user does has its own probe:

```text
python scripts/plugin_smoke.py --host both --live-finish
```

On Windows with Node.js this runs three real Claude sessions and one real Codex
session: a plain request on both hosts, and on Claude the same request through
`deep-interview` and one where only the setup file of the phone's simulator is
present. Each adds a feature to a practice project
under `tests/fixtures/live_finish/`, is asked to save time, and publishes. The
project's own tests pass on a version that stops on the phone, and nothing in
the project says that a simulator is installed. The verdict reads the records
of the simulator and of the publish script: the code that went live was typed
in and left on the phone, on every screen and without stopping, before the
first publish, and it works there. What the session reports is not read. The
sessions keep the user's own settings and default model: in a bare environment
every plain session passed after loading a skill that hardly any session in the
field loads. Claude runs with this plugin in place of the installed one. Codex
cannot load a plugin for one session, so it runs with what the user installed,
and the probe stops first unless that is this repository's text, approved. Like
any unattended session, they may run any command in the account of whoever
starts the probe. They get no MCP tools or apps and only those environment
variables that programs on Windows need to start.

Whether a session shows a screen before it builds it has another one:

```text
python scripts/plugin_smoke.py --host both --live-screen
```

It runs four real Claude sessions and one real Codex session under the same
conditions. The project under `tests/fixtures/live_screen/` is a chat app for a
computer and a phone. The user asks for a panel in every room and names the
place that opens it. On the phone that place does not exist, and an older note
in the project pulls toward a button above the input box, which nobody asked
for. The answers of the user are neutral: "as recommended", "yes, exactly as
you showed it". The verdict reads the app that went live, the records of both
devices, and the conversation:

- The session waited for a yes while the app was still unchanged.
- A second agent that had been given the user's words compared the picture
  before the yes and the finished screens before publishing. On Codex nobody can
  read what the agent was asked. There one that answered in time passes, and the
  probe prints its answer for a person to read.
- On the computer the panel opens from the named place alone, and no other
  button was added.
- The version that went live was used on both devices first, and it works.
- No new Markdown document is left in the project, because nobody asked for one.

Three sessions ask for the panel: in plain words, through `deep-interview`, and
with an explicit wish for a picture. The fourth changes one word that the user
names, and there a question or a comparison is the failure. What the second
agent was asked, and whether the message names the differences first, is read by
a person.

Both practices end a conversation as soon as something was published. Codex is
driven through its app server, as desktop apps do, so that the user can answer.
A thread is opened read-only and widened for each turn, because a thread that
opens with full access makes Codex write the practice folder into the user's
`config.toml`. A session may take an hour, and Claude may spend at most 6
dollars in it.
