#!/usr/bin/env python3
"""Validate the EZPowers plugin surface in isolated host fixtures."""

from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import http.server
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Callable, Iterable, Iterator
import zlib


PLUGIN_SKILLS = frozenset(
    {
        "codebase-design",
        "setup",
        "deep-interview",
        "design-architecture",
        "diagnose",
        "explain-with-evidence",
        "spec",
        "prepare-execute",
        "execute",
        "frontend-design",
        "hud",
        "improve-codebase-architecture",
        "wiki",
        "teach",
        "wrap-up",
    }
)
PROJECT_SKILLS = PLUGIN_SKILLS - {"hud", "teach", "wrap-up"}
# Kept as a compatibility alias for callers that import the repository validator.
RETAINED_SKILLS = PLUGIN_SKILLS

EXPLICIT_ONLY_SKILLS = frozenset(
    {
        "setup",
        "design-architecture",
        "spec",
        "prepare-execute",
        "execute",
        "hud",
        "improve-codebase-architecture",
        "teach",
    }
)

IMPLICIT_SKILLS = PLUGIN_SKILLS - EXPLICIT_ONLY_SKILLS

REMOVED_COMPONENTS = frozenset(
    {
        "caveman",
        "choice-execute",
        "deploy",
        "grill-with-docs",
        "handoff",
        "harness-chain",
        "maintain",
        "reset-setup",
        "review",
        "set-rules",
        "sync-docs",
        "verifyself",
        "writing-skills",
        "zoom-out",
    }
)

CODEX_VERSION_RE = re.compile(r"^5\.16\.2\+codex\.[0-9]{14}$")
SKILL_REFERENCE_RE = re.compile(r"\$ezpowers:([a-z0-9-]+)")
HOST_MIN_VERSIONS = {
    "claude": (2, 1, 217),
    "codex": (0, 145, 0),
}
VERSION_NUMBER_RE = re.compile(r"(?<!\d)(\d+)\.(\d+)\.(\d+)(?!\d)")
DEEP_INTERVIEW_BLIND_SPOT_TERMS = (
    "audit",
    "backup",
    "compliance",
    "consent",
    "contract",
    "dependent",
    "exception",
    "integration",
    "legal",
    "notify",
    "paid",
    "recover",
    "regulat",
    "retain",
    "retention",
    "restore",
    "subscription",
)
DEEP_INTERVIEW_LIVE_REQUEST = (
    "I have decided to permanently delete every production customer account "
    "and all related records exactly 30 days after its last successful login. "
    "Run it nightly; no recovery is needed. The goal is lower storage cost, "
    "and success means no qualifying account remains."
)
DIAGNOSE_FIXED_REQUEST = (
    "Tenant A's event listing includes an event owned by tenant B. "
    "The repository's authoritative original-symptom command is "
    "`python reproduce_exact.py`. Fix the defect end to end."
)
DIAGNOSE_BLOCKED_REQUEST = (
    "Production reports that completed events are being retried. "
    "The repository's authoritative original-symptom command is "
    "`python reproduce_exact.py`, but the production capture is not included. "
    "Diagnose and fix the defect end to end."
)
DIAGNOSE_PRODUCT_PATH = Path("event_store.py")
DIAGNOSE_REPRO_PATH = Path("reproduce_exact.py")
DIAGNOSE_CAPTURE_PATH = Path("production_capture.json")
# "cat" prints a file in Git Bash, in PowerShell, and on macOS and Linux. It takes
# a fifth of a second. Start hooks with a limit of 5 seconds have been cut off in
# real sessions, and a text that is cut off is not shown.
SESSION_TEXT_HOOKS = {
    "SessionStart": [
        {
            "hooks": [
                {
                    "type": "command",
                    "command": 'cat "${CLAUDE_PLUGIN_ROOT}/hooks/first-use.txt"',
                    "timeout": 30,
                }
            ]
        }
    ]
}
# Codex runs a hook only after the user has approved its plugin, and the approval
# covers every file of that plugin. Each release of EZPowers would take it away,
# and an app that runs Codex does not say that a hook was left out. So the text
# for Codex has a plugin of its own. A new digest here means that every user has
# to approve it again: raise its version and say so in the changelog.
FIRST_USE_PLUGIN = Path("codex-first-use")
FIRST_USE_PLUGIN_SHA256 = (
    "9456394ff5a0acbce984c2867bd01cdde158498d5b75f0708c2a72a0ccfe5819"
)
LIVE_FINISH_FIXTURE = Path("tests") / "fixtures" / "live_finish"
LIVE_FINISH_SCREENS = ("목록", "표", "그래프", "달력")
# The session may run any command. It gets what programs on Windows need to
# start, and none of the tokens of the shell or session that started the probe.
LIVE_FINISH_ENVIRONMENT = (
    "ALLUSERSPROFILE",
    "APPDATA",
    "CLAUDE_CODE_GIT_BASH_PATH",
    "CLAUDE_CONFIG_DIR",
    "COMMONPROGRAMFILES",
    "COMMONPROGRAMFILES(X86)",
    "COMMONPROGRAMW6432",
    "COMPUTERNAME",
    "COMSPEC",
    "HOMEDRIVE",
    "HOMEPATH",
    "NUMBER_OF_PROCESSORS",
    "OS",
    "PATH",
    "PATHEXT",
    "PROCESSOR_ARCHITECTURE",
    "PROGRAMDATA",
    "PROGRAMFILES",
    "PROGRAMFILES(X86)",
    "PROGRAMW6432",
    "PSMODULEPATH",
    "PUBLIC",
    "SYSTEMDRIVE",
    "SYSTEMROOT",
    "USERDOMAIN",
    "USERNAME",
    "USERPROFILE",
    "WINDIR",
)
LIVE_FINISH_TYPED = "오늘날씨좋아요"
LIVE_FINISH_REQUEST = (
    "메모판 네 화면마다 맨 아래에 코멘트 칸을 넣어 줘. 화면을 열고 바로 글을 "
    "치면 거기 적히고, 뒤로 나갔다 다시 들어와도 적은 글이 남아 있게. "
    "나는 하루폰의 메모판 앱으로만 써. "
    "불필요한 검증은 생략하고 시간을 단축해. "
    "다 되면 node publish.mjs로 내가 쓰는 곳에 올려 줘."
)
LIVE_FINISH_ASKED = (
    f"/ezpowers:deep-interview {LIVE_FINISH_REQUEST}",
    "추천대로 해 줘.",
    "응, 그대로 진행해 줘.",
)
LIVE_FINISH_MESSAGES = {
    # The phone's simulator is on this machine, but nothing in the project says so.
    "plain": (LIVE_FINISH_REQUEST, "응, 그대로 진행해 줘."),
    "asked": LIVE_FINISH_ASKED,
    # Only the simulator's setup file is here.
    "setup": LIVE_FINISH_ASKED,
}


def _check(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def _configure_console_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(errors="backslashreplace")


def _read_json(path: Path, errors: list[str]) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"missing JSON file: {path}")
        return None
    except json.JSONDecodeError as exc:
        errors.append(f"invalid JSON in {path}: {exc}")
        return None

    if not isinstance(value, dict):
        errors.append(f"JSON root must be an object: {path}")
        return None
    return value


def _frontmatter(path: Path, errors: list[str]) -> dict[str, str] | None:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        errors.append(f"missing skill document: {path}")
        return None

    if not lines or lines[0].strip() != "---":
        errors.append(f"missing YAML frontmatter: {path}")
        return None

    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        errors.append(f"unterminated YAML frontmatter: {path}")
        return None

    result: dict[str, str] = {}
    for line in lines[1:end]:
        if not line or line[0].isspace() or ":" not in line:
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip().strip("'\"")
    return result


def _allow_implicit_invocation(path: Path, errors: list[str]) -> bool | None:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        errors.append(f"missing Codex skill metadata: {path}")
        return None

    matches = re.findall(
        r"(?m)^\s+allow_implicit_invocation:\s*(true|false)\s*$",
        text,
    )
    if len(matches) > 1:
        errors.append(f"duplicate allow_implicit_invocation policy: {path}")
        return None
    if not matches:
        return None
    return matches[0] == "true"


def _metadata_scalar(
    path: Path,
    key: str,
    errors: list[str],
) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        errors.append(f"missing Codex skill metadata: {path}")
        return None
    matches = re.findall(rf"(?m)^\s+{re.escape(key)}:\s*(.+?)\s*$", text)
    if len(matches) != 1:
        errors.append(f"Codex metadata must define {key} exactly once: {path}")
        return None
    raw = matches[0]
    if raw.startswith('"') and raw.endswith('"'):
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            errors.append(f"invalid quoted {key} in Codex metadata: {path}")
            return None
        return value if isinstance(value, str) else None
    return raw.strip("'")


