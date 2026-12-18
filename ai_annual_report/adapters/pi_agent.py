"""Pi coding agent (badlogic/pi-mono): tree-structured JSONL sessions under ~/.pi/agent/sessions."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_jsonl, safe_files, text_of

NAME = "pi-agent"
LABEL = "Pi"
PATHS = ["~/.pi/agent/sessions/--<cwd>--/<timestamp>_<uuid>.jsonl"]


def _root() -> Path:
    env = os.environ.get("PI_CODING_AGENT_SESSION_DIR")
    if env:
        return Path(env).expanduser()
    agent = os.environ.get("PI_CODING_AGENT_DIR")
    return (Path(agent).expanduser() if agent else HOME / ".pi" / "agent") / "sessions"


def _files() -> list[Path]:
    return sorted(safe_files(_root(), "**/*.jsonl"))


def detect() -> bool:
    return bool(_files())


def _num(d: dict, key: str) -> int:
    v = d.get(key)
    return int(v) if isinstance(v, (int, float)) and v > 0 else 0


def _assistant_event(ts, model: str, usage: dict) -> Event:
    reasoning = _num(usage, "reasoning")
    out = _num(usage, "output")
    cost = usage.get("cost")
    total_cost = cost.get("total") if isinstance(cost, dict) else None
    return Event(
        ts=ts, role="assistant", model=model,
        input_tokens=_num(usage, "input"),
        output_tokens=out,
        cache_read_tokens=_num(usage, "cacheRead"),
        cache_write_tokens=_num(usage, "cacheWrite"),
        reasoning_tokens=reasoning,
        cost_usd=float(total_cost) if isinstance(total_cost, (int, float)) else None,
    )


def _parse(path: Path, seen: set) -> Session | None:
    sess = Session(harness=NAME, session_id=path.stem)
    name = ""
    for rec in read_jsonl(path):
        rtype = rec.get("type")
        if rtype == "session":
            if isinstance(rec.get("id"), str):
                sess.session_id = rec["id"]
            if isinstance(rec.get("cwd"), str):
                sess.project = rec["cwd"]
            depth = rec.get("rlmDepth") or rec.get("delegationDepth")
            if isinstance(depth, (int, float)) and depth > 0:
                sess.is_subagent = True
            continue
        if rtype == "session_info":
            if isinstance(rec.get("name"), str) and rec["name"].strip():
                name = rec["name"]
            continue
        if rtype == "usage" and isinstance(rec.get("usage"), dict):
            ts = parse_ts(rec.get("timestamp"))
            key = ("usage", rec.get("id"), rec.get("timestamp"))
            if ts is None or key in seen:
                continue
            seen.add(key)
            sess.events.append(_assistant_event(ts, str(rec.get("model") or ""), rec["usage"]))
            continue
        if rtype != "message" or not isinstance(rec.get("message"), dict):
            continue
        msg = rec["message"]
        ts = parse_ts(rec.get("timestamp")) or parse_ts(msg.get("timestamp"))
        if ts is None:
            continue
        role = msg.get("role")
        if role == "user":
            text = text_of(msg.get("content"))
            if not text.strip():
                continue
            key = ("user", msg.get("timestamp"), text[:200])
            if key in seen:
                continue
            seen.add(key)
            sess.events.append(Event(ts=ts, role="user"))
            sess.user_texts.append(clip(text))
        elif role == "assistant":
            usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else {}
            model = str(msg.get("responseModel") or msg.get("model") or "")
            key = ("asst", msg.get("responseId") or "", msg.get("timestamp"), model,
                   usage.get("input"), usage.get("output"), usage.get("cacheRead"))
            if key in seen:
                continue
            seen.add(key)
            sess.events.append(_assistant_event(ts, model, usage))
            for part in msg.get("content") or []:
                if isinstance(part, dict) and part.get("type") == "toolCall":
                    sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(part.get("name") or "")))
    sess.title = clip(name) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    seen: set = set()
    for path in _files():
        try:
            s = _parse(path, seen)
        except Exception:
            continue
        if s:
            yield s
