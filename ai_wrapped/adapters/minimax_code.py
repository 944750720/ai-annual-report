"""MiniMax Code (`mcode`): local runtime SQLite at ~/.minimax/v2/sqlite/runtime-state.sqlite with per-turn token rows."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, safe_files, text_of
from ._bits import env_path, loads, num, sqlite_rows, unique_dirs

NAME = "minimax-code"
LABEL = "MiniMax Code"
PATHS = ["~/.minimax/v2/sqlite/runtime-state.sqlite", "~/.minimax-<profile>/v2/sqlite/runtime-state.sqlite"]

_TOOL_PARTS = ("toolCall", "tool_use", "tool-call", "tool")


def _dbs() -> list[Path]:
    cands = [env_path("MINIMAX_DATA_DIR"), env_path("MAVIS_DATA_DIR"), HOME / ".minimax"]
    try:
        cands.extend(p for p in sorted(HOME.glob(".minimax-*")) if p.name != ".minimax-code")
    except OSError:
        pass
    return sorted({p for r in unique_dirs(cands) for p in safe_files(r / "v2" / "sqlite", "runtime-state.sqlite")})


def detect() -> bool:
    """Return True when a MiniMax Code runtime database exists."""
    return bool(_dbs())


def _first_str(d: dict, *keys) -> str:
    for k in keys:
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return v
    return ""


def _read(db: Path) -> Iterator[Session]:
    data = sqlite_rows(db, {
        "local_runtime_sessions": "SELECT * FROM local_runtime_sessions",
        "local_runtime_message_rows": "SELECT * FROM local_runtime_message_rows ORDER BY session_id, created_at_ms",
        "local_runtime_token_usage": "SELECT * FROM local_runtime_token_usage",
    })
    sessions: dict[str, Session] = {}

    def get(sid) -> Session:
        sid = str(sid)
        if sid not in sessions:
            sessions[sid] = Session(harness=NAME, session_id=sid)
        return sessions[sid]

    for row in data["local_runtime_sessions"]:
        s = get(row.get("session_id"))
        rec = loads(row.get("record_json"))
        if isinstance(rec, dict):
            s.title = clip(_first_str(rec, "title", "name"))
            s.project = _first_str(rec, "cwd", "workingDirectory", "working_directory", "projectPath", "workspace")
            s.is_subagent = bool(rec.get("parentSessionId") or rec.get("parent_session_id"))
    for row in data["local_runtime_message_rows"]:
        ts = parse_ts(row.get("created_at_ms"))
        if ts is None:
            continue
        s = get(row.get("session_id"))
        msg = loads(row.get("data_json"))
        msg = msg if isinstance(msg, dict) else {}
        inner = msg.get("message") if isinstance(msg.get("message"), dict) else msg
        role = row.get("role")
        if role == "user":
            content = inner.get("content")
            if isinstance(content, list) and any(isinstance(p, dict) and p.get("type") in ("tool_result", "toolResult") for p in content):
                continue
            text = text_of(content)
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        elif role == "assistant":
            for p in inner.get("content") if isinstance(inner.get("content"), list) else []:
                if isinstance(p, dict) and p.get("type") in _TOOL_PARTS:
                    s.events.append(Event(ts=ts, role="tool", tool=str(p.get("name") or p.get("toolName") or "")))
    for row in data["local_runtime_token_usage"]:
        ts = parse_ts(row.get("ts"))
        if ts is None:
            continue
        cost = row.get("cost_usd")
        get(row.get("session_id")).events.append(Event(
            ts=ts, role="assistant", model=str(row.get("model") or ""),
            input_tokens=num(row.get("input_tokens")), output_tokens=num(row.get("output_tokens")),
            cache_read_tokens=num(row.get("cache_read_tokens")), cache_write_tokens=num(row.get("cache_write_tokens")),
            reasoning_tokens=num(row.get("reasoning_tokens")),
            cost_usd=float(cost) if isinstance(cost, (int, float)) else None,
        ))
    for s in sessions.values():
        if s.events:
            s.events.sort(key=lambda e: e.ts)
            if not s.title and s.user_texts:
                s.title = s.user_texts[0]
            yield s


def collect() -> Iterator[Session]:
    """Yield sessions; assistant events come from per-turn token rows, user and tool events from message rows."""
    for db in _dbs():
        try:
            yield from _read(db)
        except Exception:
            continue