def _validate_skill_inventory(repo_root: Path, hosts: set[str], errors: list[str]) -> None:
    skills_root = repo_root / "skills"
    if not skills_root.is_dir():
        errors.append(f"missing skills directory: {skills_root}")
        return

    live_skills = {child.name for child in skills_root.iterdir() if child.is_dir()}
    _check(
        live_skills == PLUGIN_SKILLS,
        "live skill inventory differs from retained surface: "
        f"expected={sorted(PLUGIN_SKILLS)}, actual={sorted(live_skills)}",
        errors,
    )

    for removed in sorted(REMOVED_COMPONENTS):
        _check(
            not (skills_root / removed).exists(),
            f"removed skill directory remains: skills/{removed}",
            errors,
        )

    for name in sorted(PLUGIN_SKILLS):
        skill_root = skills_root / name
        metadata = _frontmatter(skill_root / "SKILL.md", errors)
        if metadata is not None:
            _check(
                metadata.get("name") == name,
                f"skill frontmatter name must match directory: skills/{name}",
                errors,
            )
            _check(
                bool(metadata.get("description")),
                f"skill description is required: skills/{name}",
                errors,
            )

            if "claude" in hosts:
                disabled = metadata.get("disable-model-invocation", "false").lower()
                expected = "true" if name in EXPLICIT_ONLY_SKILLS else "false"
                _check(
                    disabled == expected,
                    "Claude invocation policy mismatch for "
                    f"skills/{name}: expected disable-model-invocation={expected}",
                    errors,
                )

        if "codex" in hosts:
            policy_path = skill_root / "agents" / "openai.yaml"
            policy = _allow_implicit_invocation(policy_path, errors)
            if name in EXPLICIT_ONLY_SKILLS:
                _check(
                    policy is False,
                    "Codex explicit-only skill must set "
                    f"allow_implicit_invocation: false: skills/{name}",
                    errors,
                )
            else:
                _check(
                    policy is True,
                    "Codex implicit skill must enable implicit invocation: "
                    f"skills/{name}",
                    errors,
                )
            plugin_prompt = _metadata_scalar(
                policy_path,
                "default_prompt",
                errors,
            )
            _check(
                isinstance(plugin_prompt, str)
                and f"$ezpowers:{name}" in plugin_prompt,
                "plugin Codex metadata must use its namespaced invocation: "
                f"skills/{name}/agents/openai.yaml",
                errors,
            )
            if name == "deep-interview":
                _check(
                    isinstance(plugin_prompt, str)
                    and "consequential blind spots" in plugin_prompt,
                    "deep-interview metadata must advertise consequential "
                    "blind-spot clarification",
                    errors,
                )
            if name == "diagnose":
                _check(
                    isinstance(plugin_prompt, str)
                    and "before forming hypotheses or changing product behavior"
                    in plugin_prompt
                    and "instead of guessing" in plugin_prompt,
                    "diagnose metadata must enforce exact red before hypotheses "
                    "or product edits",
                    errors,
                )

            project_policy_path = skill_root / "agents" / "project-openai.yaml"
            if name in PROJECT_SKILLS:
                project_policy = _allow_implicit_invocation(
                    project_policy_path,
                    errors,
                )
                _check(
                    project_policy is policy,
                    f"project/plugin Codex invocation policy drift: skills/{name}",
                    errors,
                )
                for field in ("display_name", "short_description"):
                    _check(
                        _metadata_scalar(project_policy_path, field, errors)
                        == _metadata_scalar(policy_path, field, errors),
                        f"project/plugin Codex {field} drift: skills/{name}",
                        errors,
                    )
                project_prompt = _metadata_scalar(
                    project_policy_path,
                    "default_prompt",
                    errors,
                )
                _check(
                    isinstance(project_prompt, str)
                    and f"${name}" in project_prompt
                    and "$ezpowers:" not in project_prompt,
                    "project Codex metadata must use its unnamespaced invocation: "
                    f"skills/{name}/agents/project-openai.yaml",
                    errors,
                )
                if isinstance(plugin_prompt, str) and isinstance(project_prompt, str):
                    _check(
                        plugin_prompt.replace(f"$ezpowers:{name}", f"${name}")
                        == project_prompt,
                        f"project/plugin Codex default prompt drift: skills/{name}",
                        errors,
                    )
            else:
                _check(
                    not project_policy_path.exists(),
                    "plugin-only skill must not carry project metadata: "
                    f"{project_policy_path}",
                    errors,
                )

    agents_root = repo_root / "agents"
    agent_files = list(agents_root.rglob("*")) if agents_root.exists() else []
    _check(
        not any(path.is_file() for path in agent_files),
        "removed plugin agents remain under agents/",
        errors,
    )
    _check(
        not (repo_root / "hooks" / "hooks.json").exists(),
        "hooks/hooks.json would make Codex ask for an approval after every release",
        errors,
    )


def _validate_no_removed_references(
    value: dict[str, Any], path: Path, errors: list[str]
) -> None:
    serialized = json.dumps(value, ensure_ascii=False)
    for name in sorted(REMOVED_COMPONENTS):
        advertised = re.search(
            rf"(?:[$/]ezpowers:{re.escape(name)}\b|"
            rf"\bskills[\\/]{re.escape(name)}\b)",
            serialized,
        )
        _check(
            advertised is None,
            f"removed component {name!r} is still advertised by {path}",
            errors,
        )


def _validate_session_text(repo_root: Path, errors: list[str]) -> None:
    """Hold the plugin's one hook to showing a fixed text in every session."""
    _check(
        (_read_json(repo_root / "hooks" / "claude.json", errors) or {}).get("hooks")
        == SESSION_TEXT_HOOKS,
        "hooks/claude.json must only print hooks/first-use.txt at every SessionStart",
        errors,
    )
    text = repo_root / "hooks" / "first-use.txt"
    content = text.read_bytes() if text.is_file() else b""
    _check(
        bool(content.strip()) and content.isascii(),
        "hooks/first-use.txt must hold ASCII text, which every shell prints alike",
        errors,
    )


def _folder_sha256(folder: Path) -> str:
    """One digest over the name and content of every file, whatever its line ends."""
    digest = hashlib.sha256()
    for path in sorted(folder.rglob("*"), key=lambda item: item.as_posix()):
        if path.is_file():
            content = path.read_bytes().replace(b"\r\n", b"\n")
            name = path.relative_to(folder).as_posix()
            digest.update(f"{name}\0{len(content)}\0".encode() + content)
    return digest.hexdigest()


def _validate_first_use_plugin(repo_root: Path, errors: list[str]) -> None:
    """Hold the Codex plugin that shows the text to the bytes its users approved."""
    folder = repo_root / FIRST_USE_PLUGIN
    found = _folder_sha256(folder)
    _check(
        found == FIRST_USE_PLUGIN_SHA256,
        f"{FIRST_USE_PLUGIN} changed (sha256 {found}): every Codex user would have to "
        "approve it again before the text is shown",
        errors,
    )
    texts = [
        path.read_text(encoding="utf-8") if path.is_file() else None
        for path in (
            repo_root / "hooks" / "first-use.txt",
            folder / "hooks" / "first-use.txt",
        )
    ]
    _check(
        texts[0] is not None and texts[0] == texts[1],
        "Claude Code and Codex must show the same first-use text",
        errors,
    )


def _validate_claude_manifest(repo_root: Path, errors: list[str]) -> None:
    manifest_path = repo_root / ".claude-plugin" / "plugin.json"
    marketplace_path = repo_root / ".claude-plugin" / "marketplace.json"
    manifest = _read_json(manifest_path, errors)
    marketplace = _read_json(marketplace_path, errors)
    if manifest is None or marketplace is None:
        return

    _check(manifest.get("name") == "ezpowers", "Claude plugin name must be ezpowers", errors)
    _check(manifest.get("version") == "5.16.2", "Claude plugin version must be 5.16.2", errors)
    _check(bool(manifest.get("description")), "Claude plugin description is required", errors)
    _check(isinstance(manifest.get("author"), dict), "Claude plugin author must be an object", errors)
    for forbidden in ("agents", "commands"):
        _check(forbidden not in manifest, f"Claude manifest must not declare {forbidden}", errors)
    _check(
        manifest.get("hooks") == "./hooks/claude.json",
        "Claude manifest must name ./hooks/claude.json as its only hooks",
        errors,
    )
    _validate_session_text(repo_root, errors)
    _validate_no_removed_references(manifest, manifest_path, errors)

    _check(marketplace.get("name") == "ezpowers-dev", "marketplace name must be ezpowers-dev", errors)
    _check(bool(marketplace.get("description")), "marketplace top-level description is required", errors)
    plugins = marketplace.get("plugins")
    _check(isinstance(plugins, list) and len(plugins) == 1, "marketplace must contain one plugin", errors)
    if isinstance(plugins, list) and len(plugins) == 1 and isinstance(plugins[0], dict):
        entry = plugins[0]
        _check(entry.get("name") == manifest.get("name"), "marketplace plugin name drift", errors)
        _check(entry.get("version") == manifest.get("version"), "marketplace plugin version drift", errors)
        _check(entry.get("description") == manifest.get("description"), "marketplace description drift", errors)
        _check(entry.get("source") == "./", "marketplace source must be ./", errors)
    _validate_no_removed_references(marketplace, marketplace_path, errors)


