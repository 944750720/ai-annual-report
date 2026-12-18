"""Shared reader for OpenCode-style storage (OpenCode and the new Kilo Code), SQLite first, legacy JSON second."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import clip, open_sqlite, parse_ts, read_json, safe_files


def _num(v) -> int:
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _cost(v) -> float | None:
    if isinstance(v, dict):
        v = v.get("amount", v.get("value"))
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _loads(raw):
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8", "replace")
    if not isinstance(raw, str):
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


def _model_of(data: dict) -> str:
    m = data.get("modelID")
    if isinstance(m, str) and m:
        return m
    model = data.get("model")
    if isinstance(model, dict):
        m = model.get("id") or model.get("modelID")
        if isinstance(m, str):
            return m
    if isinstance(model, str):
        return model
    return ""


def _token_event(ts, data: dict) -> Event:
    tokens = data.get("tokens") if isinstance(data.get("tokens"), dict) else {}
    cache = tokens.get("cache") if isinstance(tokens.get("cache"), dict) else {}
    return Event(
        ts=ts,
        role="assistant",
        model=_model_of(data),
        input_tokens=_num(tokens.get("input")),
        output_tokens=_num(tokens.get("output")),
        reasoning_tokens=_num(tokens.get("reasoning")),
        cache_read_tokens=_num(cache.get("read")),
        cache_write_tokens=_num(cache.get("write")),
        cost_usd=_cost(data.get("cost")),
    )


def _time_created(data: dict, fallback=None):
    t = data.get("time") if isinstance(data.get("time"), dict) else {}
    return parse_ts(t.get("created")) or parse_ts(fallback)


class _Builder:
    def __init__(self, harness: str):
        self.harness = harness
        self.sessions: dict[str, Session] = {}
        self.order: list[str] = []

    def session(self, sid: str) -> Session:
        s = self.sessions.get(sid)
        if s is None:
            s = Session(harness=self.harness, session_id=sid)
            self.sessions[sid] = s
            self.order.append(sid)
        return s

    def add_v1_message(self, sid: str, mid: str, data: dict, parts: list[dict], row_ts=None) -> None:
        s = self.session(sid)
        ts = _time_created(data, row_ts)
        role = data.get("role")
        if not s.project:
            path = data.get("path")
            if isinstance(path, dict) and isinstance(path.get("cwd"), str):
                s.project = path["cwd"]
        if role == "user":
            texts = []
            for p in parts:
                if p.get("type") != "text" or p.get("synthetic") or p.get("ignored"):
                    continue
                t = p.get("text")
                if isinstance(t, str) and t.strip():
                    texts.append(t)
            if ts is not None and texts:
                s.events.append(Event(ts=ts, role="user"))
                text = clip("\n".join(texts))
                if text:
                    s.user_texts.append(text)
        elif role == "assistant":
            if ts is not None:
                s.events.append(_token_event(ts, data))
            for p in parts:
                if p.get("type") != "tool":
                    continue
                st = p.get("state") if isinstance(p.get("state"), dict) else {}
                stime = st.get("time") if isinstance(st.get("time"), dict) else {}
                pts = parse_ts(stime.get("start")) or parse_ts(p.get("_row_ts")) or ts
                name = p.get("tool")
                if pts is not None and isinstance(name, str) and name:
                    s.events.append(Event(ts=pts, role="tool", tool=name))

    def add_v2_message(self, sid: str, mtype: str, data: dict, row_ts, extra_tools: list[tuple]) -> None:
        s = self.session(sid)
        ts = _time_created(data, row_ts)
        if mtype == "user":
            text = data.get("text")
            if ts is not None and isinstance(text, str) and text.strip():
                s.events.append(Event(ts=ts, role="user"))
                c = clip(text)
                if c:
                    s.user_texts.append(c)
        elif mtype == "assistant":
            if ts is not None:
                s.events.append(_token_event(ts, data))
            seen: set[str] = set()
            for item in data.get("content") or []:
                if not isinstance(item, dict) or item.get("type") != "tool":
                    continue
                name = item.get("name")
                key = str(item.get("id") or id(item))
                if key in seen or not isinstance(name, str) or not name:
                    continue
                seen.add(key)
                t = item.get("time") if isinstance(item.get("time"), dict) else {}
                pts = parse_ts(t.get("created")) or ts
                if pts is not None:
                    s.events.append(Event(ts=pts, role="tool", tool=name))
            for key, name, pts in extra_tools:
                if key and key in seen:
                    continue
                if key:
                    seen.add(key)
                pts = parse_ts(pts) or ts
                if pts is not None and name:
                    s.events.append(Event(ts=pts, role="tool", tool=name))

    def finish(self) -> list[Session]:
        out = []
        for sid in self.order:
            s = self.sessions[sid]
            if not s.title and s.user_texts:
                s.title = s.user_texts[0]
            s.events.sort(key=lambda e: e.ts)
            out.append(s)
        return out


def _tables(conn) -> set[str]:
    try:
        return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    except sqlite3.Error:
        return set()


def _columns(conn, table: str) -> set[str]:
    try:
        return {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
    except sqlite3.Error:
        return set()


def _apply_meta(s: Session, row: dict) -> None:
    if row.get("title") and not s.title:
        s.title = clip(row["title"])
    if row.get("directory") and not s.project:
        s.project = str(row["directory"])
    if row.get("parent_id"):
        s.is_subagent = True
    add = row.get("summary_additions")
    rem = row.get("summary_deletions")
    if isinstance(add, int) and add > s.lines_added:
        s.lines_added = add
    if isinstance(rem, int) and rem > s.lines_removed:
        s.lines_removed = rem


def _db_parts(conn) -> dict[str, list[dict]]:
    parts: dict[str, list[dict]] = {}
    sql = (
        "SELECT message_id, time_created, json_extract(data,'$.type'), json_extract(data,'$.tool'), "
        "CASE WHEN json_extract(data,'$.type')='text' THEN json_extract(data,'$.text') END, "
        "json_extract(data,'$.synthetic'), json_extract(data,'$.ignored'), "
        "json_extract(data,'$.state.time.start') FROM part ORDER BY message_id, id"
    )
    try:
        for mid, rts, ptype, tool, text, syn, ign, start in conn.execute(sql):
            parts.setdefault(mid, []).append(
                {
                    "type": ptype,
                    "tool": tool,
                    "text": text,
                    "synthetic": bool(syn),
                    "ignored": bool(ign),
                    "state": {"time": {"start": start}},
                    "_row_ts": rts,
                }
            )
        return parts
    except sqlite3.Error:
        parts.clear()
    try:
        for mid, rts, raw in conn.execute("SELECT message_id, time_created, data FROM part ORDER BY message_id, id"):
            d = _loads(raw)
            if isinstance(d, dict):
                d["_row_ts"] = rts
                parts.setdefault(mid, []).append(d)
    except sqlite3.Error:
        pass
    return parts


def _v2_tools(conn) -> dict[str, list[tuple]]:
    out: dict[str, list[tuple]] = {}
    try:
        rows = conn.execute(
            "SELECT message_id, call_id, time_created, json_extract(data,'$.name') FROM session_part "
            "WHERE type='tool' ORDER BY message_id, ordinal"
        )
        for mid, call_id, rts, name in rows:
            out.setdefault(mid, []).append((call_id, name, rts))
    except sqlite3.Error:
        pass
    return out


def _read_db(path: Path, b: _Builder, done: set[str]) -> None:
    conn = open_sqlite(path)
    if conn is None:
        return
    try:
        tables = _tables(conn)
        metas: dict[str, dict] = {}
        for table in ("session", "session_v2"):
            if table not in tables:
                continue
            cols = _columns(conn, table)
            want = [c for c in ("id", "title", "directory", "parent_id", "time_created", "summary_additions", "summary_deletions") if c in cols]
            if "id" not in want:
                continue
            try:
                for r in conn.execute(f'SELECT {", ".join(want)} FROM "{table}"'):
                    row = dict(zip(want, r))
                    metas.setdefault(row["id"], {}).update({k: v for k, v in row.items() if v is not None})
            except sqlite3.Error:
                continue
        local: set[str] = set()
        if "message" in tables:
            parts = _db_parts(conn) if "part" in tables else {}
            try:
                rows = conn.execute("SELECT id, session_id, time_created, data FROM message ORDER BY session_id, time_created, id")
                for mid, sid, rts, raw in rows:
                    if sid in done:
                        continue
                    data = _loads(raw)
                    if not isinstance(data, dict):
                        continue
                    local.add(sid)
                    b.add_v1_message(sid, mid, data, parts.get(mid, []), rts)
            except sqlite3.Error:
                pass
        if "session_message" in tables:
            cols = _columns(conn, "session_message")
            tools = _v2_tools(conn) if "session_part" in tables else {}
            order = "seq" if "seq" in cols else "time_created"
            try:
                rows = conn.execute(f"SELECT id, session_id, type, time_created, data FROM session_message ORDER BY session_id, {order}")
                for mid, sid, mtype, rts, raw in rows:
                    if sid in done or sid in local:
                        continue
                    if mtype not in ("user", "assistant"):
                        continue
                    data = _loads(raw)
                    if not isinstance(data, dict):
                        continue
                    b.add_v2_message(sid, mtype, data, rts, tools.get(mid, []))
            except sqlite3.Error:
                pass
        for sid, row in metas.items():
            if sid in done:
                continue
            _apply_meta(b.session(sid), row)
        done.update(metas.keys())
        done.update(b.sessions.keys())
    finally:
        try:
            conn.close()
        except sqlite3.Error:
            pass


def _read_json_storage(storage: Path, b: _Builder, done: set[str]) -> None:
    infos: dict[str, dict] = {}
    for f in safe_files(storage / "session", "*/ses_*.json"):
        d = read_json(f)
        if isinstance(d, dict):
            infos[d.get("id") or f.stem] = d
    msg_dirs: dict[str, Path] = {}
    for base in (storage / "message", storage / "session" / "message"):
        if base.is_dir():
            try:
                for p in base.iterdir():
                    if p.is_dir() and p.name.startswith("ses_"):
                        msg_dirs.setdefault(p.name, p)
            except OSError:
                continue
    for sid in list(infos.keys()) + [k for k in msg_dirs if k not in infos]:
        if sid in done:
            continue
        mdir = msg_dirs.get(sid)
        msgs = []
        if mdir is not None:
            for f in safe_files(mdir, "*.json"):
                d = read_json(f)
                if isinstance(d, dict):
                    msgs.append(d)
        msgs.sort(key=lambda d: ((d.get("time") or {}).get("created") or 0, str(d.get("id") or "")))
        for d in msgs:
            mid = d.get("id") or ""
            parts = []
            for pdir in (storage / "part" / mid, storage / "session" / "part" / sid / mid):
                if mid and pdir.is_dir():
                    for f in safe_files(pdir, "*.json"):
                        p = read_json(f)
                        if isinstance(p, dict):
                            parts.append(p)
                    break
            parts.sort(key=lambda p: str(p.get("id") or ""))
            b.add_v1_message(sid, mid, d, parts)
        info = infos.get(sid)
        if info:
            row = {
                "title": info.get("title"),
                "directory": info.get("directory"),
                "parent_id": info.get("parentID"),
            }
            summ = info.get("summary") if isinstance(info.get("summary"), dict) else {}
            row["summary_additions"] = summ.get("additions")
            row["summary_deletions"] = summ.get("deletions")
            _apply_meta(b.session(sid), row)
        done.add(sid)


def db_files(data_dir: Path, app: str) -> list[Path]:
    """Return the OpenCode-style database files (app.db and app-<channel>.db) in data_dir."""
    out = []
    for pattern in (f"{app}.db", f"{app}-*.db", "opencode.db", "opencode-*.db"):
        for f in safe_files(data_dir, pattern):
            if f not in out:
                out.append(f)
    return out


def has_data(data_dir: Path, app: str) -> bool:
    """Return True when data_dir holds a database or a legacy JSON session store."""
    if db_files(data_dir, app):
        return True
    storage = data_dir / "storage"
    return (storage / "session").is_dir() or (storage / "message").is_dir()


def collect(harness: str, data_dir: Path, app: str) -> Iterator[Session]:
    """Yield every session found in one OpenCode-style data directory."""
    b = _Builder(harness)
    done: set[str] = set()
    for f in db_files(data_dir, app):
        try:
            _read_db(f, b, done)
        except Exception:
            continue
    storage = data_dir / "storage"
    if storage.is_dir():
        try:
            _read_json_storage(storage, b, done)
        except Exception:
            pass
    for s in b.finish():
        if s.events:
            yield s
