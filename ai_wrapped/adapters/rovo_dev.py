"""Atlassian Rovo Dev CLI sessions: ~/.rovodev/sessions/<id>/{session_context.json,metadata.json} (pydantic-ai messages)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files, text_of
from ._bits import token_event

NAME = "rovo-dev"
LABEL = "Rovo Dev CLI"
PATHS = ["~/.rovodev/sessions/<session-id>/{session_context.json,metadata.json}"]

_ROOT = HOME / ".rovodev" / "sessions"


def _files() -> list[Path]:
    return sorted(safe_files(_ROOT, "**/session_context.json"))


def detect() -> bool:
    """Return True when any Rovo Dev session context exists."""
    return bool(_files())


def _usage_event(ts, model: str, usage: dict) -> Event:
    if "input_tokens" not in usage and "request_tokens" in usage:
        usage = dict(usage, input_tokens=usage.get("request_tokens"), output_tokens=usage.get("response_tokens"))
    return token_event(ts, model, usage, input_includes_cache=True)


def _parse(path: Path) -> Session | None:
    ctx = read_json(path)
    if not isinstance(ctx, dict):
        return None
    meta = read_json(path.parent / "metadata.json")
    meta = meta if isinstance(meta, dict) else {}
    s = Session(
        harness=NAME,
        session_id=str(ctx.get("id") or path.parent.name),
        project=str(ctx.get("workspace_path") or meta.get("workspace") or ""),
        is_subagent=bool(meta.get("parent_session_id") or meta.get("parent_id")),
    )
    base = parse_ts(meta.get("created_at"))
    for msg in ctx.get("message_history") or []:
        if not isinstance(msg, dict):
            continue
        ts = parse_ts(msg.get("timestamp"))
        parts = [p for p in msg.get("parts") or [] if isinstance(p, dict)]
        if ts is None:
            ts = next((parse_ts(p.get("timestamp")) for p in parts if parse_ts(p.get("timestamp"))), None) or base
        if ts is None:
            continue
        kind = msg.get("kind")
        if kind == "request":
            for p in parts:
                if p.get("part_kind") == "user-prompt":
                    text = text_of(p.get("content"))
                    if text.strip():
                        s.events.append(Event(ts=ts, role="user"))
                        s.user_texts.append(clip(text))
        elif kind == "response":
            details = msg.get("provider_details") if isinstance(msg.get("provider_details"), dict) else {}
            model = str(msg.get("model_name") or details.get("model") or "")
            s.events.append(_usage_event(ts, model, msg.get("usage") if isinstance(msg.get("usage"), dict) else {}))
            for p in parts:
                if p.get("part_kind") == "tool-call":
                    s.events.append(Event(ts=ts, role="tool", model=model, tool=str(p.get("tool_name") or "")))
    if not s.events and base is not None:
        for m in ctx.get("conversation") or []:
            if isinstance(m, dict) and m.get("role") == "user":
                text = text_of(m.get("content"))
                if text.strip():
                    s.events.append(Event(ts=base, role="user"))
                    s.user_texts.append(clip(text))
            elif isinstance(m, dict) and m.get("role") == "assistant":
                s.events.append(Event(ts=base, role="assistant"))
    title = meta.get("title")
    init = ctx.get("initial_prompt")
    s.title = clip(title) if isinstance(title, str) and title.strip() else (
        clip(init) if isinstance(init, str) and init.strip() else (s.user_texts[0] if s.user_texts else ""))
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield one session per session_context.json."""
    for p in _files():
        try:
            s = _parse(p)
        except Exception:
            continue
        if s:
            yield s
