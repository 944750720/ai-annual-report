"""Z.ai ZCode CLI agent: SQLite ~/.zcode/cli/db/db.sqlite with per-request model_usage and tool_usage rows."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, safe_files, text_of
from ._bits import env_path, loads, num, sqlite_rows, unique_dirs

NAME = "zcode"
LABEL = "ZCode"
PATHS = ["~/.zcode/cli/db/db.sqlite (session, model_usage, tool_usage)"]


def _dbs() -> list[Path]:
    roots = unique_dirs([env_path("ZCODE_DATA_BASE_DIR"), HOME / ".zcode" / "cli" / "db"])
    return sorted({p for r in roots for p in safe_files(r, "db.sqlite")})


def detect() -> bool:
    """Return True when the ZCode CLI database exists."""
    return bool(_dbs())


def _ts(row: dict, *keys):
    for k in keys:
        ts = parse_ts(row.get(k))
        if ts:
            return ts
    return None


def _read(db: Path) -> Iterator[Session]:
    data = sqlite_rows(db, {
        "session": "SELECT * FROM session",
        "model_usage": "SELECT * FROM model_usage",
        "tool_usage": "SELECT * FROM tool_usage",
        "message": "SELECT * FROM message",
        "messages": "SELECT * FROM messages",
    })
    sessions: dict[str, Session] = {}

    def get(sid) -> Session:
        sid = str(sid)
        if sid not in sessions:
            sessions[sid] = Session(harness=NAME, session_id=sid)
        return sessions[sid]

    for row in data["session"]:
        s = get(row.get("id"))
        s.project = str(row.get("directory") or row.get("cwd") or "")
        if isinstance(row.get("title"), str):
            s.title = clip(row["title"])
        if row.get("parent_id") or row.get("parentID"):
            s.is_subagent = True
    for row in data["model_usage"]:
        ts = _ts(row, "started_at", "completed_at", "created_at")
        if ts is None:
            continue
        cr, cw = num(row.get("cache_read_input_tokens")), num(row.get("cache_creation_input_tokens"))
        get(row.get("session_id")).events.append(Event(
            ts=ts, role="assistant", model=str(row.get("model_id") or row.get("model") or ""),
            input_tokens=max(num(row.get("input_tokens")) - cr - cw, 0),
            output_tokens=num(row.get("output_tokens")),
            cache_read_tokens=cr, cache_write_tokens=cw,
            reasoning_tokens=num(row.get("reasoning_tokens")),
        ))
    for row in data["tool_usage"]:
        ts = _ts(row, "started_at", "created_at", "completed_at")
        if ts is not None:
            get(row.get("session_id")).events.append(Event(ts=ts, role="tool", tool=str(row.get("tool_name") or "")))
    for row in data["message"] + data["messages"]:
        if row.get("role") != "user" or row.get("session_id") is None:
            continue
        ts = _ts(row, "created_at", "time_created", "timestamp")
        if ts is None:
            continue
        content = row.get("content")
        parsed = loads(content)
        text = text_of(parsed) if parsed is not None else (content if isinstance(content, str) else "")
        s = get(row.get("session_id"))
        s.events.append(Event(ts=ts, role="user"))
        if text.strip():
            s.user_texts.append(clip(text))
    for s in sessions.values():
        if s.events:
            s.events.sort(key=lambda e: e.ts)
            if not s.title and s.user_texts:
                s.title = s.user_texts[0]
            yield s


def collect() -> Iterator[Session]:
    """Yield sessions; model_usage.input_tokens includes cache reads/writes and is reduced to the uncached part."""
    for db in _dbs():
        try:
            yield from _read(db)
        except Exception:
            continue
