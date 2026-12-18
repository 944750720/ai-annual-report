"""Autohand Code CLI: ~/.autohand/sessions/<id>/{metadata.json,conversation.jsonl} with cumulative usage in metadata."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._bits import env_path, num

NAME = "autohand"
LABEL = "Autohand Code"
PATHS = ["~/.autohand/sessions/<uuid>-<ms>/{metadata.json,conversation.jsonl}"]


def _files() -> list[Path]:
    root = (env_path("AUTOHAND_HOME") or HOME / ".autohand") / "sessions"
    return sorted(safe_files(root, "*/conversation.jsonl"))


def detect() -> bool:
    """Return True when any Autohand conversation log exists."""
    return bool(_files())


def _parse(path: Path) -> Session | None:
    meta = read_json(path.parent / "metadata.json")
    meta = meta if isinstance(meta, dict) else {}
    model = str(meta.get("model") or "")
    s = Session(harness=NAME, session_id=str(meta.get("sessionId") or path.parent.name),
                project=str(meta.get("projectPath") or meta.get("projectName") or ""))
    last: Event | None = None
    for m in read_jsonl(path):
        ts = parse_ts(m.get("timestamp"))
        if ts is None:
            continue
        role = m.get("role")
        if role == "user":
            text = text_of(m.get("content"))
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        elif role == "assistant":
            last = Event(ts=ts, role="assistant", model=model)
            s.events.append(last)
            for c in m.get("toolCalls") or m.get("tool_calls") or []:
                if isinstance(c, dict):
                    fn = c.get("function") if isinstance(c.get("function"), dict) else {}
                    s.events.append(Event(ts=ts, role="tool", model=model, tool=str(c.get("name") or fn.get("name") or "")))
    usage = meta.get("usage") if isinstance(meta.get("usage"), dict) else {}
    if usage.get("tokenUsageStatus", "actual") == "actual" and (num(usage.get("promptTokens")) or num(usage.get("completionTokens"))):
        if last is None:
            ts = parse_ts(usage.get("updatedAt")) or parse_ts(meta.get("lastActiveAt"))
            if ts is not None:
                last = Event(ts=ts, role="assistant", model=model)
                s.events.append(last)
        if last is not None:
            cr = num(usage.get("cacheReadTokens"))
            cw = num(usage.get("cacheWriteTokens"))
            last.input_tokens = num(usage.get("promptTokens"))
            last.output_tokens = num(usage.get("completionTokens"))
            last.cache_read_tokens = cr
            last.cache_write_tokens = cw
    title = meta.get("title")
    s.title = clip(title) if isinstance(title, str) and title.strip() else (s.user_texts[0] if s.user_texts else "")
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield sessions; Autohand only stores cumulative usage, placed on the last assistant reply."""
    for p in _files():
        try:
            s = _parse(p)
        except Exception:
            continue
        if s:
            yield s
