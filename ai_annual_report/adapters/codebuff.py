"""Codebuff / Freebuff CLI chat logs under ~/.config/manicode/projects/<project>/chats/<chatId>/."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files, text_of
from ._bits import env_path, unique_dirs

NAME = "codebuff"
LABEL = "Codebuff / Freebuff"
PATHS = ["~/.config/manicode/projects/<project-name>/chats/<chatId>/{chat-messages.json,run-state.json,chat-meta.json}"]


def _roots() -> list[Path]:
    cands = [env_path("FREEBUFF_CONFIG_DIR"), HOME / ".config" / "manicode"]
    try:
        cands.extend(sorted((HOME / ".config").glob("manicode-*")))
    except OSError:
        pass
    return unique_dirs(cands)


def _chat_files() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(safe_files(root / "projects", "*/chats/*/chat-messages.json"))
    return sorted(out)


def detect() -> bool:
    """Return True when any Codebuff chat log exists."""
    return bool(_chat_files())


def _tools(blocks, ts, out: list[Event]) -> None:
    for b in blocks or []:
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool":
            out.append(Event(ts=ts, role="tool", tool=str(b.get("toolName") or "")))
        elif b.get("type") == "agent":
            _tools(b.get("blocks"), ts, out)


def _model(chat_dir: Path) -> str:
    rs = read_json(chat_dir / "run-state.json")
    if isinstance(rs, dict):
        inf = rs.get("inference")
        if isinstance(inf, dict) and isinstance(inf.get("model"), str):
            return inf["model"]
    return ""


def _chat_ts(name: str):
    if "T" not in name:
        return None
    day, _, clock = name.partition("T")
    return parse_ts(day + "T" + clock.replace("-", ":", 2))


def _parse(path: Path) -> Session | None:
    msgs = read_json(path)
    if not isinstance(msgs, list):
        return None
    chat_dir = path.parent
    s = Session(harness=NAME, session_id=f"{chat_dir.parent.parent.name}/{chat_dir.name}", project=chat_dir.parent.parent.name)
    fallback = _chat_ts(chat_dir.name)
    model = _model(chat_dir)
    for m in msgs:
        if not isinstance(m, dict):
            continue
        ts = parse_ts(m.get("timestamp")) or fallback
        if ts is None:
            continue
        variant = m.get("variant")
        if variant == "user":
            text = m.get("content") if isinstance(m.get("content"), str) else text_of(m.get("content"))
            if text and text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        elif variant in ("ai", "agent"):
            s.events.append(Event(ts=ts, role="assistant", model=model))
            _tools(m.get("blocks"), ts, s.events)
    meta = read_json(chat_dir / "chat-meta.json")
    first = meta.get("firstPrompt") if isinstance(meta, dict) else None
    s.title = clip(first) if isinstance(first, str) and first.strip() else (s.user_texts[0] if s.user_texts else "")
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield one session per chat; Codebuff only stores credits, so token fields stay zero."""
    for path in _chat_files():
        try:
            s = _parse(path)
        except Exception:
            continue
        if s:
            yield s
