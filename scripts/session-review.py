#!/usr/bin/env python3
"""Weekly numbers from the local Claude Code and Codex session logs.

The script reads the logs the hosts already keep on this machine, sends
nothing, and prints counts, times, and short labels. Its own state file holds
numbers, dates, and the changes the user answered; it never holds text from a
conversation or a command line.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import statistics
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Iterable, Iterator


PERIOD_DAYS = 7
LONG_CHECK_SECONDS = 600
MAX_REVIEWS = 52
MAX_CHANGES = 100
MAX_CHANGE_LENGTH = 200
# Below this many bytes one process is faster than starting a pool.
POOL_BYTES = 64 * 1024 * 1024

NUMBERS = (
    "tool_steps",
    "question_stops",
    "question_stops_agreed_percent",
    "answer_wait_minutes",
    "check_hours",
    "checks_over_10_minutes",
    "hook_hours",
)
# These grow with the amount of work, so two weeks are compared per 1,000 steps.
PER_THOUSAND_STEPS = {"question_stops", "check_hours", "checks_over_10_minutes", "hook_hours"}

RECOMMENDED = re.compile(r"recommended|추천|권장", re.IGNORECASE)
AGREED = re.compile(
    r"^(?:응|네|넵|예|그래|좋아|좋습니다|오케이|ㅇㅇ|ㅇㅋ|yes|yep|yeah|ok|okay|sure|go|go ahead|"
    r"do it|approved?)(?![\w가-힣])|추천|권장|승인|허용|진행해|진행하|그대로 해|as recommended",
    re.IGNORECASE,
)
# "추천 말고 2번", "승인하지 마", "ok but not that one": more than an acceptance.
OBJECTS = re.compile(
    r"말고|말아|말자|지\s?마|지\s?않|아니|대신|빼고|빼줘|제외|반대|보류|"
    r"\b(?:not|no|but|except|instead|without|wait)\b|n't\b",
    re.IGNORECASE,
)
ONLY_NUMBERS = re.compile(r"[\d\s,./()번안-]+")
QUESTION_LINE = re.compile(r"[?？][\s*_`)\]\"'”’」]*$")
# Text that a host or an orchestration tool puts where the user's words stand.
INJECTED = re.compile(
    r"^(?:<[a-zA-Z]|# AGENTS|\[Request interrupted|Caveat:|Agent [0-9a-f]{8}-[0-9a-f]{4}-)"
)

_BEFORE = (
    r"(?:^|[;&|(\n]\s*|\bthen\s+|\bdo\s+)"
    r"(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+|env\s+|time\s+|timeout\s+(?:-\S+\s+)*\S+\s+)*"
)
_LAUNCH = (
    r"(?:(?:npx|bunx|pnpm exec|yarn exec|uv run|poetry run|pipenv run|bundle exec)\s+"
    r"(?:-[\w-]+(?:=\S+)?\s+)*|\S*python[\w.]*\s+(?:-\w+\s+(?:[^-\s]\S*\s+)?)*?-m\s+)?"
)
_TOOLS = (
    r"(?:vitest|jest|mocha|ava|pytest|unittest|nose2|tox|nox|tsc|vue-tsc|eslint|biome|"
    r"prettier\s+--check|ruff|mypy|pyright|playwright\s+test|cypress\s+run|"
    r"cargo\s+(?:test|check|clippy|build)|go\s+(?:test|vet|build)|"
    r"dotnet\s+(?:test|build)|(?:\S*gradlew?|mvn)\s+\S*(?:test|check|build|verify)\S*|"
    r"make\s+(?:test|check|lint|build|verify)\S*|node\s+(?:--\S+\s+)*--test|"
    r"(?:npm|pnpm|yarn|bun)\s+(?:-\S+\s+(?:[^-\s]\S*\s+)?){0,9}(?:run\s+)?(?:-\S+\s+){0,9}"
    r"(?:test|check|lint|typecheck|build|verify|smoke|e2e|ci)[\w:.-]*)"
)
_SCRIPT = (
    r"(?:(?:\S*python[\w.]*|node|bash|sh|pwsh|powershell)(?:\.exe)?\s+(?:-\S+\s+(?:Bypass\s+)?)*"
    r"\"?\S*(?:check|verify|smoke|test|bench)[\w.-]*\.(?:py|ps1|sh|mjs|cjs|js|ts)\"?|"
    r"\S*python[\w.]*\s+\"?\S*ezpowers\.py\"?\s+verify)"
)
CHECK = re.compile(
    _BEFORE + r"(?:" + _LAUNCH + r"(?P<tool>" + _TOOLS + r")|(?P<script>" + _SCRIPT + r"))"
    r"(?![\w-])(?P<rest>[^;&|\n<>]*)"
)
# What a label may hold besides the tool. An option, its value, and quoted text
# can each be a secret in a shape nobody listed, so nothing else is shown.
LABEL_WORDS = {"run", "discover", "test", "check", "build", "verify", "lint", "--all", "--check", "--test"}
LABEL_FILE = re.compile(
    r"(?:.*[\\/])?([\w.*-]+\.(?:py|ps1|sh|mjs|cjs|jsx?|tsx?|rs|go|rb|java|kt|cs|csproj|sln|vue|svelte))(?:::.*)?"
)
LABEL_TESTS = re.compile(r"(?:\./)?tests?(?:[./\\][\w-]+)*[\\/]?")
LABEL_TESTS_PART = re.compile(r"[a-z_-]{0,30}|e2e|\w*[Tt]est\w*")
# A shell word: a quote may open in its middle, as in --header="a b".
WORD = re.compile(r"(?:\"[^\"]*\"?|'[^']*'?|[^\s\"'])+")
# Encoded data and minified code: no name, and slow to search.
LONG_WORD = re.compile(r"\S{300,}")
SCRIPT_NAME = re.compile(r"[\w.-]+\.(?:py|sh|ps1|mjs|cjs|js|ts|cmd|bat|exe)\b")
TOOL_RESULT_ID = re.compile(rb'"tool_use_id":\s*"([^"]+)"')
TIMESTAMP = re.compile(rb'"timestamp":\s*"([^"]+)"')

Events = dict[str, list[list[Any]]]
# What reading a damaged, unfinished, or unknown record raises. Such a record
# is left out and counted; it must not cost the user the rest of the week.
UNREADABLE = (AttributeError, KeyError, TypeError, ValueError, RecursionError)


class ReviewError(Exception):
    """A problem the user can act on."""


# --- reading one log -------------------------------------------------------


def new_events() -> Events:
    # Every entry starts with an id: a resumed or forked session repeats
    # records, and the id lets them count once.
    return {"steps": [], "stops": [], "checks": [], "hooks": [], "skipped": []}


def seconds(stamp: str) -> float:
    return dt.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def text_blocks(content: Any) -> list[str]:
    if isinstance(content, str):
        return [content]
    return [
        block["text"]
        for block in content or []
        if isinstance(block, dict)
        and str(block.get("type", "")).lower() in {"text", "input_text", "output_text"}
        and isinstance(block.get("text"), str)
    ]


def typed_text(content: Any) -> str:
    kept = [text.strip() for text in text_blocks(content)]
    return "\n".join(text for text in kept if text and not INJECTED.match(text))


def asks(text: str) -> bool:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return any(QUESTION_LINE.search(line) for line in lines[-12:])


def agreed(words: str) -> bool | None:
    """Whether a typed reply only accepts the offer; a bare option number does not tell."""
    if ONLY_NUMBERS.fullmatch(words):
        return None
    return len(words) <= 60 and AGREED.search(words) is not None and OBJECTS.search(words) is None


def all_recommended(answers: Iterable[tuple[list[Any], Any]]) -> bool | None:
    """Whether every question that marked a recommendation was answered with it."""
    verdicts = []
    for options, given in answers:
        marked = {
            str(option.get("label", ""))
            for option in options or []
            if RECOMMENDED.search(str(option.get("label", "")))
        }
        if marked and given:
            verdicts.append(set(given if isinstance(given, list) else [given]) <= marked)
    return all(verdicts) if verdicts else None


def plain(word: str) -> str:
    """The word without its quotes, or nothing when it is an option, an assignment, or an address."""
    # Judged before any path is cut: the end of `KEY=a/b` looks like a program.
    word = word.strip("\"'")
    return "" if word.startswith("-") or "=" in word or "://" in word else word


def program(word: str) -> str:
    """The name of a program, script, or target."""
    name = re.split(r"[\\/]", plain(word))[-1]
    return name if re.fullmatch(r"[\w.:][\w.:-]{0,39}", name) else ""


def script_words(words: list[str]) -> list[str]:
    """`run` and the script or target after a tool's name.

    Behind an option or a quote the last word may be a value that only looks
    like a script, so only a known word is shown there.
    """
    if not words:
        return []
    *between, name = words
    trusted = between[-1:] in ([], ["run"]) and not re.search(r"[\"']", " ".join(between))
    shown = name if name in LABEL_WORDS else program(name) if trusted else ""
    return ["run", shown] if "run" in between else [shown]


def label_word(word: str) -> str:
    if word in LABEL_WORDS:
        return word
    word = plain(word)
    if LABEL_TESTS.fullmatch(word) and all(map(LABEL_TESTS_PART.fullmatch, re.split(r"[./\\]", word))):
        return word
    file = LABEL_FILE.fullmatch(word)
    return file.group(1) if file else ""


def check_label(command: str) -> str | None:
    """The checks a command runs, short enough to recognise: the tool, known words, and file names."""
    labels: list[str] = []
    for match in CHECK.finditer(LONG_WORD.sub("_", command)):
        words = [label_word(word) for word in WORD.findall(match["rest"])]
        if match["tool"]:
            first, *more = match["tool"].split()
            words = [program(first), *script_words(more), *words]
        else:
            words = [*map(label_word, WORD.findall(match["script"])), *words]
        label = " ".join(word for word in words if word)[:60].rstrip() or "check"
        if label not in labels:
            labels.append(label)
    return " + ".join(labels[:3]) or None


def project_name(cwd: str) -> str:
    return re.split(r"[\\/]+", cwd.rstrip("\\/"))[-1] if cwd else ""


def hook_name(event: str, command: str) -> str:
    command = LONG_WORD.sub("_", command)
    names = SCRIPT_NAME.findall(command)
    names = [name for name in names if not re.match(r"(?:python|node|bash|sh|cmd|pwsh)", name)] or names
    return f"{event} {names[0] if names else program((WORD.findall(command) or [''])[0])}".strip()


class ClaudeLog:
    """One Claude Code transcript, read in order."""

    def __init__(self, since: str) -> None:
        self.since = since
        self.events = new_events()
        self.running: dict[str, tuple[str, str, str]] = {}
        self.dialogs: dict[str, str] = {}
        self.last_message: tuple[str, str] | None = None

    def read(self, path: str) -> Events:
        with open(path, "rb") as handle:
            for number, line in enumerate(handle):
                try:
                    self.line(line)
                except UNREADABLE:
                    self.events["skipped"].append([f"{path}|{number}"])
        return self.events

    def line(self, line: bytes) -> None:
        # Most of a transcript is tool output. Parse only what counts.
        if b'"durationMs"' in line and (b'"hook_' in line or b'"stop_hook_summary"' in line):
            self.parsed(line, self.hooks)
        elif b'"tool_result"' in line:
            self.tool_result(line)
        elif b'"type":"assistant"' in line:
            self.parsed(line, self.assistant)
        elif b'"type":"user"' in line and len(line) < 1_000_000:
            self.parsed(line, self.user)

    @staticmethod
    def parsed(line: bytes, use: Any) -> None:
        record = json.loads(line)
        if record.get("timestamp"):
            use(record)

    def assistant(self, record: dict[str, Any]) -> None:
        stamp = record["timestamp"]
        content = (record.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "text" and str(block.get("text") or "").strip():
                self.last_message = (stamp, block["text"])
            elif block.get("type") == "tool_use":
                self.last_message = None
                self.tool_use(block, record, stamp)

    def tool_use(self, block: dict[str, Any], record: dict[str, Any], stamp: str) -> None:
        key = str(block.get("id"))
        values = block.get("input") or {}
        if stamp >= self.since:
            self.events["steps"].append([key])
        if block.get("name") == "AskUserQuestion" and not record.get("isSidechain"):
            self.dialogs[key] = stamp
        elif block.get("name") in {"Bash", "PowerShell"} and not values.get("run_in_background"):
            label = check_label(str(values.get("command") or ""))
            if label:
                self.running[key] = (stamp, label, project_name(str(record.get("cwd") or "")))

    def tool_result(self, line: bytes) -> None:
        self.last_message = None
        stamp = TIMESTAMP.search(line)
        if not stamp or stamp.group(1).decode() < self.since:
            return
        now = seconds(stamp.group(1).decode())
        for found in TOOL_RESULT_ID.findall(line):
            key = found.decode("utf-8", "replace")
            if key in self.running:
                started, label, project = self.running.pop(key)
                self.events["checks"].append([key, max(0.0, now - seconds(started)), label, project])
            elif key in self.dialogs:
                waited = now - seconds(self.dialogs.pop(key))
                self.parsed(line, lambda record: self.dialog(record.get("toolUseResult"), key, waited))

    def dialog(self, result: Any, key: str, waited: float) -> None:
        if not isinstance(result, dict) or "answers" not in result:
            return
        questions = result.get("questions") or []
        answers = result.get("answers") or {}
        verdict = all_recommended((item.get("options"), answers.get(item.get("question"))) for item in questions)
        topic = str(questions[0].get("header") or "")[:40] if questions else ""
        self.events["stops"].append([key, verdict, waited, topic])

    def user(self, record: dict[str, Any]) -> None:
        if record.get("isSidechain") or record.get("isMeta") or record.get("isCompactSummary"):
            return
        words = typed_text((record.get("message") or {}).get("content"))
        if not words:
            return
        stamp = record["timestamp"]
        if self.last_message and stamp >= self.since and asks(self.last_message[1]):
            waited = seconds(stamp) - seconds(self.last_message[0])
            self.events["stops"].append([str(record.get("uuid") or stamp), agreed(words), waited, ""])
        self.last_message = None

    def hooks(self, record: dict[str, Any]) -> None:
        if record["timestamp"] < self.since:
            return
        found = []
        if record.get("subtype") == "stop_hook_summary":
            found = [("Stop", record.get("toolUseID"), item) for item in record.get("hookInfos") or []]
        item = record.get("attachment") or {}
        if str(item.get("type", "")).startswith("hook_"):
            found.append((str(item.get("hookEvent") or ""), f"{item.get('toolUseID')}|{item['type']}", item))
        for index, (event, owner, item) in enumerate(found):
            if isinstance(item.get("durationMs"), (int, float)):
                command = str(item.get("command") or "")
                key = f"{record['timestamp']}|{owner}|{command}|{index}"
                self.events["hooks"].append([key, item["durationMs"] / 1000, hook_name(event, command)])


class CodexLog:
    """One Codex rollout, read in order."""

    MARKS = (b'"CommandExecution"', b'"FileChange"', b'"message"', b"request_user_input", b'"function_call_output"')

    def __init__(self, since: str) -> None:
        self.since = since
        self.events = new_events()
        self.dialogs: dict[str, tuple[str, str]] = {}
        self.last_message: tuple[str, str] | None = None
        self.users_session = True

    def read(self, path: str) -> Events:
        with open(path, "rb") as handle:
            for number, line in enumerate(handle):
                if number and not any(mark in line for mark in self.MARKS):
                    continue
                try:
                    self.line(line, path)
                except UNREADABLE:
                    self.events["skipped"].append([f"{path}|{number}"])
        return self.events

    def line(self, line: bytes, path: str) -> None:
        record = json.loads(line)
        payload = record.get("payload") or {}
        stamp = record.get("timestamp") or ""
        if record.get("type") == "session_meta":
            # A subagent or an automatic reviewer has a parent; its messages
            # do not come from the user.
            self.users_session = not (payload.get("parent_thread_id") or isinstance(payload.get("source"), dict))
        elif payload.get("type") == "item_completed":
            self.item(payload.get("item") or {}, stamp)
        elif self.users_session and stamp:
            self.message(payload, stamp, path)

    def item(self, item: dict[str, Any], stamp: str) -> None:
        if item.get("type") not in {"CommandExecution", "FileChange"}:
            return
        self.last_message = None
        if stamp < self.since:
            return
        self.events["steps"].append([str(item.get("id"))])
        command = item.get("command")
        label = check_label(str(command[-1] if isinstance(command, list) and command else command or ""))
        if label:
            length = item.get("duration") or {}
            spent = float(length.get("secs") or 0) + float(length.get("nanos") or 0) / 1e9
            project = project_name(str(item.get("cwd") or ""))
            self.events["checks"].append([str(item.get("id")), spent, label, project])

    def message(self, payload: dict[str, Any], stamp: str, path: str) -> None:
        kind = payload.get("type")
        key = str(payload.get("call_id"))
        if kind == "function_call" and payload.get("name") == "request_user_input":
            self.dialogs[key] = (stamp, str(payload.get("arguments") or ""))
            self.last_message = None
        elif kind == "function_call_output" and key in self.dialogs:
            asked, arguments = self.dialogs.pop(key)
            if stamp >= self.since:
                verdict = self.dialog(arguments, str(payload.get("output") or ""))
                self.events["stops"].append([key, verdict, seconds(stamp) - seconds(asked), ""])
        elif kind == "message" and payload.get("role") == "assistant":
            self.last_message = (stamp, "\n".join(text_blocks(payload.get("content"))))
        elif kind == "message" and payload.get("role") == "user":
            words = typed_text(payload.get("content"))
            if not words:
                return
            if self.last_message and stamp >= self.since and asks(self.last_message[1]):
                waited = seconds(stamp) - seconds(self.last_message[0])
                self.events["stops"].append([f"{path}|{stamp}", agreed(words), waited, ""])
            self.last_message = None

    @staticmethod
    def dialog(arguments: str, output: str) -> bool | None:
        try:
            questions = json.loads(arguments)["questions"]
            answers = json.loads(output)["answers"]
            return all_recommended(
                (item.get("options"), (answers.get(item.get("id")) or {}).get("answers")) for item in questions
            )
        except (ValueError, KeyError, TypeError, AttributeError):
            return None


# --- putting the week together ---------------------------------------------


def log_files(since: float) -> list[tuple[str, str, int]]:
    claude = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude")
    codex = pathlib.Path(os.environ.get("CODEX_HOME") or pathlib.Path.home() / ".codex")
    found = []
    for host, root, pattern in (
        ("claude", claude / "projects", "*.jsonl"),
        ("codex", codex / "sessions", "rollout-*.jsonl"),
    ):
        for path in root.rglob(pattern) if root.is_dir() else []:
            try:
                info = path.stat()
            except OSError:
                continue
            if info.st_mtime >= since and info.st_size:
                found.append((host, str(path), info.st_size))
    return sorted(found, key=lambda item: -item[2])


def read_log(job: tuple[str, str, str]) -> Events:
    host, path, since = job
    try:
        return (ClaudeLog if host == "claude" else CodexLog)(since).read(path)
    except OSError:
        return new_events()


def read_all(files: list[tuple[str, str, int]], since: str) -> Iterator[Events]:
    jobs = [(host, path, since) for host, path, _ in files]
    if sum(size for _, _, size in files) < POOL_BYTES:
        yield from map(read_log, jobs)
        return
    with ProcessPoolExecutor(max(1, min(8, (os.cpu_count() or 2) - 1))) as pool:
        yield from pool.map(read_log, jobs, chunksize=2)


def summarize(parts: Iterable[Events]) -> tuple[dict[str, Any], dict[str, Any]]:
    unique: dict[str, dict[str, list[Any]]] = defaultdict(dict)
    for part in parts:
        for name, items in part.items():
            for item in items:
                unique[name].setdefault(item[0], item)
    stops, checks, hooks = (list(unique[name].values()) for name in ("stops", "checks", "hooks"))
    judged = [item[1] for item in stops if item[1] is not None]
    numbers = {
        "tool_steps": len(unique["steps"]),
        "question_stops": len(stops),
        "question_stops_agreed_percent": round(100 * sum(judged) / len(judged)) if judged else None,
        "answer_wait_minutes": round(statistics.median(item[2] for item in stops) / 60, 1) if stops else None,
        "check_hours": round(sum(item[1] for item in checks) / 3600, 2),
        "checks_over_10_minutes": sum(item[1] >= LONG_CHECK_SECONDS for item in checks),
        "hook_hours": round(sum(item[1] for item in hooks) / 3600, 2),
    }

    def costliest(items: list[list[Any]], first: int, count: int) -> list[tuple[Any, int, float]]:
        totals: dict[Any, list[float]] = defaultdict(lambda: [0, 0.0])
        for item in items:
            totals[tuple(item[first:])][0] += 1
            totals[tuple(item[first:])][1] += item[1]
        rows = [(key, int(runs), round(spent / 3600, 2)) for key, (runs, spent) in totals.items()]
        return sorted(rows, key=lambda row: -row[2])[:count]

    topics: dict[str, int] = defaultdict(int)
    for item in stops:
        if item[1] and item[3]:
            topics[item[3]] += 1
    details = {
        "costliest_checks": [
            {"check": label, "project": project, "runs": runs, "hours": hours}
            for (label, project), runs, hours in costliest(checks, 2, 5)
        ],
        "costliest_hooks": [
            {"hook": label, "runs": runs, "hours": hours} for (label,), runs, hours in costliest(hooks, 2, 3)
        ],
        "topics_answered_as_recommended": sorted(topics, key=lambda topic: -topics[topic])[:8],
        "skipped_records": len(unique["skipped"]),
    }
    return numbers, details


# --- state -----------------------------------------------------------------


def state_path() -> pathlib.Path:
    override = os.environ.get("EZPOWERS_REVIEW_STATE")
    if override:
        return pathlib.Path(override)
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or pathlib.Path.home() / "AppData" / "Local"
        return pathlib.Path(base) / "EZPowers" / "session-review.json"
    base = os.environ.get("XDG_STATE_HOME") or pathlib.Path.home() / ".local" / "state"
    return pathlib.Path(base) / "ezpowers" / "session-review.json"


def check_state(state: Any) -> None:
    """Raise when a part that is used later has another form."""
    if state["schema_version"] != 1 or not all(isinstance(state[name], list) for name in ("reviews", "changes")):
        raise ValueError("unknown format")
    if state["last_review"] and dt.datetime.fromisoformat(state["last_review"]).tzinfo is None:
        raise ValueError("last_review has no time zone")
    for item in (*state["reviews"], *state["changes"]):
        dt.date.fromisoformat(item["date"])
    for item in state["reviews"]:
        if any(not isinstance(item["numbers"].get(name), (int, float, type(None))) for name in NUMBERS):
            raise ValueError("a review holds something else than numbers")
    for item in state["changes"]:
        if item["answer"] not in ("yes", "no") or item["metric"] not in (None, *NUMBERS) or not item["change"]:
            raise ValueError("a change has an unknown form")


def load_state() -> dict[str, Any]:
    path = state_path()
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        check_state(state)
    except FileNotFoundError:
        return {"schema_version": 1, "last_review": None, "reviews": [], "changes": []}
    except (OSError, *UNREADABLE) as error:
        raise ReviewError(f"cannot read {path} ({error}); move it away to start again") from error
    return state


def save_state(state: dict[str, Any]) -> None:
    path = state_path()
    state["reviews"] = state["reviews"][-MAX_REVIEWS:]
    state["changes"] = state["changes"][-MAX_CHANGES:]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, name = tempfile.mkstemp(dir=path.parent, prefix=".session-review-")
        try:
            with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
                json.dump(state, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            os.replace(name, path)
        except BaseException:
            pathlib.Path(name).unlink(missing_ok=True)
            raise
    except OSError as error:
        raise ReviewError(f"cannot write {path} ({error})") from error


def rate(numbers: dict[str, Any], metric: str | None) -> float | None:
    value = numbers.get(metric) if metric else None
    if value is None or metric not in PER_THOUSAND_STEPS:
        return value
    return round(1000 * value / numbers["tool_steps"], 3) if numbers.get("tool_steps") else None


def last_change(state: dict[str, Any], numbers: dict[str, Any], today: dt.date) -> dict[str, Any] | None:
    """The last accepted change and whether its number improved since.

    None once taking it back was offered, whatever the user answered: the same
    question must not come every week.
    """
    change = None
    for item in state["changes"]:
        if item.get("takes_back"):
            change = None
        elif item["answer"] == "yes":
            change = item
    if change is None:
        return None
    earlier = [item for item in state["reviews"] if item["date"] <= change["date"]]
    before = rate(earlier[-1]["numbers"], change["metric"]) if earlier else None
    now = rate(numbers, change["metric"])
    if (today - dt.date.fromisoformat(change["date"])).days < PERIOD_DAYS:
        result = "too early"
    elif before is None or now is None:
        result = "unknown"
    elif now <= before * 0.9:
        result = "better"
    else:
        result = "worse" if now >= before * 1.1 else "about the same"
    unit = "per 1,000 tool steps" if change["metric"] in PER_THOUSAND_STEPS else None
    return {**change, "before": before, "now": now, "unit": unit, "result": result}


def report(force: bool, days: int, now: dt.datetime) -> dict[str, Any]:
    state = load_state()
    last_review = state.get("last_review")
    if last_review and not force:
        due = dt.datetime.fromisoformat(last_review) + dt.timedelta(days=PERIOD_DAYS)
        if now < due:
            return {"due": False, "next_review": due.date().isoformat()}
    # Take the week before the slow part, so two sessions that end together
    # do not both make an offer.
    save_state({**state, "last_review": now.isoformat(timespec="seconds")})
    try:
        start = now - dt.timedelta(days=days)
        since = start.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        numbers, details = summarize(read_all(log_files(start.timestamp()), since))
    except BaseException:
        save_state({**load_state(), "last_review": last_review})
        raise
    state = load_state()
    previous = state["reviews"][-1] if state["reviews"] else None
    change = last_change(state, numbers, now.date())
    state["reviews"].append({"date": now.date().isoformat(), "days": days, "numbers": numbers})
    save_state(state)
    return {
        "due": True,
        "since": start.date().isoformat(),
        "numbers": numbers,
        "previous": previous,
        "details": details,
        "last_change": change,
        "declined": [item["change"] for item in state["changes"] if item["answer"] == "no"],
        "how_to_read": [
            "question_stops: question dialogs, and replies to a message that ended with a question",
            "question_stops_agreed_percent: the reply only accepted what was recommended; a lower bound",
            "check_hours: tests, builds, and other checks, added up over parallel agents; "
            "commands sent to the background are not timed",
            "hook_hours: Claude Code only",
            "last_change.result: unknown means that no number was kept for it, not that it failed",
            "skipped_records: damaged or unfinished log lines that were left out",
        ],
    }


def record(answer: str, change: str, metric: str | None, takes_back: bool, now: dt.datetime) -> dict[str, Any]:
    change = " ".join(change.split())
    if not change or len(change) > MAX_CHANGE_LENGTH:
        raise ReviewError(f"--change must be one line of 1 to {MAX_CHANGE_LENGTH} characters")
    state = load_state()
    entry = {"date": now.date().isoformat(), "answer": answer, "change": change, "metric": metric}
    if takes_back:
        entry["takes_back"] = True
    state["changes"].append(entry)
    save_state(state)
    return {"recorded": entry}


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    show = commands.add_parser("report", help="print this week's numbers when a review is due")
    show.add_argument("--force", action="store_true", help="report even if the last review was this week")
    show.add_argument("--days", type=int, default=PERIOD_DAYS, choices=range(1, 32), metavar="1-31")
    keep = commands.add_parser("record", help="keep the user's answer to an offered change")
    keep.add_argument("--answer", required=True, choices=("yes", "no"))
    keep.add_argument("--change", required=True, help="the offered change in one line")
    keep.add_argument("--metric", choices=NUMBERS[1:], help="the number it should improve, when there is one")
    keep.add_argument("--takes-back", action="store_true", help="the offer was to undo the last accepted change")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    now = dt.datetime.now().astimezone()
    try:
        if args.command == "report":
            result = report(args.force, args.days, now)
        else:
            result = record(args.answer, args.change, args.metric, args.takes_back, now)
    except ReviewError as error:
        print(f"session-review: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
