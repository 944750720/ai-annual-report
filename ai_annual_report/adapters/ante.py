"""Antigma Ante CLI: per-session events.jsonl under ~/.ante/sessions/<session-id>/."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_jsonl, safe_files
from ._bits import env_path, token_event

NAME = "ante"
LABEL = "Ante"
PATHS = ["~/.ante/sessions/<session-id>/events.jsonl"]


def _files() -> list[Path]:
    root = (env_path("ANTE_HOME") or HOME / ".ante") / "sessions"
    return sorted(safe_files(root, "*/events.jsonl"))


def detect() -> bool:
    """Return True when any Ante session event log exists."""
    return bool(_files())


def _model_id(start: dict) -> str:
    m = start.get("model")
    if isinstance(m, dict):
        m = m.get("id") or m.get("name")
    return str(m or "")


def _parse(path: Path) -> Session | None:
    s = Session(harness=NAME, session_id=path.parent.name)
    model = ""
    title = ""
    replies: list[Event] = []
    usages: list[Event] = []
    final_usage = None
    for rec in read_jsonl(path):
        ev = rec.get("event")
        ts = parse_ts(rec.get("timestamp"))
        if isinstance(ev, str):
            ev = {ev: None}
        if not isinstance(ev, dict) or len(ev) != 1 or ts is None:
            continue
        (kind, body), = ev.items()
        if kind in ("SessionStart", "SessionUpdated") and isinstance(body, dict):
            s.session_id = str(body.get("session_id") or s.session_id)
            s.project = str(body.get("cwd") or s.project)
            model = _model_id(body) or model
            title = str(body.get("title") or title)
        elif kind == "UserInput":
            text = body if isinstance(body, str) else (body.get("text") if isinstance(body, dict) else "")
            if isinstance(text, str) and text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        elif kind == "AgentMessage":
            replies.append(Event(ts=ts, role="assistant", model=model))
        elif kind == "ToolStart" and isinstance(body, dict):
            s.events.append(Event(ts=ts, role="tool", model=model, tool=str(body.get("name") or "")))
        elif kind == "UsageUpdate" and isinstance(body, dict) and isinstance(body.get("usage"), dict):
            usages.append(token_event(ts, model, body["usage"]))
        elif kind == "SessionEnd" and isinstance(body, dict) and isinstance(body.get("usage"), dict):
            final_usage = token_event(ts, model, body["usage"])
    if usages:
        s.events.extend(usages)
    else:
        if final_usage is not None:
            if replies:
                final_usage.ts = replies[-1].ts
                replies[-1] = final_usage
            else:
                replies.append(final_usage)
        s.events.extend(replies)
    s.events.sort(key=lambda e: e.ts)
    s.title = clip(title) or (s.user_texts[0] if s.user_texts else "")
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield sessions; UsageUpdate deltas become assistant events, else replies carry the SessionEnd total."""
    for p in _files():
        try:
            s = _parse(p)
        except Exception:
            continue
        if s:
            yield s
