"""Qwen Code CLI: ~/.qwen/projects/*/chats/*.jsonl plus legacy Gemini-style ~/.qwen/tmp/*/chats/*.json."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files

NAME = "qwen-code"
LABEL = "Qwen Code"
PATHS = ["~/.qwen/projects/*/chats/*.jsonl", "~/.qwen/tmp/*/chats/*.json"]

_SKIP_PROVENANCE = {"system", "mod_prompt", "tool_result", "goal_runtime", "execution_output"}


def _root() -> Path:
    env = os.environ.get("QWEN_HOME")
    return Path(env).expanduser() if env else HOME / ".qwen"


def _files() -> tuple[list[Path], list[Path]]:
    root = _root()
    jsonl = [p for p in safe_files(root / "projects", "**/*.jsonl") if "chats" in p.parts]
    legacy = [p for p in safe_files(root / "tmp", "*/chats/*.json")]
    return jsonl, legacy


def detect() -> bool:
    jsonl, legacy = _files()
    return bool(jsonl or legacy)


def _tokens(usage: dict) -> tuple[int, int, int, int]:
    def n(key):
        v = usage.get(key)
        return int(v) if isinstance(v, (int, float)) and v > 0 else 0

    prompt = n("promptTokenCount")
    cand = n("candidatesTokenCount")
    thoughts = n("thoughtsTokenCount")
    cached = n("cachedContentTokenCount")
    total = usage.get("totalTokenCount")
    inp = prompt - cached if cached <= prompt else prompt
    if thoughts and isinstance(total, (int, float)) and total > 0 and total == prompt + cand:
        reasoning = min(thoughts, cand)
        out = cand - reasoning
    else:
        reasoning = thoughts
        out = cand
    return inp, out, cached, reasoning


def _parts_text(parts) -> str:
    if not isinstance(parts, list):
        return ""
    texts = []
    for p in parts:
        if not isinstance(p, dict) or p.get("thought"):
            continue
        t = p.get("text")
        if isinstance(t, str):
            texts.append(t)
    return "\n".join(texts)


def _parse_jsonl(path: Path) -> Session | None:
    sess = Session(harness=NAME, session_id=path.stem)
    sess.is_subagent = "subagents" in path.parts
    custom_title = ""
    seen_ids: set[str] = set()
    for rec in read_jsonl(path):
        sid = rec.get("sessionId")
        if isinstance(sid, str) and sid and sess.session_id == path.stem:
            sess.session_id = sid
        if not sess.project and isinstance(rec.get("cwd"), str):
            sess.project = rec["cwd"]
        rtype = rec.get("type")
        sub = rec.get("subtype")
        if rtype == "system" and sub == "custom_title":
            payload = rec.get("systemPayload") or {}
            if isinstance(payload, dict) and isinstance(payload.get("customTitle"), str):
                custom_title = payload["customTitle"]
            continue
        ts = parse_ts(rec.get("timestamp"))
        if ts is None:
            continue
        uid = rec.get("uuid")
        if isinstance(uid, str):
            if uid in seen_ids:
                continue
            seen_ids.add(uid)
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        parts = msg.get("parts")
        if rtype == "user":
            if sub not in (None, "", "mid_turn_user_message"):
                continue
            if rec.get("provenance") in _SKIP_PROVENANCE:
                continue
            if isinstance(parts, list) and any(isinstance(p, dict) and "functionResponse" in p for p in parts):
                continue
            text = _parts_text(parts)
            if not text.strip():
                continue
            sess.events.append(Event(ts=ts, role="user"))
            sess.user_texts.append(clip(text))
        elif rtype == "assistant":
            model = rec.get("model") if isinstance(rec.get("model"), str) else ""
            usage = rec.get("usageMetadata")
            if isinstance(usage, dict):
                inp, out, cache, reasoning = _tokens(usage)
                sess.events.append(Event(ts=ts, role="assistant", model=model, input_tokens=inp,
                                         output_tokens=out, cache_read_tokens=cache, reasoning_tokens=reasoning))
            elif isinstance(parts, list) and _parts_text(parts).strip():
                sess.events.append(Event(ts=ts, role="assistant", model=model))
            if isinstance(parts, list):
                for p in parts:
                    if isinstance(p, dict) and isinstance(p.get("functionCall"), dict):
                        sess.events.append(Event(ts=ts, role="tool", model=model,
                                                 tool=str(p["functionCall"].get("name") or "")))
    if not sess.project:
        try:
            sess.project = path.parent.parent.name
        except Exception:
            pass
    sess.title = clip(custom_title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def _parse_legacy(path: Path) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("messages"), list):
        return None
    sess = Session(harness=NAME, session_id=str(data.get("sessionId") or path.stem))
    sess.project = str(data.get("projectHash") or path.parent.parent.name)
    for m in data["messages"]:
        if not isinstance(m, dict):
            continue
        ts = parse_ts(m.get("timestamp"))
        if ts is None:
            continue
        mtype = m.get("type")
        if mtype == "user":
            text = m.get("content")
            text = text if isinstance(text, str) else _parts_text(text)
            if not text.strip() or text.lstrip().startswith("/"):
                continue
            sess.events.append(Event(ts=ts, role="user"))
            sess.user_texts.append(clip(text))
        elif mtype in ("gemini", "qwen", "assistant", "model"):
            model = m.get("model") if isinstance(m.get("model"), str) else ""
            tok = m.get("tokens") if isinstance(m.get("tokens"), dict) else {}

            def n(k):
                v = tok.get(k)
                return int(v) if isinstance(v, (int, float)) and v > 0 else 0

            cached = n("cached")
            inp = max(n("input") - cached, 0)
            sess.events.append(Event(ts=ts, role="assistant", model=model, input_tokens=inp,
                                     output_tokens=n("output"), cache_read_tokens=cached,
                                     reasoning_tokens=n("thoughts")))
            for call in m.get("toolCalls") or []:
                if isinstance(call, dict):
                    sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(call.get("name") or "")))
    sess.title = sess.user_texts[0] if sess.user_texts else ""
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    jsonl, legacy = _files()
    seen: set[str] = set()
    for path in jsonl:
        try:
            s = _parse_jsonl(path)
        except Exception:
            continue
        if s and s.session_id not in seen:
            seen.add(s.session_id)
            yield s
    for path in legacy:
        try:
            s = _parse_legacy(path)
        except Exception:
            continue
        if s and s.session_id not in seen:
            seen.add(s.session_id)
            yield s
