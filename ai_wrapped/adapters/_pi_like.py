"""Shared parser for pi-mono session v3 style JSONL (pi forks: Oh My Pi, prime-agent, Auggie 1.x, OpenClaw, Command Code)."""

from __future__ import annotations

import gzip
import json
from collections.abc import Iterable, Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import clip, is_secret_path, parse_ts, read_jsonl, text_of
from ._bits import token_event

_TOOL_PARTS = ("toolCall", "tool_use", "tool-call", "toolUse")


def read_records(path: Path) -> Iterator[dict]:
    """Yield JSON objects from a .jsonl or .jsonl.gz file."""
    if path.name.endswith(".gz"):
        if is_secret_path(path):
            return
        try:
            with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
                for line in f:
                    line = line.strip()
                    if not line or line[0] != "{":
                        continue
                    try:
                        obj = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(obj, dict):
                        yield obj
        except (OSError, EOFError):
            return
        return
    yield from read_jsonl(path)


def _user_text(content) -> str:
    if isinstance(content, list):
        if any(isinstance(p, dict) and p.get("type") in ("tool_result", "toolResult") for p in content):
            return ""
    return text_of(content)


def parse_records(
    harness: str,
    records: Iterable[dict],
    seen: set,
    fallback_id: str,
    input_includes_cache: bool = False,
) -> Session | None:
    """Turn one pi-style transcript into a Session, skipping records already counted in seen."""
    sess = Session(harness=harness, session_id=fallback_id)
    name = ""
    header_title = ""
    current_model = ""
    for rec in records:
        rtype = rec.get("type")
        if rtype == "title":
            if isinstance(rec.get("title"), str):
                header_title = rec["title"]
            continue
        if rtype == "session":
            if isinstance(rec.get("id"), str) and rec["id"]:
                sess.session_id = rec["id"]
            if isinstance(rec.get("cwd"), str):
                sess.project = rec["cwd"]
            if isinstance(rec.get("title"), str) and rec["title"].strip():
                header_title = rec["title"]
            depth = rec.get("rlmDepth") or rec.get("delegationDepth")
            if (isinstance(depth, (int, float)) and depth > 0) or rec.get("forkTrigger") == "task":
                sess.is_subagent = True
            continue
        if rtype == "session_init":
            sess.is_subagent = True
            continue
        if rtype == "session_info":
            if isinstance(rec.get("name"), str) and rec["name"].strip():
                name = rec["name"]
            continue
        if rtype == "model_change":
            m = rec.get("modelId") or rec.get("model")
            if isinstance(m, str):
                current_model = m
            continue
        if rtype in ("usage", "model_usage", "compaction", "branch_summary") and isinstance(rec.get("usage"), dict):
            ts = parse_ts(rec.get("timestamp"))
            key = ("usage", rec.get("id"), rec.get("timestamp"), rtype)
            if ts is None or key in seen:
                continue
            seen.add(key)
            sess.events.append(token_event(ts, str(rec.get("model") or current_model), rec["usage"], input_includes_cache))
            continue
        if rtype != "message" or not isinstance(rec.get("message"), dict):
            continue
        msg = rec["message"]
        ts = parse_ts(rec.get("timestamp")) or parse_ts(msg.get("timestamp"))
        if ts is None:
            continue
        role = msg.get("role")
        meta = msg.get("meta") if isinstance(msg.get("meta"), dict) else {}
        mid = meta.get("messageId") or msg.get("responseId") or msg.get("id")
        if role == "user":
            text = _user_text(msg.get("content"))
            if not text.strip():
                continue
            key = ("user", mid) if mid else ("user", msg.get("timestamp") or rec.get("timestamp"), text[:200])
            if key in seen:
                continue
            seen.add(key)
            sess.events.append(Event(ts=ts, role="user"))
            sess.user_texts.append(clip(text))
        elif role == "assistant":
            usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else rec.get("usage")
            usage = usage if isinstance(usage, dict) else {}
            model = str(msg.get("responseModel") or msg.get("model") or rec.get("model") or current_model or "")
            if mid:
                key = ("asst", mid)
            else:
                key = ("asst", msg.get("timestamp") or rec.get("timestamp"), model,
                       json.dumps(usage, sort_keys=True, default=str)[:300])
            if key in seen:
                continue
            seen.add(key)
            sess.events.append(token_event(ts, model, usage, input_includes_cache))
            for part in msg.get("content") or []:
                if isinstance(part, dict) and part.get("type") in _TOOL_PARTS:
                    sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(part.get("name") or "")))
    sess.title = clip(name) or clip(header_title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect_files(harness: str, files: Iterable[Path], input_includes_cache: bool = False) -> Iterator[Session]:
    """Parse every transcript file, de-duplicating records shared by forks."""
    seen: set = set()
    ids: set = set()
    for path in files:
        try:
            stem = path.name.split(".")[0]
            s = parse_records(harness, read_records(path), seen, stem, input_includes_cache)
        except Exception:
            continue
        if s is None:
            continue
        if s.session_id in ids:
            s.session_id = f"{s.session_id}/{stem}"
        ids.add(s.session_id)
        yield s
