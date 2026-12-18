"""Zed editor Agent Panel threads stored in the threads.db SQLite database."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, open_sqlite, parse_ts
from ._fmt_helpers import zstd_decompress

NAME = "zed"
LABEL = "Zed Agent"
PATHS = ["~/Library/Application Support/Zed/threads/threads.db", "~/.local/share/zed/threads/threads.db"]

DBS = [APP_SUPPORT / "Zed" / "threads" / "threads.db", HOME / ".local" / "share" / "zed" / "threads" / "threads.db"]


def detect() -> bool:
    return any(p.is_file() for p in DBS)


def _num(d: dict, key: str) -> int:
    v = d.get(key)
    return int(v) if isinstance(v, (int, float)) and v > 0 else 0


def _usage_event(ts, model: str, u: dict) -> Event:
    return Event(ts=ts, role="assistant", model=model, input_tokens=_num(u, "input_tokens"),
                 output_tokens=_num(u, "output_tokens"),
                 cache_read_tokens=_num(u, "cache_read_input_tokens"),
                 cache_write_tokens=_num(u, "cache_creation_input_tokens"))


def _user_text(content) -> str:
    if isinstance(content, str):
        return content
    texts = []
    for part in content if isinstance(content, list) else []:
        if isinstance(part, dict) and isinstance(part.get("Text"), str):
            texts.append(part["Text"])
        elif isinstance(part, str):
            texts.append(part)
    return "\n".join(texts)


def _decode(data_type, blob):
    if isinstance(blob, str):
        blob = blob.encode("utf-8")
    if not isinstance(blob, (bytes, bytearray)):
        return None
    kind = str(data_type or "").strip().lower()
    if kind == "zstd":
        blob = zstd_decompress(bytes(blob))
        if blob is None:
            return None
    try:
        return json.loads(bytes(blob).decode("utf-8", errors="replace"))
    except ValueError:
        return None


def _thread_session(row: dict) -> Session | None:
    created = parse_ts(row.get("created_at"))
    updated = parse_ts(row.get("updated_at"))
    start = created or updated
    end = updated or created
    if start is None:
        return None
    sess = Session(harness=NAME, session_id=str(row.get("id")))
    folders = row.get("folder_paths")
    if isinstance(folders, str):
        first = next((line.strip() for line in folders.splitlines() if line.strip()), "")
        sess.project = first
    thread = _decode(row.get("data_type"), row.get("data"))
    summary = row.get("summary") if isinstance(row.get("summary"), str) else ""
    if not isinstance(thread, dict):
        sess.events.append(Event(ts=start, role="user"))
        sess.title = clip(summary)
        return sess
    if thread.get("imported"):
        return None
    model_info = thread.get("model") if isinstance(thread.get("model"), dict) else {}
    model = str(model_info.get("model") or "")
    tool_events = []
    agent_count = 0
    for msg in thread.get("messages") or []:
        if not isinstance(msg, dict):
            continue
        if isinstance(msg.get("User"), dict):
            text = _user_text(msg["User"].get("content"))
            if text.strip():
                sess.events.append(Event(ts=start, role="user"))
                sess.user_texts.append(clip(text))
        elif isinstance(msg.get("Agent"), dict):
            agent_count += 1
            for part in msg["Agent"].get("content") or []:
                if isinstance(part, dict) and isinstance(part.get("ToolUse"), dict):
                    tool_events.append(Event(ts=end, role="tool", model=model,
                                             tool=str(part["ToolUse"].get("name") or "")))
    per_request = thread.get("request_token_usage")
    usages = [u for u in per_request.values() if isinstance(u, dict)] if isinstance(per_request, dict) else []
    if usages:
        sess.events.extend(_usage_event(end, model, u) for u in usages)
    else:
        cumulative = thread.get("cumulative_token_usage")
        if agent_count or isinstance(cumulative, dict):
            for _ in range(max(agent_count - 1, 0)):
                sess.events.append(Event(ts=end, role="assistant", model=model))
            sess.events.append(_usage_event(end, model, cumulative if isinstance(cumulative, dict) else {}))
    sess.events.extend(tool_events)
    title = thread.get("title") if isinstance(thread.get("title"), str) else ""
    sess.title = clip(title or summary) or (sess.user_texts[0] if sess.user_texts else "")
    if not sess.events:
        sess.events.append(Event(ts=start, role="user"))
    return sess


def _rows(db: Path) -> list[dict]:
    conn = open_sqlite(db)
    if conn is None:
        return []
    try:
        cols = {r[1] for r in conn.execute("PRAGMA table_info(threads)").fetchall()}
        if "id" not in cols:
            return []
        wanted = ["id", "summary", "updated_at", "created_at", "folder_paths", "data_type", "data"]
        select = ", ".join(c if c in cols else f"NULL AS {c}" for c in wanted)
        return [dict(r) for r in conn.execute(f"SELECT {select} FROM threads").fetchall()]
    except Exception:
        return []
    finally:
        try:
            conn.close()
        except Exception:
            pass


def collect() -> Iterator[Session]:
    seen: set[str] = set()
    for db in DBS:
        if not db.is_file():
            continue
        for row in _rows(db):
            try:
                s = _thread_session(row)
            except Exception:
                continue
            if s and s.session_id not in seen:
                seen.add(s.session_id)
                yield s