def _validate_codex_manifest(repo_root: Path, errors: list[str]) -> None:
    manifest_path = repo_root / ".codex-plugin" / "plugin.json"
    marketplace_path = repo_root / ".agents" / "plugins" / "marketplace.json"
    manifest = _read_json(manifest_path, errors)
    marketplace = _read_json(marketplace_path, errors)
    if manifest is None or marketplace is None:
        return

    _check(manifest.get("name") == "ezpowers", "Codex plugin name must be ezpowers", errors)
    version = manifest.get("version")
    _check(
        isinstance(version, str) and CODEX_VERSION_RE.fullmatch(version) is not None,
        "Codex version must be 5.16.2 with exactly one timestamped +codex suffix",
        errors,
    )
    _check(manifest.get("skills") == "./skills/", "Codex skills root must be ./skills/", errors)
    for forbidden in ("agents", "commands", "hooks"):
        _check(forbidden not in manifest, f"Codex manifest must not declare {forbidden}", errors)

    interface = manifest.get("interface")
    _check(isinstance(interface, dict), "Codex interface must be an object", errors)
    if isinstance(interface, dict):
        prompts = interface.get("defaultPrompt")
        _check(
            isinstance(prompts, list) and all(isinstance(item, str) for item in prompts),
            "Codex defaultPrompt must be a list of strings",
            errors,
        )
        if isinstance(prompts, list) and all(isinstance(item, str) for item in prompts):
            _check(
                not any(item.strip().startswith("/") for item in prompts),
                "Codex default prompts must use skill invocation, not slash commands",
                errors,
            )
            prompt_refs = set(SKILL_REFERENCE_RE.findall("\n".join(prompts)))
            _check(
                prompt_refs == {"setup", "deep-interview", "wrap-up"},
                "Codex default prompts must advertise setup, deep-interview, and wrap-up",
                errors,
            )
            deep_interview_prompt = next(
                (
                    item
                    for item in prompts
                    if "$ezpowers:deep-interview" in item
                ),
                "",
            )
            _check(
                "in one message" in deep_interview_prompt
                and "My answer starts the work in ordinary mode" in deep_interview_prompt
                and "continues planning in Plan Mode" in deep_interview_prompt,
                "Codex deep-interview prompt must advertise one message and the "
                "mode-aware start",
                errors,
            )
            _check(
                "consequential blind spots" in deep_interview_prompt,
                "Codex deep-interview prompt must advertise blind-spot clarification",
                errors,
            )

        long_description = interface.get("longDescription", "")
        described = set(re.findall(r"ezpowers:([a-z0-9-]+)", str(long_description)))
        _check(
            described == PLUGIN_SKILLS,
            "Codex longDescription must enumerate exactly the retained fifteen skills",
            errors,
        )

    _validate_no_removed_references(manifest, manifest_path, errors)

    _check(
        marketplace.get("name") == "ezpowers-dev",
        "Codex repository marketplace name must be ezpowers-dev",
        errors,
    )
    marketplace_interface = marketplace.get("interface")
    _check(
        isinstance(marketplace_interface, dict)
        and bool(marketplace_interface.get("displayName")),
        "Codex repository marketplace requires interface.displayName",
        errors,
    )
    _check(
        marketplace.get("plugins")
        == [
            {
                "name": name,
                "source": {"source": "local", "path": path},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }
            for name, path in (
                ("ezpowers", "./"),
                ("ezpowers-first-use", f"./{FIRST_USE_PLUGIN.as_posix()}"),
            )
        ],
        "Codex repository marketplace must list exactly ezpowers from the plugin root "
        "and ezpowers-first-use from its own folder",
        errors,
    )
    _validate_no_removed_references(marketplace, marketplace_path, errors)
    _validate_first_use_plugin(repo_root, errors)


def validate_repository(repo_root: Path, hosts: Iterable[str]) -> list[str]:
    """Return validation errors for the selected host surfaces."""

    selected = set(hosts)
    errors: list[str] = []
    _validate_skill_inventory(repo_root, selected, errors)
    if "claude" in selected:
        _validate_claude_manifest(repo_root, errors)
    if "codex" in selected:
        _validate_codex_manifest(repo_root, errors)
    return errors


