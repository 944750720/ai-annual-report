"""Block Goose sessions from sessions.db (messages + usage_ledger), falling back to legacy JSONL files."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, open_sqlite, parse_ts, read_jsonl, safe_files

NAME = "goose"
LABEL = "Goose"
PATHS = [
    "~/.local/share/goose/sessions/sessions.db",
    "~/Library/Application Support/goose/sessions/sessions.db",
    "~/.local/share/goose/sessions/*.jsonl",
]

SESSION_DIRS = [
    HOME / ".local" / "share" / "goose" / "sessions",
    APP_SUPPORT / "goose" / "sessions",
    HOME / ".local" / "share" / "Block" / "goose" / "sessions",
    APP_SUPPORT / "Block" / "goose" / "sessions",
]


def _dbs() -> list[Path]:
    out = []
    for d in SESSION_DIRS:
        f = d / "sessions.db"
        try:
            if f.is_file() and f.resolve() not in [o.resolve() for o in out]:
                out.append(f)
        except OSError:
            continue
    return out


def _jsonls() -> list[Path]:
    out = []
    for d in SESSION_DIRS:
        out.extend(safe_files(d, "*.jsonl"))
    return out


def detect() -> bool:
    """Return True when a Goose session database or legacy JSONL session exists."""
    return bool(_dbs()) or bool(_jsonls())


def _num(v) -> int:
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _loads(raw):
    if not isinstance(raw, str) or not raw:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


def _model_name(raw) -> str:
    cfg = _loads(raw)
    if isinstance(cfg, dict):
        m = cfg.get("model_name") or cfg.get("model")
        if isinstance(m, str):
            return m
    return ""


def _apply_message(s: Session, role, content, ts, meta, with_assistant: bool, model: str) -> None:
    items = content if isinstance(content, list) else []
    if role == "user":
        if isinstance(meta, dict) and meta.get("userVisible") is False:
            return
        if any(isinstance(c, dict) and c.get("type") == "toolResponse" for c in items):
            return
        texts = [c.get("text") for c in items if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str)]
        text = "\n".join(t for t in texts if t.strip())
        if text.strip():
            s.events.append(Event(ts=ts, role="user"))
            c = clip(text)
            if c:
                s.user_texts.append(c)
    elif role == "assistant":
        if with_assistant:
            s.events.append(Event(ts=ts, role="assistant", model=model))
        for c in items:
            if not isinstance(c, dict) or c.get("type") != "toolRequest":
                continue
            call = c.get("toolCall") if isinstance(c.get("toolCall"), dict) else {}
            value = call.get("value") if isinstance(call.get("value"), dict) else call
            name = value.get("name") if isinstance(value, dict) else None
            if isinstance(name, str) and name:
                s.events.append(Event(ts=ts, role="tool", tool=name))


def _session_totals(s: Session, row: dict, model: str) -> None:
    inp = _num(row.get("accumulated_input_tokens") or row.get("input_tokens"))
    cr = _num(row.get("accumulated_cache_read_tokens") or row.get("cache_read_tokens"))
    cw = _num(row.get("accumulated_cache_write_tokens") or row.get("cache_write_tokens"))
    out = _num(row.get("accumulated_output_tokens") or row.get("output_tokens"))
    cost = row.get("accumulated_cost")
    if not (inp or out or cr or cw):
        return
    target = None
    for e in reversed(s.events):
        if e.role == "assistant":
            target = e
            break
    if target is None:
        if not s.events:
            return
        target = Event(ts=s.events[-1].ts, role="assistant", model=model)
        s.events.append(target)
    target.input_tokens = max(0, inp - cr - cw) if inp >= cr + cw else inp
    target.output_tokens = out
    target.cache_read_tokens = cr
    target.cache_write_tokens = cw
    try:
        target.cost_usd = None if cost is None else float(cost)
    except (TypeError, ValueError):
        target.cost_usd = None


def _read_db(path: Path, seen: set[str]) -> Iterator[Session]:
    conn = open_sqlite(path)
    if conn is None:
        return
    try:
        try:
            rows = [dict(r) for r in conn.execute("SELECT * FROM sessions")]
        except sqlite3.Error:
            return
        ledger: dict[str, list] = {}
        try:
            for r in conn.execute(
                "SELECT session_id, created_timestamp, model, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens, cost FROM usage_ledger ORDER BY id"
            ):
                ledger.setdefault(r[0], []).append(tuple(r))
        except sqlite3.Error:
            pass
        msgs: dict[str, list] = {}
        try:
            cols = {r[1] for r in conn.execute("PRAGMA table_info(messages)")}
            meta_col = "metadata_json" if "metadata_json" in cols else "NULL"
            for r in conn.execute(f"SELECT session_id, role, content_json, created_timestamp, {meta_col} FROM messages ORDER BY id"):
                msgs.setdefault(r[0], []).append(tuple(r))
        except sqlite3.Error:
            pass
        for row in rows:
            sid = str(row.get("id") or "")
            if not sid or sid in seen:
                continue
            seen.add(sid)
            try:
                s = Session(harness=NAME, session_id=sid)
                s.project = str(row.get("working_dir") or "")
                title = row.get("name") or row.get("description") or ""
                s.title = clip(title) if isinstance(title, str) else ""
                stype = str(row.get("session_type") or "")
                s.is_subagent = bool(row.get("parent_session_id")) or stype in ("sub_agent", "subagent")
                model = _model_name(row.get("model_config_json"))
                led = ledger.get(sid) or []
                fallback_ts = parse_ts(row.get("created_at"))
                for _, created, role, content, meta in [(m[0], m[3], m[1], m[2], m[4]) for m in msgs.get(sid, [])]:
                    ts = parse_ts(created) or fallback_ts
                    if ts is None:
                        continue
                    _apply_message(s, role, _loads(content), ts, _loads(meta), not led, model)
                for _, created, lmodel, inp, out, cr, cw, cost in led:
                    ts = parse_ts(created) or fallback_ts
                    if ts is None:
                        continue
                    inp, cr, cw = _num(inp), _num(cr), _num(cw)
                    try:
                        cost = None if cost is None else float(cost)
                    except (TypeError, ValueError):
                        cost = None
                    s.events.append(
                        Event(
                            ts=ts,
                            role="assistant",
                            model=str(lmodel or model),
                            input_tokens=inp - cr - cw if inp >= cr + cw else inp,
                            output_tokens=_num(out),
                            cache_read_tokens=cr,
                            cache_write_tokens=cw,
                            cost_usd=cost,
                        )
                    )
                if not led:
                    _session_totals(s, row, model)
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


def _read_jsonl(path: Path, seen: set[str]) -> Session | None:
    sid = path.stem
    if sid in seen:
        return None
    s = Session(harness=NAME, session_id=sid)
    header: dict = {}
    for i, obj in enumerate(read_jsonl(path)):
        if i == 0 and "role" not in obj:
            header = obj
            s.project = str(obj.get("working_dir") or "")
            if isinstance(obj.get("description"), str):
                s.title = clip(obj["description"])
            continue
        ts = parse_ts(obj.get("created"))
        if ts is None:
            continue
        _apply_message(s, obj.get("role"), obj.get("content"), ts, obj.get("metadata"), True, "")
    _session_totals(s, header, "")
    if not s.title and s.user_texts:
        s.title = s.user_texts[0]
    if not s.events:
        return None
    s.events.sort(key=lambda e: e.ts)
    return s


def collect() -> Iterator[Session]:
    """Yield every Goose session; legacy JSONL files are only read for ids missing from the database."""
    seen: set[str] = set()
    for db in _dbs():
        try:
            yield from _read_db(db, seen)
        except Exception:
            continue
    for f in _jsonls():
        try:
            s = _read_jsonl(f, seen)
        except Exception:
            continue
        if s is not None:
            seen.add(s.session_id)
            yield s
