"""jcode (1jehuang/jcode): JSON session snapshots plus append journals under ~/.jcode/sessions."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files
from ._bits import env_path, token_event

NAME = "jcode"
LABEL = "jcode"
PATHS = ["~/.jcode/sessions/session_*.json", "~/.jcode/sessions/session_*.journal.jsonl"]


def _root() -> Path:
    return (env_path("JCODE_HOME") or HOME / ".jcode") / "sessions"


def _files() -> list[Path]:
    return sorted(p for p in safe_files(_root(), "session_*.json") if p.name.count(".") == 1)


def detect() -> bool:
    """Return True when any jcode session snapshot exists."""
    return bool(_files())


def _blocks(content) -> list[dict]:
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content or [] if isinstance(b, dict)]


def _messages(path: Path, data: dict) -> list[dict]:
    msgs = [m for m in data.get("messages") or [] if isinstance(m, dict)]
    ids = {m.get("id") for m in msgs if m.get("id")}
    journal = path.with_name(path.stem + ".journal.jsonl")
    for rec in read_jsonl(journal):
        for m in rec.get("append_messages") or []:
            if isinstance(m, dict) and (not m.get("id") or m.get("id") not in ids):
                ids.add(m.get("id"))
                msgs.append(m)
    return msgs


def _parse(path: Path) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict):
        return None
    model = str(data.get("model") or "")
    s = Session(harness=NAME, session_id=str(data.get("id") or path.stem),
                project=str(data.get("working_directory") or data.get("original_working_dir") or ""))
    fallback = parse_ts(data.get("created_at"))
    for m in _messages(path, data):
        ts = parse_ts(m.get("timestamp")) or fallback
        if ts is None:
            continue
        fallback = ts
        if m.get("display_role"):
            continue
        blocks = _blocks(m.get("content"))
        role = m.get("role")
        if role == "user":
            if any(b.get("type") == "tool_result" for b in blocks):
                continue
            text = "\n".join(b.get("text") for b in blocks if b.get("type") == "text" and isinstance(b.get("text"), str))
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        elif role == "assistant":
            usage = m.get("token_usage") if isinstance(m.get("token_usage"), dict) else {}
            s.events.append(token_event(ts, model, usage))
            for b in blocks:
                if b.get("type") == "tool_use":
                    s.events.append(Event(ts=ts, role="tool", model=model, tool=str(b.get("name") or "")))
    title = data.get("custom_title") or data.get("title")
    s.title = clip(title) if isinstance(title, str) and title.strip() else (s.user_texts[0] if s.user_texts else "")
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield every jcode session, merging journal messages not yet checkpointed into the snapshot."""
    for p in _files():
        try:
            s = _parse(p)
        except Exception:
            continue
        if s:
            yield s