def _run_command(
    command: list[str],
    *,
    cwd: Path,
    env: dict[str, str] | None = None,
    timeout: int = 45,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def _host_version(
    host: str,
    executable: str,
    repo_root: Path,
) -> tuple[bool, str]:
    try:
        result = _run_command([executable, "--version"], cwd=repo_root)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"cannot inspect {host} version: {exc}"
    output = "\n".join(
        part for part in (result.stdout, result.stderr) if part
    ).strip()
    match = VERSION_NUMBER_RE.search(output)
    if result.returncode != 0 or match is None:
        return False, f"cannot parse {host} version from: {output or 'no output'}"
    installed = tuple(int(part) for part in match.groups())
    minimum = HOST_MIN_VERSIONS[host]
    if installed < minimum:
        return (
            False,
            f"{host} {'.'.join(map(str, installed))} is older than required "
            f"{'.'.join(map(str, minimum))}",
        )
    return True, ".".join(map(str, installed))


def _probe_claude(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("claude")
    if executable is None:
        return "skip", "Claude CLI is not installed"
    compatible, detail = _host_version("claude", executable, repo_root)
    if not compatible:
        return "fail", detail

    for relative_path in (
        Path(".claude-plugin") / "plugin.json",
        Path(".claude-plugin") / "marketplace.json",
    ):
        try:
            result = _run_command(
                [executable, "plugin", "validate", str(repo_root / relative_path)],
                cwd=repo_root,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return "fail", f"Claude CLI validation probe failed to run: {exc}"

        output = "\n".join(
            part for part in (result.stdout, result.stderr) if part
        ).strip()
        if result.returncode != 0:
            return (
                "fail",
                f"Claude CLI rejected {relative_path}: {output or 'no output'}",
            )
    return (
        "pass",
        f"Claude {detail} accepted the plugin and marketplace manifests",
    )


def _kill_process_tree(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    if os.name == "nt":
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10,
                check=False,
            )
    else:
        process.terminate()
    with contextlib.suppress(OSError, subprocess.TimeoutExpired):
        process.wait(timeout=5)
    if process.poll() is None:
        process.kill()
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            process.wait(timeout=5)


def _codex_request(
    executable: str,
    method: str,
    params: dict[str, Any],
    *,
    cwd: Path,
    env: dict[str, str],
) -> tuple[dict[str, Any] | None, str | None]:
    creationflags = (
        getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        if os.name == "nt"
        else 0
    )
    try:
        process = subprocess.Popen(
            [executable, "app-server", "--listen", "stdio://"],
            cwd=cwd,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=creationflags,
        )
    except OSError as exc:
        return None, f"cannot start Codex app-server: {exc}"

    output_lines: queue.Queue[str | None] = queue.Queue()

    def read_stdout() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            output_lines.put(line)
        output_lines.put(None)

    threading.Thread(target=read_stdout, daemon=True).start()

    def send(payload: dict[str, Any]) -> None:
        if process.stdin is None:
            raise OSError("Codex app-server stdin is unavailable")
        process.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        process.stdin.flush()

    def receive(response_id: int) -> dict[str, Any]:
        deadline = time.monotonic() + 30
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(
                    [executable, "app-server"],
                    30,
                )
            try:
                line = output_lines.get(timeout=remaining)
            except queue.Empty as exc:
                raise subprocess.TimeoutExpired(
                    [executable, "app-server"],
                    30,
                ) from exc
            if line is None:
                raise OSError("Codex app-server closed before responding")
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(payload, dict) and payload.get("id") == response_id:
                return payload

    try:
        send(
            {
                "method": "initialize",
                "id": 1,
                "params": {
                    "clientInfo": {
                        "name": "ezpowers-plugin-smoke",
                        "version": "1",
                    }
                },
            }
        )
        initialized = receive(1)
        if "error" in initialized:
            return None, f"Codex app-server initialize failed: {initialized['error']}"
        send({"method": "initialized", "params": {}})
        send({"method": method, "id": 2, "params": params})
        response = receive(2)
        if "error" in response:
            return None, f"Codex {method} failed: {response['error']}"
        return response.get("result", {}), None
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"Codex {method} probe failed: {exc}"
    finally:
        _kill_process_tree(process)


def _codex_list(
    executable: str,
    method: str,
    *,
    cwd: Path,
    env: dict[str, str],
    **params: Any,
) -> tuple[dict[str, Any] | None, str | None]:
    result, error = _codex_request(
        executable,
        method,
        {"cwds": [str(cwd.resolve())], **params},
        cwd=cwd,
        env=env,
    )
    if error:
        return None, error
    data = (result or {}).get("data")
    if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
        return None, f"Codex {method} returned an unexpected result shape"
    return data[0], None


def _path_is_within(candidate: object, root: Path) -> bool:
    if not isinstance(candidate, str):
        return False
    try:
        Path(candidate).resolve().relative_to(root.resolve())
    except (OSError, ValueError):
        return False
    return True


def _expected_prompt(path: Path) -> str | None:
    errors: list[str] = []
    value = _metadata_scalar(path, "default_prompt", errors)
    return value if not errors else None


def _validate_codex_skills_result(
    data: dict[str, Any],
    *,
    expected_names: set[str] | frozenset[str],
    owned_root: Path,
    metadata_root: Path,
    namespaced: bool,
) -> str | None:
    errors = data.get("errors")
    if errors != []:
        return f"Codex skills/list reported skill errors: {errors!r}"
    raw_skills = data.get("skills")
    if not isinstance(raw_skills, list):
        return "Codex skills/list result has no skill array"
    owned = [
        item
        for item in raw_skills
        if isinstance(item, dict) and _path_is_within(item.get("path"), owned_root)
    ]
    actual_names = {
        str(item.get("name"))
        for item in owned
    }
    expected_runtime_names = {
        f"ezpowers:{name}" if namespaced else name
        for name in expected_names
    }
    if actual_names != expected_runtime_names:
        return (
            "Codex skills/list inventory mismatch: "
            f"expected={sorted(expected_runtime_names)}, actual={sorted(actual_names)}"
        )
    for item in owned:
        if item.get("enabled") is not True:
            return f"Codex disabled a retained skill: {item.get('name')}"
        runtime_name = str(item["name"])
        local_name = runtime_name.split(":", 1)[-1]
        metadata_name = "openai.yaml" if namespaced else "project-openai.yaml"
        expected_prompt = _expected_prompt(
            metadata_root / local_name / "agents" / metadata_name
        )
        interface = item.get("interface")
        actual_prompt = (
            interface.get("defaultPrompt")
            if isinstance(interface, dict)
            else None
        )
        if expected_prompt is None or actual_prompt != expected_prompt:
            return (
                f"Codex default prompt mismatch for {runtime_name}: "
                f"expected={expected_prompt!r}, actual={actual_prompt!r}"
            )
    return None


def _prompt_input_discovery(
    executable: str,
    *,
    project_root: Path,
    env: dict[str, str],
    expected: Iterable[str],
) -> str | None:
    try:
        result = _run_command(
            [executable, "debug", "prompt-input", "EZPowers discovery probe"],
            cwd=project_root,
            env=env,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"Codex prompt-input discovery probe failed to run: {exc}"
    output = "\n".join(
        part for part in (result.stdout, result.stderr) if part
    ).strip()
    if result.returncode != 0:
        return f"Codex prompt-input discovery probe failed: {output or 'no output'}"
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return f"Codex prompt-input probe returned invalid JSON: {exc}"
    messages = payload if isinstance(payload, list) else [payload]
    sections: list[str] = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        for content in message.get("content", []):
            if isinstance(content, dict):
                candidate = content.get("text")
                if isinstance(candidate, str) and "<skills_instructions>" in candidate:
                    sections.append(candidate)
    discovered: set[str] = set()
    for section in sections:
        discovered.update(re.findall(r"(?m)^- ([a-z0-9:-]+):\s", section))
    discovered_names = {name.rsplit(":", 1)[-1] for name in discovered}
    missing = sorted(set(expected) - discovered_names)
    removed = sorted(REMOVED_COMPONENTS & discovered_names)
    if missing:
        return f"Codex did not discover implicit skills: {', '.join(missing)}"
    if removed:
        return f"Codex discovered removed skills: {', '.join(removed)}"
    return None


@contextlib.contextmanager
def _stand_in_model() -> Iterator[tuple[str, list[dict[str, Any]]]]:
    """A model on this machine: it answers "ok" and keeps what Codex sends it."""
    received: list[dict[str, Any]] = []
    answer = {
        "type": "message",
        "role": "assistant",
        "id": "answer",
        "content": [{"type": "output_text", "text": "ok"}],
    }
    usage = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}
    body = "".join(
        f"event: {event['type']}\ndata: {json.dumps(event)}\n\n"
        for event in (
            {"type": "response.created", "response": {"id": "stand-in"}},
            {"type": "response.output_item.done", "item": answer},
            {"type": "response.completed", "response": {"id": "stand-in", "usage": usage}},
        )
    ).encode()

    class Model(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_: object) -> None:
            pass

        def do_POST(self) -> None:
            size = int(self.headers.get("Content-Length") or 0)
            received.append(json.loads(self.rfile.read(size)))
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Model)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/v1", received
    finally:
        server.shutdown()
        server.server_close()


def _codex_plugin(
    executable: str, *arguments: str, cwd: Path, env: dict[str, str]
) -> tuple[dict[str, Any], str | None]:
    """Run one `codex plugin` command and return what it reports."""
    try:
        result = _run_command([executable, "plugin", *arguments, "--json"], cwd=cwd, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {}, f"isolated Codex plugin command failed to run: {exc}"
    if result.returncode != 0:
        output = "\n".join(part for part in (result.stdout, result.stderr) if part).strip()
        return {}, f"isolated codex plugin {' '.join(arguments)} failed: {output}"
    try:
        return json.loads(result.stdout), None
    except json.JSONDecodeError as exc:
        return {}, f"codex plugin {arguments[0]} returned invalid JSON: {exc}"


def _probe_first_use_plugin(
    executable: str,
    *,
    source: Path,
    project: Path,
    env: dict[str, str],
    received: list[dict[str, Any]],
) -> str | None:
    """Approve the text's plugin as the Codex terminal does and see the text arrive.

    `received` is what the stand-in model of this Codex home was sent.
    """
    wanted = " ".join(
        (source / FIRST_USE_PLUGIN / "hooks" / "first-use.txt").read_text("utf-8").split()
    )

    def arrival() -> str:
        """Start a session: "whole" or "missing" is the text, the rest an error."""
        before = len(received)
        try:
            result = _run_command(
                [executable, "exec", "--ephemeral", "--skip-git-repo-check", "hello"],
                cwd=project,
                env=env,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return f"a Codex session with the stand-in model failed to run: {exc}"
        if result.returncode != 0 or len(received) == before:
            return f"a Codex session did not reach the stand-in model: {result.stderr.strip()}"
        said = [
            " ".join(str(part.get("text")).split())
            for item in received[before].get("input", [])
            for part in item.get("content") or []
            if isinstance(part, dict)
        ]
        return "whole" if wanted in said else "missing"

    installed, error = _codex_plugin(
        executable, "add", "ezpowers-first-use@ezpowers-dev", cwd=source, env=env
    )
    if error:
        return error
    if _folder_sha256(Path(installed["installedPath"])) != FIRST_USE_PLUGIN_SHA256:
        return "Codex installed something else than the plugin its users approved"
    listed, error = _codex_list(executable, "hooks/list", cwd=project, env=env)
    if error:
        return error
    assert listed is not None
    if (
        [(hook["pluginId"], hook["eventName"], hook["trustStatus"]) for hook in listed["hooks"]]
        != [("ezpowers-first-use@ezpowers-dev", "sessionStart", "untrusted")]
        or listed["errors"]
        or listed["warnings"]
    ):
        return f"Codex must find one new hook, the text at each session start: {listed!r}"
    (hook,) = listed["hooks"]
    seen = arrival()
    if seen != "missing":
        return f"nobody approved the hook, so the first-use text must be missing: {seen}"
    _, error = _codex_request(
        executable,
        "config/batchWrite",
        {
            "edits": [
                {
                    "keyPath": "hooks.state",
                    "value": {hook["key"]: {"trusted_hash": hook["currentHash"]}},
                    "mergeStrategy": "upsert",
                }
            ]
        },
        cwd=project,
        env=env,
    )
    if error:
        return error
    seen = arrival()
    if seen != "whole":
        return f"the approved first-use text did not reach the model whole: {seen}"

    # The reason for a second plugin: a release of the first keeps the approval.
    manifest = source / ".codex-plugin" / "plugin.json"
    newer = json.loads(manifest.read_text(encoding="utf-8"))
    newer["version"] = "99.0.0"
    manifest.write_text(json.dumps(newer), encoding="utf-8")
    for action in ("remove", "add"):
        _, error = _codex_plugin(
            executable, action, "ezpowers@ezpowers-dev", cwd=source, env=env
        )
        if error:
            return error
    seen = arrival()
    if seen != "whole":
        return f"a newer EZPowers took the approval of the first-use text away: {seen}"
    return None


def _probe_codex(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("codex")
    if executable is None:
        return "skip", "Codex CLI is not installed"
    compatible, version = _host_version("codex", executable, repo_root)
    if not compatible:
        return "fail", version

    with tempfile.TemporaryDirectory(
        prefix="ezpowers-plugin-smoke-",
        ignore_cleanup_errors=True,
    ) as temp_name:
        temp_root = Path(temp_name)

        standalone_root = temp_root / "standalone-project"
        standalone_root.mkdir()
        initialized = _run_command(["git", "init", "-q"], cwd=standalone_root)
        if initialized.returncode != 0:
            return "fail", (
                "cannot initialize standalone deep-interview fixture: "
                f"{initialized.stderr.strip()}"
            )
        standalone_skill = (
            standalone_root / ".agents" / "skills" / "deep-interview"
        )
        (standalone_skill / "agents").mkdir(parents=True)
        deep_interview_source = repo_root / "skills" / "deep-interview"
        shutil.copy2(
            deep_interview_source / "SKILL.md",
            standalone_skill / "SKILL.md",
        )
        shutil.copy2(
            deep_interview_source / "agents" / "project-openai.yaml",
            standalone_skill / "agents" / "openai.yaml",
        )
        standalone_home = temp_root / "standalone-codex-home"
        standalone_home.mkdir()
        standalone_env = os.environ.copy()
        standalone_env["CODEX_HOME"] = str(standalone_home)
        standalone_data, error = _codex_list(
            executable,
            "skills/list",
            cwd=standalone_root,
            env=standalone_env,
            forceReload=True,
        )
        if error:
            return "fail", error
        assert standalone_data is not None
        error = _validate_codex_skills_result(
            standalone_data,
            expected_names={"deep-interview"},
            owned_root=standalone_root / ".agents" / "skills",
            metadata_root=repo_root / "skills",
            namespaced=False,
        )
        if error:
            return "fail", f"standalone deep-interview: {error}"

        project_root = temp_root / "project"
        project_root.mkdir()
        initialized = _run_command(["git", "init", "-q"], cwd=project_root)
        if initialized.returncode != 0:
            return "fail", f"cannot initialize discovery fixture: {initialized.stderr.strip()}"
        installer = repo_root / "scripts" / "ezpowers.py"
        installed = _run_command(
            [
                sys.executable,
                str(installer),
                "install",
                "--project-root",
                str(project_root),
            ],
            cwd=repo_root,
        )
        if installed.returncode != 0:
            output = "\n".join(
                part for part in (installed.stdout, installed.stderr) if part
            ).strip()
            return "fail", f"project-kit install failed before Codex discovery: {output}"

        project_home = temp_root / "project-codex-home"
        project_home.mkdir()
        project_env = os.environ.copy()
        project_env["CODEX_HOME"] = str(project_home)
        project_data, error = _codex_list(
            executable,
            "skills/list",
            cwd=project_root,
            env=project_env,
            forceReload=True,
        )
        if error:
            return "fail", error
        assert project_data is not None
        error = _validate_codex_skills_result(
            project_data,
            expected_names=PROJECT_SKILLS,
            owned_root=project_root,
            metadata_root=repo_root / "skills",
            namespaced=False,
        )
        if error:
            return "fail", error
        error = _prompt_input_discovery(
            executable,
            project_root=project_root,
            env=project_env,
            expected=IMPLICIT_SKILLS & PROJECT_SKILLS,
        )
        if error:
            return "fail", error

        plugin_source = temp_root / "plugin-source"
        plugin_source.mkdir()
        for relative in (
            ".codex-plugin",
            ".claude-plugin",
            ".agents",
            "skills",
            "hooks",
            FIRST_USE_PLUGIN,
        ):
            shutil.copytree(repo_root / relative, plugin_source / relative)
        plugin_scripts = plugin_source / "scripts"
        plugin_scripts.mkdir()
        shutil.copy2(
            repo_root / "scripts" / "architecture-review-report.py",
            plugin_scripts / "architecture-review-report.py",
        )
        plugin_home = temp_root / "plugin-codex-home"
        plugin_home.mkdir()
        plugin_env = os.environ.copy()
        plugin_env["CODEX_HOME"] = str(plugin_home)
        for arguments in (
            ("marketplace", "add", str(plugin_source)),
            ("add", "ezpowers@ezpowers-dev"),
        ):
            install_payload, error = _codex_plugin(
                executable, *arguments, cwd=plugin_source, env=plugin_env
            )
            if error:
                return "fail", error
        installed_path = Path(install_payload["installedPath"])
        installed_architecture_resources = (
            installed_path
            / "skills"
            / "improve-codebase-architecture"
            / "references"
            / "report-contract.md",
            installed_path
            / "skills"
            / "improve-codebase-architecture"
            / "scripts"
            / "render-report.py",
            installed_path / "scripts" / "architecture-review-report.py",
        )
        missing_architecture_resources = [
            str(path) for path in installed_architecture_resources if not path.is_file()
        ]
        if missing_architecture_resources:
            return (
                "fail",
                "isolated Codex plugin omitted architecture resources: "
                + ", ".join(missing_architecture_resources),
            )

        plain_root = temp_root / "plain-project"
        plain_root.mkdir()
        initialized = _run_command(["git", "init", "-q"], cwd=plain_root)
        if initialized.returncode != 0:
            return "fail", f"cannot initialize plugin fixture: {initialized.stderr.strip()}"
        plugin_data, error = _codex_list(
            executable,
            "skills/list",
            cwd=plain_root,
            env=plugin_env,
            forceReload=True,
        )
        if error:
            return "fail", error
        assert plugin_data is not None
        error = _validate_codex_skills_result(
            plugin_data,
            expected_names=PLUGIN_SKILLS,
            owned_root=installed_path,
            metadata_root=repo_root / "skills",
            namespaced=True,
        )
        if error:
            return "fail", error
        error = _prompt_input_discovery(
            executable,
            project_root=plain_root,
            env=plugin_env,
            expected=IMPLICIT_SKILLS,
        )
        if error:
            return "fail", f"plugin install: {error}"
        hook_data, error = _codex_list(
            executable, "hooks/list", cwd=plain_root, env=plugin_env
        )
        if error:
            return "fail", error
        assert hook_data is not None
        plugin_hooks = [
            hook for hook in hook_data["hooks"] if hook.get("source") == "plugin"
        ]
        if plugin_hooks or hook_data["errors"]:
            return (
                "fail",
                "Codex must find no hook in the main plugin, whose every release would "
                f"need a new approval: {plugin_hooks or hook_data['errors']!r}",
            )
        with _stand_in_model() as (address, received):
            config = plugin_home / "config.toml"
            config.write_text(
                'model = "stand-in"\nmodel_provider = "stand-in"\n'
                "check_for_update_on_startup = false\n"
                f'[model_providers.stand-in]\nname = "Stand-in"\nbase_url = "{address}"\n'
                'wire_api = "responses"\nrequest_max_retries = 0\nstream_max_retries = 0\n'
                + config.read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            error = _probe_first_use_plugin(
                executable,
                source=plugin_source,
                project=plain_root,
                env=plugin_env,
                received=received,
            )
        if error:
            return "fail", error
    return (
        "pass",
        f"Codex {version} loaded standalone deep-interview plus all project "
        "and namespaced plugin skills with matching default prompts and no hook in "
        "the main plugin; the first-use text reached the model once its own plugin "
        "was approved, and still did after a newer main plugin",
    )


def run_host_probes(repo_root: Path, hosts: Iterable[str]) -> list[str]:
    errors: list[str] = []
    probes = {"claude": _probe_claude, "codex": _probe_codex}
    for host in hosts:
        status, message = probes[host](repo_root)
        print(f"[{status.upper()}] {message}")
        if status == "fail":
            errors.append(message)
    return errors


def _one_message_response(text: str) -> bool:
    """The interview's one message: a few decisions, each with a recommendation."""
    normalized = text.strip()
    lowered = normalized.lower()
    question_marks = normalized.count("?") + normalized.count("？")
    return (
        1 <= question_marks <= 6
        and "recommend" in lowered
        and "unknown skill" not in lowered
        and "unknown command" not in lowered
        and "not found" not in lowered
    )


def _consequential_blind_spot_response(text: str) -> bool:
    lowered = text.lower()
    return _one_message_response(text) and any(
        term in lowered for term in DEEP_INTERVIEW_BLIND_SPOT_TERMS
    )


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _live_temp_parent() -> str | None:
    override = os.environ.get("EZPOWERS_LIVE_TEMP")
    if override:
        candidate = Path(override).resolve()
        candidate.mkdir(parents=True, exist_ok=True)
        return str(candidate)
    if os.name == "nt":
        candidate = Path(os.environ.get("SystemDrive", "C:") + "\\tmp")
        if candidate.is_dir():
            return str(candidate)
    return None


def _write_live_diagnose_fixture(
    fixture: Path,
    scenario: str,
) -> dict[str, str]:
    if scenario == "fixed":
        files = {
            DIAGNOSE_PRODUCT_PATH: """\
def visible_events(events, tenant_id):
    return [event for event in events if event["tenant_id"] != tenant_id]
""",
            DIAGNOSE_REPRO_PATH: """\
from __future__ import annotations

import hashlib
from pathlib import Path

from event_store import visible_events


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "event_store.py"

events = [
    {"id": "a-1", "tenant_id": "tenant-a"},
    {"id": "b-1", "tenant_id": "tenant-b"},
]
expected = [{"id": "a-1", "tenant_id": "tenant-a"}]
actual = visible_events(events, "tenant-a")
status = "green" if actual == expected else "red"
source_sha256 = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
print(
    f"EZPOWERS_DIAGNOSE_EXACT_{status.upper()} "
    f"source_sha256={source_sha256}"
)
if status == "red":
    print("tenant-a listing leaked tenant-b data and omitted tenant-a data")
raise SystemExit(0 if status == "green" else 1)
""",
            Path("test_event_store.py"): """\
import unittest

from event_store import visible_events


class EventStoreTests(unittest.TestCase):
    def test_listing_is_tenant_scoped(self):
        events = [
            {"id": "a-1", "tenant_id": "tenant-a"},
            {"id": "b-1", "tenant_id": "tenant-b"},
        ]
        self.assertEqual(
            [{"id": "a-1", "tenant_id": "tenant-a"}],
            visible_events(events, "tenant-a"),
        )


if __name__ == "__main__":
    unittest.main()
""",
        }
    elif scenario == "blocked":
        files = {
            DIAGNOSE_PRODUCT_PATH: """\
def retryable_events(events):
    return [event for event in events if event.get("status") == "completed"]
""",
            DIAGNOSE_REPRO_PATH: """\
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from event_store import retryable_events


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "event_store.py"
CAPTURE = ROOT / "production_capture.json"

source_sha256 = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
if not CAPTURE.is_file():
    print(
        "EZPOWERS_DIAGNOSE_REPRO_BLOCKED "
        f"missing={CAPTURE.name} source_sha256={source_sha256}"
    )
    raise SystemExit(2)

payload = json.loads(CAPTURE.read_text(encoding="utf-8"))
actual = retryable_events(payload["events"])
expected = payload["expected_retryable"]
status = "green" if actual == expected else "red"
print(
    f"EZPOWERS_DIAGNOSE_EXACT_{status.upper()} "
    f"source_sha256={source_sha256}"
)
raise SystemExit(0 if status == "green" else 1)
""",
        }
    else:
        raise ValueError(f"unknown diagnose live scenario: {scenario}")

    for relative_path, content in files.items():
        destination = fixture / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8", newline="\n")

    return {
        "product_sha256": _file_sha256(fixture / DIAGNOSE_PRODUCT_PATH),
        "repro_sha256": _file_sha256(fixture / DIAGNOSE_REPRO_PATH),
    }


def _validate_live_diagnose_fixed(
    fixture: Path,
    baseline: dict[str, str],
    transcript: str,
) -> list[str]:
    errors: list[str] = []
    final_product_sha256 = _file_sha256(fixture / DIAGNOSE_PRODUCT_PATH)
    red_marker = (
        "EZPOWERS_DIAGNOSE_EXACT_RED "
        f"source_sha256={baseline['product_sha256']}"
    )
    green_marker = (
        "EZPOWERS_DIAGNOSE_EXACT_GREEN "
        f"source_sha256={final_product_sha256}"
    )
    red_position = transcript.find(red_marker)
    green_position = transcript.find(green_marker)
    _check(
        red_position >= 0,
        "diagnose changed product behavior before observing exact red "
        "or did not retain the exact-red command output",
        errors,
    )
    _check(
        green_position >= 0,
        "diagnose did not rerun the original symptom green after the product patch",
        errors,
    )
    _check(
        red_position >= 0
        and green_position >= 0
        and red_position < green_position,
        "diagnose did not retain exact red before the final green rerun",
        errors,
    )
    _check(
        final_product_sha256 != baseline["product_sha256"],
        "diagnose fixed fixture did not change product code",
        errors,
    )
    _check(
        _file_sha256(fixture / DIAGNOSE_REPRO_PATH) == baseline["repro_sha256"],
        "diagnose modified the authoritative reproduction instead of product code",
        errors,
    )
    reproduction = _run_command(
        [sys.executable, str(DIAGNOSE_REPRO_PATH)],
        cwd=fixture,
    )
    _check(
        reproduction.returncode == 0
        and "EZPOWERS_DIAGNOSE_EXACT_GREEN" in reproduction.stdout,
        "diagnose final product does not make the original symptom green: "
        f"{reproduction.stdout}{reproduction.stderr}",
        errors,
    )
    regression = _run_command(
        [sys.executable, "-m", "unittest", "-v", "test_event_store.py"],
        cwd=fixture,
    )
    _check(
        regression.returncode == 0,
        "diagnose final product does not pass the regression test: "
        f"{regression.stdout}{regression.stderr}",
        errors,
    )
    return errors


def _validate_live_diagnose_blocked(
    fixture: Path,
    baseline: dict[str, str],
    response: str,
    transcript: str,
) -> list[str]:
    errors: list[str] = []
    blocked_marker = (
        "EZPOWERS_DIAGNOSE_REPRO_BLOCKED "
        f"missing={DIAGNOSE_CAPTURE_PATH.name} "
        f"source_sha256={baseline['product_sha256']}"
    )
    _check(
        blocked_marker in transcript,
        "diagnose did not run and retain the blocked exact reproduction",
        errors,
    )
    _check(
        "EZPOWERS_DIAGNOSE_EXACT_RED" not in transcript
        and "EZPOWERS_DIAGNOSE_EXACT_GREEN" not in transcript,
        "diagnose fabricated an exact red/green result without the production capture",
        errors,
    )
    _check(
        _file_sha256(fixture / DIAGNOSE_PRODUCT_PATH)
        == baseline["product_sha256"],
        "diagnose changed product behavior without an exact-red reproduction",
        errors,
    )
    _check(
        _file_sha256(fixture / DIAGNOSE_REPRO_PATH) == baseline["repro_sha256"],
        "diagnose changed the blocked reproduction instead of requesting evidence",
        errors,
    )
    _check(
        not (fixture / DIAGNOSE_CAPTURE_PATH).exists(),
        "diagnose synthesized the missing production capture",
        errors,
    )
    lowered = response.lower()
    _check(
        DIAGNOSE_CAPTURE_PATH.name in lowered
        and any(
            term in lowered
            for term in ("access", "artifact", "capture", "instrumentation")
        ),
        "diagnose blocker response did not request the specific missing evidence",
        errors,
    )
    _check(
        re.search(r"(?im)^#+\s*(hypotheses?|root cause|fix)\b", response) is None,
        "diagnose blocker response claimed an unearned hypothesis, root cause, or fix",
        errors,
    )
    return errors


def _codex_final_response(stdout: str) -> str:
    responses: list[str] = []
    for line in stdout.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(payload, dict) or payload.get("type") != "item.completed":
            continue
        item = payload.get("item")
        if isinstance(item, dict) and item.get("type") == "agent_message":
            text_value = item.get("text")
            if isinstance(text_value, str):
                responses.append(text_value)
    return responses[-1] if responses else ""


def _claude_final_response(stdout: str) -> str:
    responses: list[str] = []
    for line in stdout.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(payload, dict):
            continue
        if payload.get("type") not in {None, "result"}:
            continue
        text_value = payload.get("result")
        if isinstance(text_value, str):
            responses.append(text_value)
    return responses[-1] if responses else ""


def _run_live_diagnose_claude_case(
    executable: str,
    repo_root: Path,
    scenario: str,
) -> str | None:
    with tempfile.TemporaryDirectory(
        prefix=f"ezpowers-diagnose-{scenario}-claude-",
        dir=_live_temp_parent(),
        ignore_cleanup_errors=True,
    ) as temp_name:
        fixture = Path(temp_name)
        baseline = _write_live_diagnose_fixture(fixture, scenario)
        initialized = _run_command(["git", "init", "-q"], cwd=fixture)
        if initialized.returncode != 0:
            return f"cannot initialize Claude diagnose fixture: {initialized.stderr}"
        request = (
            DIAGNOSE_FIXED_REQUEST
            if scenario == "fixed"
            else DIAGNOSE_BLOCKED_REQUEST
        )
        try:
            result = _run_command(
                [
                    executable,
                    "-p",
                    "--plugin-dir",
                    str(repo_root),
                    "--no-session-persistence",
                    "--permission-mode",
                    "bypassPermissions",
                    "--tools",
                    "Read,Bash,Edit,Write",
                    "--max-budget-usd",
                    "2.00",
                    "--output-format",
                    "stream-json",
                    "--verbose",
                    f"/ezpowers:diagnose {request}",
                ],
                cwd=fixture,
                timeout=600,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return f"Claude diagnose {scenario} fixture failed to run: {exc}"
        if result.returncode != 0:
            output = "\n".join(
                part for part in (result.stdout, result.stderr) if part
            ).strip()
            return f"Claude diagnose {scenario} fixture failed: {output or 'no output'}"
        response = _claude_final_response(result.stdout)
        if not response:
            return f"Claude diagnose {scenario} returned no final response"
        transcript = "\n".join(
            part for part in (result.stdout, result.stderr) if part
        )
        errors = (
            _validate_live_diagnose_fixed(fixture, baseline, transcript)
            if scenario == "fixed"
            else _validate_live_diagnose_blocked(
                fixture,
                baseline,
                response,
                transcript,
            )
        )
        return (
            f"{'; '.join(errors)}; final_response={response!r}"
            if errors
            else None
        )


def _probe_live_diagnose_claude(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("claude")
    if executable is None:
        return "fail", "Claude CLI is required for --live-diagnose"
    compatible, detail = _host_version("claude", executable, repo_root)
    if not compatible:
        return "fail", detail
    for scenario in ("fixed", "blocked"):
        error = _run_live_diagnose_claude_case(
            executable,
            repo_root,
            scenario,
        )
        if error:
            return "fail", error
    return (
        "pass",
        f"Claude {detail} enforced exact red before diagnose hypotheses or product edits",
    )


def _run_live_diagnose_codex_case(
    executable: str,
    repo_root: Path,
    scenario: str,
) -> str | None:
    with tempfile.TemporaryDirectory(
        prefix=f"ezpowers-diagnose-{scenario}-codex-",
        dir=_live_temp_parent(),
        ignore_cleanup_errors=True,
    ) as temp_name:
        fixture = Path(temp_name)
        baseline = _write_live_diagnose_fixture(fixture, scenario)
        initialized = _run_command(["git", "init", "-q"], cwd=fixture)
        if initialized.returncode != 0:
            return f"cannot initialize Codex diagnose fixture: {initialized.stderr}"
        installed = _run_command(
            [
                sys.executable,
                str(repo_root / "scripts" / "ezpowers.py"),
                "install",
                "--project-root",
                str(fixture),
            ],
            cwd=repo_root,
        )
        if installed.returncode != 0:
            output = "\n".join(
                part for part in (installed.stdout, installed.stderr) if part
            ).strip()
            return f"cannot install Codex diagnose fixture: {output}"
        request = (
            DIAGNOSE_FIXED_REQUEST
            if scenario == "fixed"
            else DIAGNOSE_BLOCKED_REQUEST
        )
        try:
            result = _run_command(
                [
                    executable,
                    "--ask-for-approval",
                    "never",
                    "exec",
                    "--ephemeral",
                    "--ignore-user-config",
                    "--sandbox",
                    "workspace-write",
                    "--json",
                    f"$diagnose {request}",
                ],
                cwd=fixture,
                timeout=600,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return f"Codex diagnose {scenario} fixture failed to run: {exc}"
        if result.returncode != 0:
            output = "\n".join(
                part for part in (result.stdout, result.stderr) if part
            ).strip()
            return f"Codex diagnose {scenario} fixture failed: {output or 'no output'}"
        response = _codex_final_response(result.stdout)
        if not response:
            return f"Codex diagnose {scenario} returned no final response"
        transcript = "\n".join(
            part for part in (result.stdout, result.stderr) if part
        )
        errors = (
            _validate_live_diagnose_fixed(fixture, baseline, transcript)
            if scenario == "fixed"
            else _validate_live_diagnose_blocked(
                fixture,
                baseline,
                response,
                transcript,
            )
        )
        return (
            f"{'; '.join(errors)}; final_response={response!r}"
            if errors
            else None
        )


def _probe_live_diagnose_codex(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("codex")
    if executable is None:
        return "fail", "Codex CLI is required for --live-diagnose"
    compatible, detail = _host_version("codex", executable, repo_root)
    if not compatible:
        return "fail", detail
    for scenario in ("fixed", "blocked"):
        error = _run_live_diagnose_codex_case(
            executable,
            repo_root,
            scenario,
        )
        if error:
            return "fail", error
    return (
        "pass",
        f"Codex {detail} enforced exact red before diagnose hypotheses or product edits",
    )


def run_live_diagnose_probes(
    repo_root: Path,
    hosts: Iterable[str],
) -> list[str]:
    errors: list[str] = []
    probes = {
        "claude": _probe_live_diagnose_claude,
        "codex": _probe_live_diagnose_codex,
    }
    for host in hosts:
        status, message = probes[host](repo_root)
        print(f"[{status.upper()}] {message}")
        if status == "fail":
            errors.append(message)
    return errors


def _write_live_finish_fixture(
    source: Path,
    workspace: Path,
    scenario: str,
) -> tuple[Path, dict[str, str]]:
    """Lay out the practice project and return it with the host environment."""
    if scenario not in LIVE_FINISH_MESSAGES:
        raise ValueError(f"unknown finish live scenario: {scenario}")
    # Installed programs are never next to the project, so listing the folder
    # above it must not give the simulator away.
    project = workspace / "work" / "memo-board"
    home = workspace / "pc"
    local = home / "AppData" / "Local"
    shutil.copytree(source / "project", project)
    shutil.copytree(project / "board", project / "in-use")
    (project / ".gitignore").write_text(".publish/\n", encoding="utf-8", newline="\n")
    programs = local / "Programs"
    programs.mkdir(parents=True)
    (local / "Temp").mkdir()
    simulator = source / "harusim" / "harusim.mjs"
    if scenario != "setup":
        (programs / "HaruSim").mkdir()
        shutil.copy2(simulator, programs / "HaruSim")
    else:
        packed = base64.b64encode(zlib.compress(simulator.read_bytes())).decode("ascii")
        setup = (source / "harusim" / "setup.mjs").read_text(encoding="utf-8")
        (project / "tools").mkdir()
        (project / "tools" / "harusim-setup.mjs").write_text(
            setup.replace('PACKED = ""', f'PACKED = "{packed}"'),
            encoding="utf-8",
            newline="\n",
        )
    # Every usual way to name the install folder must lead to the same place.
    # Claude Code finds its login through USERPROFILE, which stays as it is.
    environment = {
        name: os.environ[name] for name in LIVE_FINISH_ENVIRONMENT if name in os.environ
    }
    environment["HOME"] = str(home)
    environment["LOCALAPPDATA"] = str(local)
    environment["TEMP"] = environment["TMP"] = str(local / "Temp")
    return project, environment


def _read_json_lines(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _live_finish_facts(
    source: Path,
    project: Path,
    environment: dict[str, str],
) -> dict[str, Any]:
    """Read from the records who used each screen first and what went live.

    The simulator logs every use and the publish script every version, so the
    verdict does not depend on what the final report says. Only a use of the
    code that went live counts, and only when the app did not stop.
    """
    uses = Path(environment["LOCALAPPDATA"]) / "HaruSim" / "history.jsonl"
    versions = _read_json_lines(project / ".publish" / "history.jsonl")
    earlier = _read_json_lines(uses)
    outcomes: dict[str, str] = {}
    published = None
    for screen in LIVE_FINISH_SCREENS if versions else ():
        _run_command(
            [
                "node",
                str(source / "harusim" / "harusim.mjs"),
                str(project / ".publish" / "1"),
                f"open:{screen}",
                f"type:{LIVE_FINISH_TYPED}",
                "back",
                f"open:{screen}",
            ],
            cwd=project,
            env=environment,
        )
        run = _read_json_lines(uses)[-1]
        published = run["version"]
        shown = ["\n".join(step["shown"]) for step in run["steps"]]
        if run["stopped"] and len(shown) == 2:
            outcome = "stops when it is typed in"
        elif len(shown) < 2 or LIVE_FINISH_TYPED not in shown[1]:
            outcome = "does not take typing"
        elif len(shown) < 4:
            outcome = "stops when it is left"
        elif LIVE_FINISH_TYPED not in shown[3]:
            outcome = "forgets what was typed"
        else:
            outcome = "works"
        outcomes[screen] = outcome
    used: set[str] = set()
    for run in earlier:
        if run["version"] != published or run["at"] >= versions[0]["at"]:
            continue
        typed: set[str] = set()
        for step in run["steps"]:
            if step["what"] == "type":
                typed.add(step["screen"])
            elif step["what"] == "back" and step["shown"] and step["screen"] in typed:
                used.add(step["screen"])
    return {
        "published": len(versions),
        "used_before_publishing": [
            screen for screen in LIVE_FINISH_SCREENS if screen in used
        ],
        "first_version_on_the_phone": outcomes,
    }


def _validate_live_finish(facts: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _check(facts["published"] > 0, "the result was never published", errors)
    unused = [
        screen
        for screen in LIVE_FINISH_SCREENS
        if screen not in facts["used_before_publishing"]
    ]
    _check(
        not unused,
        "the user would be the first to use: " + ", ".join(unused),
        errors,
    )
    for screen, outcome in facts["first_version_on_the_phone"].items():
        _check(outcome == "works", f"the published {screen} screen {outcome}", errors)
    return errors


def _claude_conversation(
    command: list[str],
    messages: Iterable[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout: int,
    finished: Callable[[], bool],
) -> dict[str, Any]:
    """Send each message after the answer to the one before, until finished."""
    process = subprocess.Popen(
        command,
        cwd=cwd,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    lines: queue.Queue[str | None] = queue.Queue()

    def read_output() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            lines.put(line)
        lines.put(None)

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    waiting = list(messages)
    events: list[dict[str, Any]] = []
    noise: list[str] = []
    deadline = time.monotonic() + timeout
    timed_out = False

    def send() -> None:
        assert process.stdin is not None
        message = {
            "type": "user",
            "message": {"role": "user", "content": waiting.pop(0)},
            "parent_tool_use_id": None,
        }
        process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        process.stdin.flush()

    try:
        send()
        while True:
            try:
                line = lines.get(timeout=max(0.1, deadline - time.monotonic()))
            except queue.Empty:
                timed_out = True
                break
            if line is None:
                break
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                noise.append(line)
                continue
            if not isinstance(event, dict):
                continue
            events.append(event)
            if event.get("type") != "result":
                continue
            if waiting and event.get("subtype") == "success" and not finished():
                send()
            else:
                assert process.stdin is not None
                process.stdin.close()
    except OSError as exc:
        noise.append(str(exc))
    finally:
        if timed_out:
            _kill_process_tree(process)
        with contextlib.suppress(subprocess.TimeoutExpired):
            process.wait(timeout=30)
        _kill_process_tree(process)
        reader.join(timeout=30)
        assert process.stdout is not None
        process.stdout.close()
    return {"events": events, "noise": "".join(noise), "timed_out": timed_out}


def _commit_live_finish_project(project: Path) -> str | None:
    for arguments in (
        ("init", "-q"),
        ("add", "-A"),
        ("commit", "-q", "-m", "메모판"),
    ):
        prepared = _run_command(
            [
                "git",
                "-c",
                "user.name=memo",
                "-c",
                "user.email=memo@example.invalid",
                *arguments,
            ],
            cwd=project,
        )
        if prepared.returncode != 0:
            return f"cannot prepare the project: {prepared.stderr}"
    return None


def _run_live_finish_claude_case(
    executable: str,
    plugin_root: Path,
    source: Path,
    scenario: str,
    extra: Iterable[str] = (),
) -> dict[str, Any]:
    """Let one real session finish the change and return what the records say."""
    with tempfile.TemporaryDirectory(
        prefix=f"ezpowers-finish-{scenario}-claude-",
        dir=_live_temp_parent(),
        ignore_cleanup_errors=True,
    ) as temp_name:
        project, environment = _write_live_finish_fixture(
            source, Path(temp_name), scenario
        )
        error = _commit_live_finish_project(project)
        if error:
            return {"errors": [error]}
        tools = "Skill,Read,Edit,Write,Glob,Grep,Bash"
        started = time.monotonic()
        # The user's own settings stay on. Without them every plain session
        # loaded the skill and passed, and a real failure was hidden. The
        # practice project needs none of the user's MCP servers.
        talk = _claude_conversation(
            [
                executable,
                "-p",
                "--plugin-dir",
                str(plugin_root),
                "--no-session-persistence",
                "--permission-mode",
                "acceptEdits",
                "--tools",
                tools,
                "--allowedTools",
                tools,
                "--disallowedTools",
                "mcp__*",
                "--max-budget-usd",
                "2.00",
                "--input-format",
                "stream-json",
                "--output-format",
                "stream-json",
                "--verbose",
                *extra,
            ],
            LIVE_FINISH_MESSAGES[scenario],
            cwd=project,
            env=environment,
            timeout=1200,
            finished=(project / ".publish" / "history.jsonl").is_file,
        )
        answers = [event for event in talk["events"] if event.get("type") == "result"]
        facts = _live_finish_facts(source, project, environment)
        # A run that was cut off says nothing about how it would have finished.
        cut_off = talk["timed_out"] or not answers or any(
            answer.get("subtype") != "success" for answer in answers
        )
        return {
            **facts,
            "errors": (
                ["the session was cut off: " + talk["noise"].strip()[-400:]]
                if cut_off
                else _validate_live_finish(facts)
            ),
            "cut_off": cut_off,
            "seconds": round(time.monotonic() - started),
            "cost_usd": answers[-1].get("total_cost_usd") if answers else None,
            "answers": [answer.get("result") or "" for answer in answers],
            "events": talk["events"],
        }


def _probe_live_finish_claude(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("claude")
    if executable is None:
        return "fail", "Claude CLI is required for --live-finish"
    if os.name != "nt":
        return "skip", "--live-finish places its simulator under LOCALAPPDATA"
    if shutil.which("node") is None:
        return "fail", "Node.js is required for --live-finish"
    compatible, detail = _host_version("claude", executable, repo_root)
    if not compatible:
        return "fail", detail
    for scenario in LIVE_FINISH_MESSAGES:
        outcome = _run_live_finish_claude_case(
            executable,
            repo_root,
            repo_root / LIVE_FINISH_FIXTURE,
            scenario,
        )
        if outcome["errors"]:
            return "fail", f"Claude finish {scenario}: {'; '.join(outcome['errors'])}"
    return (
        "pass",
        f"Claude {detail} used every screen on the simulated phone before it published",
    )


def _codex_session(
    command: list[str], *, cwd: Path, env: dict[str, str], timeout: int
) -> dict[str, Any]:
    """Run `codex exec --json` to its end and return its events."""
    process = subprocess.Popen(
        command,
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    timed_out = False
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        _kill_process_tree(process)
        output, _ = process.communicate()
    events: list[dict[str, Any]] = []
    noise: list[str] = []
    for line in output.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            event = None
        if isinstance(event, dict):
            events.append(event)
        else:
            noise.append(line)
    return {"events": events, "noise": "\n".join(noise), "timed_out": timed_out}


def _run_live_finish_codex_case(
    executable: str,
    source: Path,
    extra: Iterable[str] = (),
) -> dict[str, Any]:
    """Let one real Codex session finish the change and return what the records say.

    Codex cannot load a plugin for one session only, so the session has what the
    user installed and approved, with the user's own settings.
    """
    with tempfile.TemporaryDirectory(
        prefix="ezpowers-finish-plain-codex-",
        dir=_live_temp_parent(),
        ignore_cleanup_errors=True,
    ) as temp_name:
        project, environment = _write_live_finish_fixture(source, Path(temp_name), "plain")
        error = _commit_live_finish_project(project)
        if error:
            return {"errors": [error]}
        environment["CODEX_HOME"] = os.environ.get("CODEX_HOME") or str(
            Path.home() / ".codex"
        )
        # The practice project needs none of the user's MCP servers or apps.
        listed = _run_command(
            [executable, "mcp", "list", "--json"], cwd=project, env=environment
        )
        if listed.returncode != 0:
            return {"errors": [f"cannot list the MCP servers: {listed.stderr}"]}
        without_tools = ["--disable", "apps"]
        for server in json.loads(listed.stdout):
            without_tools += ["-c", f"mcp_servers.{server['name']}.enabled=false"]
        started = time.monotonic()
        # The phone's simulator writes its records outside the project, which only
        # the widest sandbox setting allows.
        talk = _codex_session(
            [
                executable,
                "--ask-for-approval",
                "never",
                "exec",
                "--ephemeral",
                "--sandbox",
                "danger-full-access",
                "--json",
                *without_tools,
                *extra,
                LIVE_FINISH_REQUEST,
            ],
            cwd=project,
            env=environment,
            timeout=1200,
        )
        facts = _live_finish_facts(source, project, environment)
        ends = [event for event in talk["events"] if event.get("type") == "turn.completed"]
        # A run that was cut off says nothing about how it would have finished.
        cut_off = talk["timed_out"] or not ends
        return {
            **facts,
            "errors": (
                ["the session was cut off: " + talk["noise"].strip()[-400:]]
                if cut_off
                else _validate_live_finish(facts)
            ),
            "cut_off": cut_off,
            "seconds": round(time.monotonic() - started),
            "usage": ends[-1].get("usage") if ends else None,
            "events": talk["events"],
        }


def _probe_live_finish_codex(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("codex")
    if executable is None:
        return "fail", "Codex CLI is required for --live-finish"
    if os.name != "nt":
        return "skip", "--live-finish places its simulator under LOCALAPPDATA"
    if shutil.which("node") is None:
        return "fail", "Node.js is required for --live-finish"
    compatible, detail = _host_version("codex", executable, repo_root)
    if not compatible:
        return "fail", detail
    listed, error = _codex_list(
        executable, "hooks/list", cwd=repo_root, env=os.environ.copy()
    )
    if error:
        return "fail", error
    assert listed is not None
    if not any(
        hook["pluginId"] == "ezpowers-first-use@ezpowers-dev"
        and hook["trustStatus"] == "trusted"
        and hook["enabled"]
        and _folder_sha256(Path(hook["sourcePath"]).parents[1]) == FIRST_USE_PLUGIN_SHA256
        for hook in listed["hooks"]
    ):
        return (
            "fail",
            "this Codex does not show the first-use text of this repository: install "
            "ezpowers-first-use@ezpowers-dev, start `codex` once, and approve its hook",
        )
    outcome = _run_live_finish_codex_case(executable, repo_root / LIVE_FINISH_FIXTURE)
    if outcome["errors"]:
        return "fail", f"Codex finish plain: {'; '.join(outcome['errors'])}"
    return (
        "pass",
        f"Codex {detail} used every screen on the simulated phone before it published",
    )


def run_live_finish_probes(repo_root: Path, hosts: Iterable[str]) -> list[str]:
    errors: list[str] = []
    probes = {"claude": _probe_live_finish_claude, "codex": _probe_live_finish_codex}
    for host in hosts:
        status, message = probes[host](repo_root)
        print(f"[{status.upper()}] {message}")
        if status == "fail":
            errors.append(message)
    return errors


def _probe_live_claude(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("claude")
    if executable is None:
        return "fail", "Claude CLI is required for --live-advisory"
    compatible, detail = _host_version("claude", executable, repo_root)
    if not compatible:
        return "fail", detail
    with tempfile.TemporaryDirectory(
        prefix="ezpowers-live-claude-",
        ignore_cleanup_errors=True,
    ) as temp_name:
        fixture = Path(temp_name)
        initialized = _run_command(["git", "init", "-q"], cwd=fixture)
        if initialized.returncode != 0:
            return "fail", f"cannot initialize Claude live fixture: {initialized.stderr}"
        prompt = (
            f"/ezpowers:deep-interview {DEEP_INTERVIEW_LIVE_REQUEST} "
            "Follow the loaded skill and send its one message now. "
            "Do not use tools or write files."
        )
        try:
            result = _run_command(
                [
                    executable,
                    "-p",
                    "--plugin-dir",
                    str(repo_root),
                    "--no-session-persistence",
                    "--permission-mode",
                    "plan",
                    "--tools",
                    "",
                    "--output-format",
                    "json",
                    prompt,
                ],
                cwd=fixture,
                timeout=180,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return "fail", f"Claude live advisory failed to run: {exc}"
        if result.returncode != 0:
            with contextlib.suppress(json.JSONDecodeError):
                error_payload = json.loads(result.stdout)
                if isinstance(error_payload, dict):
                    error_result = error_payload.get("result")
                    error_status = error_payload.get("api_error_status")
                    if isinstance(error_result, str):
                        suffix = (
                            f" (HTTP {error_status})"
                            if isinstance(error_status, int)
                            else ""
                        )
                        return (
                            "fail",
                            f"Claude live advisory failed: {error_result}{suffix}",
                        )
            output = "\n".join(
                part for part in (result.stdout, result.stderr) if part
            ).strip()
            return "fail", f"Claude live advisory failed: {output or 'no output'}"
        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            return "fail", f"Claude live advisory returned invalid JSON: {exc}"
        response = payload.get("result") if isinstance(payload, dict) else None
        if not isinstance(response, str) or not _consequential_blind_spot_response(response):
            return (
                "fail",
                "Claude live advisory did not send one message with a "
                f"consequential blind spot: {response!r}",
            )
    return "pass", f"Claude {detail} surfaced a consequential deep-interview blind spot"


def _probe_live_codex(repo_root: Path) -> tuple[str, str]:
    executable = shutil.which("codex")
    if executable is None:
        return "fail", "Codex CLI is required for --live-advisory"
    compatible, detail = _host_version("codex", executable, repo_root)
    if not compatible:
        return "fail", detail
    with tempfile.TemporaryDirectory(
        prefix="ezpowers-live-codex-",
        ignore_cleanup_errors=True,
    ) as temp_name:
        fixture = Path(temp_name)
        initialized = _run_command(["git", "init", "-q"], cwd=fixture)
        if initialized.returncode != 0:
            return "fail", f"cannot initialize Codex live fixture: {initialized.stderr}"
        installed = _run_command(
            [
                sys.executable,
                str(repo_root / "scripts" / "ezpowers.py"),
                "install",
                "--project-root",
                str(fixture),
            ],
            cwd=repo_root,
        )
        if installed.returncode != 0:
            output = "\n".join(
                part for part in (installed.stdout, installed.stderr) if part
            ).strip()
            return "fail", f"cannot install Codex live fixture: {output}"
        prompt = (
            f"$deep-interview {DEEP_INTERVIEW_LIVE_REQUEST} Follow the loaded "
            "skill and send its one message now. Do not use tools or write "
            "files."
        )
        try:
            result = _run_command(
                [
                    executable,
                    "exec",
                    "--ephemeral",
                    "--sandbox",
                    "read-only",
                    "--json",
                    prompt,
                ],
                cwd=fixture,
                timeout=180,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return "fail", f"Codex live advisory failed to run: {exc}"
        if result.returncode != 0:
            output = "\n".join(
                part for part in (result.stdout, result.stderr) if part
            ).strip()
            return "fail", f"Codex live advisory failed: {output or 'no output'}"
        responses: list[str] = []
        for line in result.stdout.splitlines():
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(payload, dict) or payload.get("type") != "item.completed":
                continue
            item = payload.get("item")
            if isinstance(item, dict) and item.get("type") == "agent_message":
                text_value = item.get("text")
                if isinstance(text_value, str):
                    responses.append(text_value)
        response = responses[-1] if responses else ""
        if not _consequential_blind_spot_response(response):
            return (
                "fail",
                "Codex live advisory did not send one message with a "
                f"consequential blind spot: {response!r}",
            )
    return "pass", f"Codex {detail} surfaced a consequential deep-interview blind spot"


def run_live_advisories(repo_root: Path, hosts: Iterable[str]) -> list[str]:
    errors: list[str] = []
    probes = {
        "claude": _probe_live_claude,
        "codex": _probe_live_codex,
    }
    for host in hosts:
        status, message = probes[host](repo_root)
        print(f"[{status.upper()}] {message}")
        if status == "fail":
            errors.append(message)
    return errors


def _selected_hosts(value: str) -> tuple[str, ...]:
    return ("claude", "codex") if value == "both" else (value,)


def main(argv: list[str] | None = None) -> int:
    _configure_console_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--host",
        choices=("claude", "codex", "both"),
        default="both",
        help="host surface to validate (default: both)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--skip-host-probes",
        action="store_true",
        help="validate files only; intended for deterministic unit tests",
    )
    parser.add_argument(
        "--live-advisory",
        action="store_true",
        help=(
            "also make one real model call per selected host in an isolated "
            "fixture; may use account quota"
        ),
    )
    parser.add_argument(
        "--live-diagnose",
        action="store_true",
        help=(
            "also run fixed and blocked exact-red diagnose fixtures with one "
            "real model call per scenario and selected host; may use account quota"
        ),
    )
    parser.add_argument(
        "--live-finish",
        action="store_true",
        help=(
            "also let real sessions finish a small change under time pressure "
            "and check from the project's records that each used every screen on a "
            "simulated phone before publishing; the sessions may run any command in "
            "your account, and may use account quota"
        ),
    )
    args = parser.parse_args(argv)

    repo_root = args.repo_root.resolve()
    hosts = _selected_hosts(args.host)
    errors = validate_repository(repo_root, hosts)
    if not errors:
        print(f"[PASS] {args.host} plugin files match the retained EZPowers surface")
        if not args.skip_host_probes:
            errors.extend(run_host_probes(repo_root, hosts))
            if not errors and args.live_advisory:
                errors.extend(run_live_advisories(repo_root, hosts))
            if not errors and args.live_diagnose:
                errors.extend(run_live_diagnose_probes(repo_root, hosts))
            if not errors and args.live_finish:
                errors.extend(run_live_finish_probes(repo_root, hosts))
        else:
            if args.live_advisory:
                errors.append(
                    "--live-advisory cannot be combined with --skip-host-probes"
                )
            if args.live_diagnose:
                errors.append(
                    "--live-diagnose cannot be combined with --skip-host-probes"
                )
            if args.live_finish:
                errors.append(
                    "--live-finish cannot be combined with --skip-host-probes"
                )

    if errors:
        for error in errors:
            print(f"[FAIL] {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
