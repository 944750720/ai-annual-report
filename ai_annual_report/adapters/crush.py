"""Charm Crush sessions from per-project .crush/crush.db databases."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, open_sqlite, parse_ts, read_json
from ._scan import find_named

NAME = "crush"
LABEL = "Crush"
PATHS = [
    "~/.local/share/crush/projects.json -> <data_dir>/crush.db",
    "<project>/.crush/crush.db (scanned under ~/Code, ~/Projects, ... depth <= 3)",
]

PROJECTS_JSON = HOME / ".local" / "share" / "crush" / "projects.json"


def _dbs() -> list[tuple[Path, str]]:
    out: list[tuple[Path, str]] = []
    seen: set[str] = set()

    def add(db: Path, project: str) -> None:
        try:
            if not db.is_file():
                return
            key = str(db.resolve())
        except OSError:
            return
        if key not in seen:
            seen.add(key)
            out.append((db, project))

    data = read_json(PROJECTS_JSON)
    if isinstance(data, dict):
        for p in data.get("projects") or []:
            if isinstance(p, dict) and isinstance(p.get("data_dir"), str):
                add(Path(p["data_dir"]).expanduser() / "crush.db", str(p.get("path") or ""))
    add(HOME / ".local" / "share" / "crush" / "crush.db", "")
    for d in find_named(".crush", max_depth=3, is_dir=True):
        add(d / "crush.db", str(d.parent))
    return out


def detect() -> bool:
    """Return True when at least one Crush database is found."""
    return bool(_dbs())


def _parts(raw) -> list[dict]:
    if not isinstance(raw, str):
        return []
    try:
        v = json.loads(raw)
    except ValueError:
        return []
    return [p for p in v if isinstance(p, dict)] if isinstance(v, list) else []


def _read(db: Path, project: str, seen: set[str]) -> Iterator[Session]:
    conn = open_sqlite(db)
    if conn is None:
        return
    try:
        try:
            sessions = [dict(r) for r in conn.execute("SELECT * FROM sessions")]
        except sqlite3.Error:
            return
        msgs: dict[str, list] = {}
        try:
            for r in conn.execute("SELECT session_id, role, parts, model, created_at FROM messages ORDER BY created_at, rowid"):
                msgs.setdefault(r[0], []).append(tuple(r))
        except sqlite3.Error:
            pass
        for row in sessions:
            sid = str(row.get("id") or "")
            if not sid or sid in seen:
                continue
            seen.add(sid)
            try:
                s = Session(harness=NAME, session_id=sid, project=project)
                if isinstance(row.get("title"), str):
                    s.title = clip(row["title"])
                s.is_subagent = bool(row.get("parent_session_id"))
                for _, role, raw, model, created in msgs.get(sid, []):
                    ts = parse_ts(created)
                    if ts is None:
                        continue
                    parts = _parts(raw)
                    if role == "user":
                        texts = []
                        for p in parts:
                            d = p.get("data") if isinstance(p.get("data"), dict) else {}
                            if p.get("type") == "text" and isinstance(d.get("text"), str) and not d.get("hidden"):
                                texts.append(d["text"])
                        text = "\n".join(texts)
                        if text.strip():
                            s.events.append(Event(ts=ts, role="user"))
                            c = clip(text)
                            if c:
                                s.user_texts.append(c)
                    elif role == "assistant":
                        s.events.append(Event(ts=ts, role="assistant", model=str(model or "")))
                        for p in parts:
                            d = p.get("data") if isinstance(p.get("data"), dict) else {}
                            if p.get("type") == "tool_call" and isinstance(d.get("name"), str) and d["name"]:
                                s.events.append(Event(ts=ts, role="tool", tool=d["name"]))
                cost = row.get("cost")
                last = next((e for e in reversed(s.events) if e.role == "assistant"), None)
                if last is not None and cost:
                    try:
                        last.cost_usd = float(cost)
                    except (TypeError, ValueError):
                        pass
                if not s.title and s.user_texts:
                    s.title = s.user_texts[0]
                if s.events:
                    s.events.sort(key=lambda e: e.ts)
                    yield s
            except Exception:
                continue
    finally:
        try:
            conn.close()
        except sqlite3.Error:
            pass


def collect() -> Iterator[Session]:
    """Yield every Crush session; Crush keeps no per-call token counts, only a cumulative session cost."""
    seen: set[str] = set()
    for db, project in _dbs():
        try:
            yield from _read(db, project, seen)
        except Exception:
            continue
