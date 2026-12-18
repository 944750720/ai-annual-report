"""Claude Code CLI and desktop Code-tab transcripts stored as JSONL under ~/.claude/projects."""

from __future__ import annotations

import json
import os
import re
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, is_secret_path, parse_ts, safe_files

NAME = "claude-code"
LABEL = "Claude Code"
PATHS = ["~/.claude/projects", "~/.config/claude/projects", "$CLAUDE_CONFIG_DIR/projects"]

_REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
_NOISE_PREFIXES = (
    "<command-name>",
    "<command-message>",
    "<command-args>",
    "<local-command-stdout>",
    "<local-command-stderr>",
    "<local-command-caveat>",
    "<bash-input>",
    "<bash-stdout>",
    "<bash-stderr>",
    "<task-notification>",
    "<system-reminder>",
    "<user-prompt-submit-hook>",
    "[Request interrupted",
    "Caveat: The messages below",
    "This session is being continued",
)
_HUMAN_TURNS = (None, "", "human")


def _roots() -> list[Path]:
    """Return every existing projects directory, de-duplicated by real path."""
    candidates = []
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    if env:
        for part in env.split(","):
            part = part.strip()
            if part:
                candidates.append(Path(part).expanduser() / "projects")
    candidates.append(HOME / ".claude" / "projects")
    candidates.append(HOME / ".config" / "claude" / "projects")
    seen: set[str] = set()
    roots = []
    for c in candidates:
        try:
            if not c.is_dir():
                continue
            key = str(c.resolve())
        except OSError:
            continue
        if key not in seen:
            seen.add(key)
            roots.append(c)
    return roots


def detect() -> bool:
    """Return True when at least one transcript file exists."""
    for root in _roots():
        for _ in safe_files(root, "**/*.jsonl"):
            return True
    return False


def _birth(path: Path) -> tuple[float, str]:
    """Sort key that puts originally created transcripts before forks and resumed copies."""
    try:
        st = path.stat()
        return (getattr(st, "st_birthtime", st.st_mtime), str(path))
    except OSError:
        return (0.0, str(path))


def _identity(path: Path) -> tuple[str, bool]:
    """Derive a session id from the file path and whether it is a subagent transcript."""
    parts = path.parts
    if "subagents" in parts:
        i = parts.index("subagents")
        parent = parts[i - 1] if i > 0 else ""
        return f"{parent}/{path.stem}", True
    return path.stem, False


def _user_text(obj: dict) -> str | None:
    """Return the prompt text of a genuine human message, or None for anything else."""
    if obj.get("isMeta") or obj.get("isCompactSummary") or obj.get("isVisibleInTranscriptOnly"):
        return None
    if obj.get("turnOrigin") not in _HUMAN_TURNS:
        return None
    if obj.get("promptSource") == "system":
        return None
    origin = obj.get("origin")
    if isinstance(origin, dict) and origin.get("kind") not in _HUMAN_TURNS:
        return None
    msg = obj.get("message")
    if not isinstance(msg, dict) or msg.get("role", "user") != "user":
        return None
    content = msg.get("content")
    has_image = False
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        texts = []
        for part in content:
            if not isinstance(part, dict):
                continue
            kind = part.get("type")
            if kind == "tool_result":
                return None
            if kind == "text" and isinstance(part.get("text"), str):
                texts.append(part["text"])
            elif kind in ("image", "document"):
                has_image = True
        text = "\n".join(texts)
    else:
        return None
    text = _REMINDER.sub("", text).strip()
    if not text:
        return "" if has_image else None
    if text.startswith(_NOISE_PREFIXES):
        return None
    return text


_WANTED = ('"type":"user"', '"type":"assistant"', '"type":"custom-title"', '"type":"ai-title"', '"type":"summary"', '"type":"cost-state"')


def _records(path: Path) -> Iterator[dict]:
    """Yield only the JSONL records the report needs, skipping tool output without parsing it."""
    if is_secret_path(path):
        return
    try:
        with open(path, "rb") as f:
            for raw in f:
                head = raw[:400]
                if b'"type":"user"' in head or b'"type": "user"' in head:
                    if b'"tool_result"' in raw[:2000]:
                        continue
                elif not any(w.encode() in raw[:600] for w in _WANTED) and b'"type"' in head and b'"assistant"' not in raw[:600]:
                    continue
                try:
                    obj = json.loads(raw)
                except ValueError:
                    continue
                if isinstance(obj, dict):
                    yield obj
    except OSError:
        return


def _usage_int(usage: dict, key: str) -> int:
    v = usage.get(key)
    return v if isinstance(v, int) and v > 0 else 0


