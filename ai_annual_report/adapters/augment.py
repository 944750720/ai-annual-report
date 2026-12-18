"""Augment Code Auggie CLI: 1.x pi-style JSONL in ~/.augment/sessions-v2, legacy 0.x JSON in ~/.augment/sessions."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files
from ._bits import env_path, unique_dirs
from ._pi_like import collect_files

NAME = "augment"
LABEL = "Augment Code (Auggie)"
PATHS = [
    "~/.augment/sessions-v2/--<cwd>--/<timestamp>_<uuid>.jsonl (Auggie 1.x)",
    "~/.augment/sessions/<conversationId>.json (Auggie 0.x)",
]


def _roots() -> list[Path]:
    return unique_dirs([env_path("AUGGIE_CODING_AGENT_DIR"), env_path("AUGMENT_CACHE_DIR"), HOME / ".augment"])


def _v2_files() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(safe_files(root / "sessions-v2", "**/*.jsonl"))
    return sorted(out, key=lambda p: (p.name, str(p)))


def _legacy_files() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(safe_files(root / "sessions", "*.json"))
    return sorted(out)


def detect() -> bool:
    """Return True when Auggie 1.x or 0.x sessions exist."""
    return bool(_v2_files() or _legacy_files())


def _legacy(path: Path) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("chatHistory"), list):
        return None
    sid = str(data.get("sessionId") or path.stem)
    s = Session(harness=NAME, session_id=sid)
    base = parse_ts(data.get("created"))
    for item in data["chatHistory"]:
        if not isinstance(item, dict):
            continue
        ex = item.get("exchange") if isinstance(item.get("exchange"), dict) else {}
        ts = parse_ts(item.get("finishedAt")) or parse_ts(ex.get("timestamp")) or base
        if ts is None:
            continue
        text = ex.get("request_message")
        if isinstance(text, str) and text.strip():
            s.events.append(Event(ts=ts, role="user"))
            s.user_texts.append(clip(text))
        if ex.get("response_text") or ex.get("response_nodes"):
            s.events.append(Event(ts=ts, role="assistant", model=str(ex.get("model_id") or "")))
        for node in ex.get("response_nodes") or []:
            if isinstance(node, dict) and isinstance(node.get("tool_use"), dict):
                s.events.append(Event(ts=ts, role="tool", tool=str(node["tool_use"].get("tool_name") or "")))
    s.title = s.user_texts[0] if s.user_texts else ""
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield 1.x sessions, then 0.x sessions whose id was not already imported into 1.x."""
    ids: set[str] = set()
    for s in collect_files(NAME, _v2_files()):
        ids.add(s.session_id)
        yield s
    for path in _legacy_files():
        try:
            s = _legacy(path)
        except Exception:
            continue
        if s and s.session_id not in ids:
            yield s
