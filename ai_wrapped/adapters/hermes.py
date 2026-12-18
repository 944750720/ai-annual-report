"""Nous Research Hermes Agent: SQLite state.db (sessions, messages, session_model_usage) under ~/.hermes."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, safe_files
from ._bits import env_path, loads, num, sqlite_rows, unique_dirs

NAME = "hermes"
LABEL = "Hermes Agent"
PATHS = ["~/.hermes/state.db", "~/.hermes/profiles/<name>/state.db"]


def _dbs() -> list[Path]:
    homes = unique_dirs([env_path("HERMES_HOME"), HOME / ".hermes"])
    out: list[Path] = []
    for h in homes:
        out.extend(safe_files(h, "state.db"))
        out.extend(safe_files(h / "profiles", "*/state.db"))
    return sorted(set(out))


def detect() -> bool:
    """Return True when a Hermes state database exists."""
    return bool(_dbs())


def _tool_names(raw) -> list[str]:
    calls = loads(raw)
    names = []
    for c in calls if isinstance(calls, list) else []:
        if isinstance(c, dict):
            fn = c.get("function") if isinstance(c.get("function"), dict) else {}
            names.append(str(fn.get("name") or c.get("name") or ""))
    return names


def _is_sub(row: dict) -> bool:
    if row.get("source") == "tool":
        return True
    cfg = loads(row.get("model_config"))
    return isinstance(cfg, dict) and bool(cfg.get("_delegate_from") or cfg.get("_subagent_id"))


def _usage_from(row: dict, ts, model: str) -> Event:
    cost = row.get("actual_cost_usd")
    if cost is None:
        cost = row.get("estimated_cost_usd", row.get("cost_usd", row.get("cost")))
    return Event(
        ts=ts, role="assistant", model=model,
        input_tokens=num(row.get("input_tokens")),
        output_tokens=num(row.get("output_tokens")),
        cache_read_tokens=num(row.get("cache_read_tokens")),
        cache_write_tokens=num(row.get("cache_write_tokens")),
        reasoning_tokens=num(row.get("reasoning_tokens")),
        cost_usd=float(cost) if isinstance(cost, (int, float)) else None,
    )


def _read(db: Path) -> Iterator[Session]:
    data = sqlite_rows(db, {
        "sessions": "SELECT * FROM sessions",
        "messages": "SELECT session_id, role, content, tool_calls, tool_name, timestamp FROM messages ORDER BY session_id, timestamp",
        "session_model_usage": "SELECT * FROM session_model_usage",
    })
    msgs: dict[str, list[dict]] = {}
    for m in data["messages"]:
        msgs.setdefault(str(m.get("session_id")), []).append(m)
    usage: dict[str, list[dict]] = {}
    for u in data["session_model_usage"]:
        usage.setdefault(str(u.get("session_id")), []).append(u)
    for row in data["sessions"]:
        sid = str(row.get("id"))
        model = str(row.get("model") or "")
        s = Session(harness=NAME, session_id=sid, project=str(row.get("cwd") or ""), is_subagent=_is_sub(row))
        last_ts = parse_ts(row.get("started_at"))
        for m in msgs.get(sid, []):
            ts = parse_ts(m.get("timestamp"))
            if ts is None:
                continue
            last_ts = ts
            role = m.get("role")
            if role == "user":
                text = m.get("content") if isinstance(m.get("content"), str) else ""
                s.events.append(Event(ts=ts, role="user"))
                if text.strip():
                    s.user_texts.append(clip(text))
            elif role == "assistant":
                s.events.append(Event(ts=ts, role="assistant", model=model))
                for name in _tool_names(m.get("tool_calls")):
                    s.events.append(Event(ts=ts, role="tool", model=model, tool=name))
        end_ts = parse_ts(row.get("last_activity_at")) or parse_ts(row.get("ended_at")) or last_ts
        if end_ts is not None:
            rows = usage.get(sid) or ([row] if any(num(row.get(k)) for k in ("input_tokens", "output_tokens", "cache_read_tokens")) else [])
            last = next((e for e in reversed(s.events) if e.role == "assistant"), None)
            for u in rows:
                ev = _usage_from(u, end_ts, str(u.get("model") or model))
                if last is not None:
                    ev.ts = last.ts
                    s.events[s.events.index(last)] = ev
                    last = None
                else:
                    s.events.append(ev)
        title = row.get("title")
        s.title = clip(title) if isinstance(title, str) and title.strip() else (s.user_texts[0] if s.user_texts else "")
        if s.events:
            yield s


def collect() -> Iterator[Session]:
    """Yield sessions; Hermes only keeps per-session cumulative tokens, emitted as one usage event per model at session end."""
    for db in _dbs():
        try:
            yield from _read(db)
        except Exception:
            continue
