"""Continue (continue.dev IDE extension and cn CLI) chat sessions from ~/.continue/sessions."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlparse

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files, text_of

NAME = "continue"
LABEL = "Continue"
PATHS = ["~/.continue/sessions/sessions.json", "~/.continue/sessions/<sessionId>.json"]

SESSIONS = HOME / ".continue" / "sessions"


def _files() -> list[Path]:
    return [f for f in safe_files(SESSIONS, "*.json") if f.name != "sessions.json"]


def detect() -> bool:
    """Return True when at least one Continue session file exists."""
    return bool(_files())


def _num(v) -> int:
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _index() -> dict[str, dict]:
    data = read_json(SESSIONS / "sessions.json")
    out = {}
    if isinstance(data, list):
        for it in data:
            if isinstance(it, dict) and isinstance(it.get("sessionId"), str):
                out[it["sessionId"]] = it
    return out


def _tokens(usage: dict) -> tuple[int, int, int, int, int]:
    prompt = _num(usage.get("promptTokens"))
    details = usage.get("promptTokensDetails") if isinstance(usage.get("promptTokensDetails"), dict) else {}
    cr = _num(details.get("cachedTokens") or details.get("cacheReadTokens"))
    cw = _num(details.get("cacheWriteTokens"))
    if "cacheWriteTokens" not in details and prompt >= cr:
        prompt -= cr
    cdetails = usage.get("completionTokensDetails") if isinstance(usage.get("completionTokensDetails"), dict) else {}
    return prompt, _num(usage.get("completionTokens")), cr, cw, _num(cdetails.get("reasoningTokens"))


def _parse(path: Path, index: dict) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("history"), list):
        return None
    sid = str(data.get("sessionId") or path.stem)
    meta = index.get(sid, {})
    ts = parse_ts(meta.get("dateCreated"))
    if ts is None:
        try:
            ts = parse_ts(os.stat(path).st_mtime)
        except OSError:
            ts = None
    if ts is None:
        return None
    s = Session(harness=NAME, session_id=sid)
    project = str(data.get("workspaceDirectory") or meta.get("workspaceDirectory") or "")
    if project.startswith("file://"):
        project = unquote(urlparse(project).path)
    s.project = project
    title = data.get("title") or meta.get("title")
    if isinstance(title, str) and title.strip() and title != "New Session":
        s.title = clip(title)
    default_model = str(data.get("chatModelTitle") or "")
    any_usage = False
    for item in data["history"]:
        if not isinstance(item, dict):
            continue
        msg = item.get("message") if isinstance(item.get("message"), dict) else {}
        role = msg.get("role")
        if role == "user":
            text = text_of(msg.get("content"))
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                c = clip(text)
                if c:
                    s.user_texts.append(c)
        elif role == "assistant":
            logs = item.get("promptLogs") if isinstance(item.get("promptLogs"), list) else []
            model = default_model
            for log in logs:
                if isinstance(log, dict) and isinstance(log.get("modelTitle"), str):
                    model = log["modelTitle"]
            usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else None
            ev = Event(ts=ts, role="assistant", model=model)
            if usage:
                any_usage = True
                ev.input_tokens, ev.output_tokens, ev.cache_read_tokens, ev.cache_write_tokens, ev.reasoning_tokens = _tokens(usage)
            s.events.append(ev)
            for call in msg.get("toolCalls") or []:
                fn = call.get("function") if isinstance(call, dict) and isinstance(call.get("function"), dict) else {}
                name = fn.get("name")
                if isinstance(name, str) and name:
                    s.events.append(Event(ts=ts, role="tool", tool=name))
    total = data.get("usage") if isinstance(data.get("usage"), dict) else None
    if total:
        last = next((e for e in reversed(s.events) if e.role == "assistant"), None)
        if last is not None and not any_usage:
            last.input_tokens, last.output_tokens, last.cache_read_tokens, last.cache_write_tokens, last.reasoning_tokens = _tokens(total)
            try:
                cost = total.get("totalCost")
                if cost is not None:
                    last.cost_usd = float(cost)
            except (TypeError, ValueError):
                pass
    if not s.title and s.user_texts:
        s.title = s.user_texts[0]
    if not s.events:
        return None
    return s


def collect() -> Iterator[Session]:
    """Yield every Continue session; per-message timestamps are not stored, so all events use the session creation time."""
    index = _index()
    for f in _files():
        try:
            s = _parse(f, index)
        except Exception:
            continue
        if s is not None:
            yield s