def _parse_file(path: Path, seen_msg: set, seen_user: set, seen_tool: set) -> Session | None:
    """Parse one transcript, skipping records already attributed to an earlier file."""
    session_id, is_sub = _identity(path)
    file_session = path.stem if not is_sub else ""
    groups: dict[str, dict] = {}
    order: list[str] = []
    events: list[Event] = []
    user_texts: list[str] = []
    project = ""
    custom_title = ai_title = summary = ""
    lines_added = lines_removed = 0

    for obj in _records(path):
        kind = obj.get("type")
        if kind == "custom-title" and isinstance(obj.get("customTitle"), str):
            custom_title = obj["customTitle"]
            continue
        if kind == "ai-title" and isinstance(obj.get("aiTitle"), str):
            ai_title = obj["aiTitle"]
            continue
        if kind == "summary" and isinstance(obj.get("summary"), str):
            summary = obj["summary"]
            continue
        if kind == "cost-state":
            if not file_session or obj.get("sessionId") == file_session:
                a, r = obj.get("totalLinesAdded"), obj.get("totalLinesRemoved")
                if isinstance(a, int):
                    lines_added = a
                if isinstance(r, int):
                    lines_removed = r
            continue
        if kind not in ("user", "assistant"):
            continue
        if obj.get("isSidechain"):
            is_sub = True
        if not project and isinstance(obj.get("cwd"), str):
            project = obj["cwd"]
        ts = parse_ts(obj.get("timestamp"))
        if ts is None:
            continue

        if kind == "user":
            if is_sub:
                continue
            uid = obj.get("uuid")
            if uid and uid in seen_user:
                continue
            text = _user_text(obj)
            if text is None:
                continue
            if uid:
                seen_user.add(uid)
            events.append(Event(ts=ts, role="user"))
            if text and not user_texts:
                user_texts.append(clip(text))
            continue

        msg = obj.get("message")
        if not isinstance(msg, dict):
            continue
        model = msg.get("model") or ""
        if model == "<synthetic>" or obj.get("isApiErrorMessage"):
            continue
        key = msg.get("id") or obj.get("requestId") or obj.get("uuid")
        if not key or key in seen_msg:
            continue
        g = groups.get(key)
        if g is None:
            g = {"ts": ts, "model": model, "in": 0, "out": 0, "cr": 0, "cw": 0, "think": 0}
            groups[key] = g
            order.append(key)
        if model:
            g["model"] = model
        usage = msg.get("usage")
        if isinstance(usage, dict):
            g["in"] = max(g["in"], _usage_int(usage, "input_tokens"))
            g["out"] = max(g["out"], _usage_int(usage, "output_tokens"))
            g["cr"] = max(g["cr"], _usage_int(usage, "cache_read_input_tokens"))
            g["cw"] = max(g["cw"], _usage_int(usage, "cache_creation_input_tokens"))
            details = usage.get("output_tokens_details")
            if isinstance(details, dict):
                g["think"] = max(g["think"], _usage_int(details, "thinking_tokens"))
        content = msg.get("content")
        if isinstance(content, list):
            for part in content:
                if not isinstance(part, dict) or part.get("type") not in ("tool_use", "server_tool_use"):
                    continue
                tid = part.get("id") or f"{key}:{part.get('name')}"
                if tid in seen_tool:
                    continue
                seen_tool.add(tid)
                events.append(Event(ts=ts, role="tool", model=g["model"], tool=str(part.get("name") or "")))

    for key in order:
        seen_msg.add(key)
        g = groups[key]
        events.append(
            Event(
                ts=g["ts"],
                role="assistant",
                model=g["model"],
                input_tokens=g["in"],
                output_tokens=g["out"],
                cache_read_tokens=g["cr"],
                cache_write_tokens=g["cw"],
                reasoning_tokens=g["think"],
            )
        )

    if not events:
        return None
    events.sort(key=lambda e: e.ts)
    title = custom_title or ai_title or summary or (user_texts[0] if user_texts else "")
    return Session(
        harness=NAME,
        session_id=session_id,
        events=events,
        title=clip(title),
        project=project,
        is_subagent=is_sub,
        lines_added=lines_added,
        lines_removed=lines_removed,
    )


def collect() -> Iterator[Session]:
    """Yield every Claude Code session, counting records copied by resume or fork only once."""
    files: list[Path] = []
    seen_paths: set[str] = set()
    for root in _roots():
        for p in safe_files(root, "**/*.jsonl"):
            try:
                key = str(p.resolve())
            except OSError:
                key = str(p)
            if key not in seen_paths:
                seen_paths.add(key)
                files.append(p)
    files.sort(key=_birth)
    seen_msg: set = set()
    seen_user: set = set()
    seen_tool: set = set()
    seen_ids: set = set()
    for path in files:
        try:
            session = _parse_file(path, seen_msg, seen_user, seen_tool)
        except Exception:
            continue
        if session is None:
            continue
        if session.session_id in seen_ids:
            session.session_id = f"{session.session_id}@{path.parent.name}"
        seen_ids.add(session.session_id)
        yield session
