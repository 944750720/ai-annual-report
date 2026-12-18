"""ChatGPT macOS app: best-effort reader for legacy plaintext conversation caches; encrypted caches are skipped."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, safe_files, read_json, parse_ts, clip, text_of

NAME = "chatgpt-desktop"
LABEL = "ChatGPT Desktop"
PATHS = [
    "~/Library/Application Support/com.openai.chat/conversations-v2-*/*.json",
    "~/Library/Application Support/com.openai.chat/conversations-v3-*/*.data (encrypted, not readable)",
]

ROOT = APP_SUPPORT / "com.openai.chat"


def _plaintext_files() -> list[Path]:
    files: list[Path] = []
    if not ROOT.is_dir():
        return files
    try:
        dirs = [d for d in ROOT.iterdir() if d.is_dir() and d.name.startswith("conversations-v2")]
    except OSError:
        return files
    for d in dirs:
        files.extend(safe_files(d, "*.json"))
    return sorted(files)


def detect() -> bool:
    """Return True only when legacy plaintext conversation JSON files exist."""
    return bool(_plaintext_files())


def _messages(doc: dict) -> list[dict]:
    mapping = doc.get("mapping")
    if isinstance(mapping, dict):
        out = []
        for node in mapping.values():
            if isinstance(node, dict) and isinstance(node.get("message"), dict):
                out.append(node["message"])
        return out
    msgs = doc.get("messages")
    if isinstance(msgs, list):
        return [m for m in msgs if isinstance(m, dict)]
    return []


def _text(msg: dict) -> str:
    content = msg.get("content")
    if isinstance(content, dict):
        parts = content.get("parts")
        if isinstance(parts, list):
            return "\n".join(p for p in parts if isinstance(p, str))
        return text_of(content)
    return text_of(content)


def _parse(path: Path) -> Session | None:
    doc = read_json(path)
    if not isinstance(doc, dict):
        return None
    sid = str(doc.get("conversation_id") or doc.get("id") or path.stem)
    session = Session(harness=NAME, session_id=sid, title=clip(doc.get("title") or ""))
    default_model = str(doc.get("default_model_slug") or "")
    for msg in _messages(doc):
        author = msg.get("author")
        role = author.get("role") if isinstance(author, dict) else msg.get("role")
        ts = parse_ts(msg.get("create_time") or msg.get("timestamp"))
        if ts is None:
            continue
        meta = msg.get("metadata") if isinstance(msg.get("metadata"), dict) else {}
        model = str(meta.get("model_slug") or default_model)
        if role == "user":
            text = _text(msg)
            if not text.strip() or meta.get("is_visually_hidden_from_conversation"):
                continue
            session.events.append(Event(ts=ts, role="user", model=model))
            session.user_texts.append(clip(text))
        elif role == "assistant":
            recipient = msg.get("recipient")
            if isinstance(recipient, str) and recipient not in ("", "all"):
                session.events.append(Event(ts=ts, role="tool", model=model, tool=recipient))
            else:
                session.events.append(Event(ts=ts, role="assistant", model=model))
    if not session.events:
        return None
    session.events.sort(key=lambda e: e.ts)
    if not session.title and session.user_texts:
        session.title = session.user_texts[0]
    return session


def collect() -> Iterator[Session]:
    """Yield sessions from legacy plaintext caches; encrypted v3 caches yield nothing."""
    for path in _plaintext_files():
        try:
            s = _parse(path)
        except Exception:
            continue
        if s is not None:
            yield s
