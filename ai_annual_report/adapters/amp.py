"""Sourcegraph Amp threads cached locally as ~/.local/share/amp/threads/T-*.json."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlparse

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files, text_of

NAME = "amp"
LABEL = "Amp"
PATHS = ["~/.local/share/amp/threads/T-*.json"]

THREADS = HOME / ".local" / "share" / "amp" / "threads"


def _files() -> list[Path]:
    return list(safe_files(THREADS, "*.json"))


def detect() -> bool:
    """Return True when at least one Amp thread file exists."""
    return bool(_files())


def _num(v) -> int:
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _project(thread: dict) -> str:
    env = thread.get("env") if isinstance(thread.get("env"), dict) else {}
    initial = env.get("initial") if isinstance(env.get("initial"), dict) else {}
    for tree in initial.get("trees") or []:
        if not isinstance(tree, dict):
            continue
        uri = tree.get("uri")
        if isinstance(uri, str) and uri:
            if uri.startswith("file://"):
                return unquote(urlparse(uri).path)
            return uri
        name = tree.get("displayName")
        if isinstance(name, str) and name:
            return name
    return ""


def _ledger(thread: dict) -> dict:
    ledger = thread.get("usageLedger") if isinstance(thread.get("usageLedger"), dict) else {}
    out = {}
    for ev in ledger.get("events") or []:
        if isinstance(ev, dict) and ev.get("toMessageId") is not None:
            out[ev["toMessageId"]] = ev
    return out


def _parse(path: Path) -> Session | None:
    thread = read_json(path)
    if not isinstance(thread, dict) or not isinstance(thread.get("messages"), list):
        return None
    s = Session(harness=NAME, session_id=str(thread.get("id") or path.stem))
    s.project = _project(thread)
    if isinstance(thread.get("title"), str):
        s.title = clip(thread["title"])
    if thread.get("mainThreadID") or thread.get("parentThreadID"):
        s.is_subagent = True
    ledger = _ledger(thread)
    last_ts = parse_ts(thread.get("created"))
    seen_usage: set = set()
    for m in thread["messages"]:
        if not isinstance(m, dict):
            continue
        meta = m.get("meta") if isinstance(m.get("meta"), dict) else {}
        usage = m.get("usage") if isinstance(m.get("usage"), dict) else {}
        ts = parse_ts(meta.get("sentAt")) or parse_ts(usage.get("timestamp")) or parse_ts(m.get("timestamp")) or last_ts
        if ts is None:
            continue
        last_ts = ts
        content = m.get("content")
        blocks = content if isinstance(content, list) else []
        role = m.get("role")
        if role == "user":
            if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks):
                continue
            text = text_of(content)
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                c = clip(text)
                if c:
                    s.user_texts.append(c)
        elif role == "assistant":
            mid = m.get("messageId")
            lev = ledger.get(mid) if mid is not None else None
            key = mid if mid is not None else id(m)
            if key in seen_usage:
                continue
            seen_usage.add(key)
            tokens = lev.get("tokens") if isinstance(lev, dict) and isinstance(lev.get("tokens"), dict) else {}
            inp = _num(usage.get("inputTokens")) or _num(tokens.get("input"))
            out = _num(usage.get("outputTokens")) or _num(tokens.get("output"))
            model = usage.get("model") or m.get("model") or (lev or {}).get("model") or ""
            ev_ts = parse_ts((lev or {}).get("timestamp")) or ts
            s.events.append(
                Event(
                    ts=ev_ts,
                    role="assistant",
                    model=str(model),
                    input_tokens=inp,
                    output_tokens=out,
                    cache_read_tokens=_num(usage.get("cacheReadInputTokens")),
                    cache_write_tokens=_num(usage.get("cacheCreationInputTokens")),
                )
            )
            for b in blocks:
                if isinstance(b, dict) and b.get("type") == "tool_use" and isinstance(b.get("name"), str):
                    s.events.append(Event(ts=ev_ts, role="tool", tool=b["name"]))
    if not s.title and s.user_texts:
        s.title = s.user_texts[0]
    if not s.events:
        return None
    s.events.sort(key=lambda e: e.ts)
    return s


def collect() -> Iterator[Session]:
    """Yield every Amp thread."""
    for f in _files():
        try:
            s = _parse(f)
        except Exception:
            continue
        if s is not None:
            yield s
