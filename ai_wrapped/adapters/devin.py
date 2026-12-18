"""Devin CLI (Cognition): SQLite sessions.db under ~/.local/share/devin/cli, or per-session log.jsonl in files mode."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._bits import env_path, loads, sqlite_rows, token_event, unique_dirs

NAME = "devin"
LABEL = "Devin CLI"
PATHS = [
    "~/.local/share/devin/cli/sessions.db (sessions, message_nodes)",
    "~/.local/share/devin/cli/sessions/<id>/{meta.json,log.jsonl} (DEVIN_SESSION_STORE=files)",
    "~/.local/share/cognition/cli (pre-2026.3 location)",
]


def _roots() -> list[Path]:
    data = env_path("XDG_DATA_HOME") or HOME / ".local" / "share"
    return unique_dirs([
        env_path("DEVIN_SESSIONS_DIR"),
        data / "devin" / "cli",
        data / "devin" / "cli-federal",
        HOME / ".local" / "share" / "cognition" / "cli",
    ])


def _dbs() -> list[Path]:
    return sorted({p for r in _roots() for p in safe_files(r, "sessions.db")})


def _logs() -> list[Path]:
    return sorted({p for r in _roots() for p in safe_files(r / "sessions", "*/log.jsonl")})


def detect() -> bool:
    """Return True when a Devin CLI session store exists."""
    return bool(_dbs() or _logs())


def _apply(s: Session, msg: dict, ts, seen: set) -> None:
    meta = msg.get("metadata") if isinstance(msg.get("metadata"), dict) else {}
    ts = parse_ts(meta.get("created_at")) or ts
    if ts is None:
        return
    role = msg.get("role")
    if role == "user":
        if meta.get("is_user_input") is False:
            return
        text = text_of(msg.get("content"))
        if text.strip():
            s.events.append(Event(ts=ts, role="user"))
            s.user_texts.append(clip(text))
    elif role == "assistant":
        rid = meta.get("request_id")
        if rid:
            if rid in seen:
                return
            seen.add(rid)
        model = str(meta.get("generation_model") or "")
        metrics = meta.get("metrics") if isinstance(meta.get("metrics"), dict) else {}
        s.events.append(token_event(ts, model, metrics))
        for call in msg.get("tool_calls") or []:
            if isinstance(call, dict):
                fn = call.get("function") if isinstance(call.get("function"), dict) else {}
                s.events.append(Event(ts=ts, role="tool", model=model, tool=str(call.get("name") or fn.get("name") or "")))


def _finish(s: Session, title, model: str) -> Session | None:
    for e in s.events:
        if e.role == "assistant" and not e.model:
            e.model = model
    s.title = clip(title) if isinstance(title, str) and title.strip() else (s.user_texts[0] if s.user_texts else "")
    return s if s.events else None


def _from_db(db: Path, seen: set) -> Iterator[Session]:
    data = sqlite_rows(db, {
        "sessions": "SELECT * FROM sessions",
        "message_nodes": "SELECT session_id, created_at, chat_message FROM message_nodes ORDER BY session_id, row_id",
    })
    nodes: dict[str, list[dict]] = {}
    for n in data["message_nodes"]:
        nodes.setdefault(str(n.get("session_id")), []).append(n)
    for row in data["sessions"]:
        sid = str(row.get("id"))
        s = Session(harness=NAME, session_id=sid, project=str(row.get("working_directory") or ""))
        for n in nodes.get(sid, []):
            msg = loads(n.get("chat_message"))
            if isinstance(msg, dict):
                _apply(s, msg, parse_ts(n.get("created_at")), seen)
        done = _finish(s, row.get("title"), str(row.get("model") or ""))
        if done:
            yield done


def _from_log(log: Path, seen: set) -> Session | None:
    meta = read_json(log.parent / "meta.json")
    meta = meta if isinstance(meta, dict) else {}
    nodes: dict[str, tuple] = {}
    for rec in read_jsonl(log):
        node = rec.get("node") if isinstance(rec.get("node"), dict) else None
        if rec.get("kind") != "node" or node is None:
            continue
        nodes[str(node.get("id"))] = (rec.get("at"), node.get("message"))
    s = Session(harness=NAME, session_id=str(meta.get("id") or log.parent.name),
                project=str(meta.get("working_directory") or meta.get("cwd") or ""))
    for at, msg in nodes.values():
        if isinstance(msg, dict):
            _apply(s, msg, parse_ts(at), seen)
    return _finish(s, meta.get("title"), str(meta.get("model") or ""))


def collect() -> Iterator[Session]:
    """Yield sessions from sessions.db and files-mode logs, counting each model request once."""
    seen: set = set()
    ids: set[str] = set()
    for db in _dbs():
        try:
            for s in _from_db(db, seen):
                ids.add(s.session_id)
                yield s
        except Exception:
            continue
    for log in _logs():
        try:
            s = _from_log(log, seen)
        except Exception:
            continue
        if s and s.session_id not in ids:
            yield s
