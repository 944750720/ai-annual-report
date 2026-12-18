"""DeepSeek Harness (dsh) session event logs under ~/.dsh/sessions, plus DeepSeek TUI JSON sessions."""

from __future__ import annotations

import os
import re
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files, text_of
from ._fmt_helpers import file_times, iter_json_lines, read_bytes, zstd_decompress

NAME = "deepseek"
LABEL = "DeepSeek Harness"
PATHS = [
    "~/.dsh/sessions/--<cwd>--/<session-id>/session[.vN].jsonl[.zstd]",
    "~/.deepseek/sessions/*.json",
    "~/.codewhale/sessions/*.json",
]

_GEN = re.compile(r"^session(?:\.v(\d+))?\.jsonl(\.zstd)?$")


def _dsh_root() -> Path:
    env = os.environ.get("DSH_HOME")
    return (Path(env).expanduser() if env else HOME / ".dsh") / "sessions"


def _dsh_files() -> list[Path]:
    best: dict[Path, tuple[int, Path]] = {}
    for p in safe_files(_dsh_root(), "**/session*.jsonl*"):
        m = _GEN.match(p.name)
        if not m:
            continue
        gen = int(m.group(1) or 0)
        if p.parent not in best or gen > best[p.parent][0]:
            best[p.parent] = (gen, p)
    return [v[1] for v in best.values()]


def _tui_files() -> list[Path]:
    out = []
    for root in (HOME / ".deepseek" / "sessions", HOME / ".codewhale" / "sessions"):
        out.extend(safe_files(root, "*.json"))
    return out


def detect() -> bool:
    return bool(_dsh_files() or _tui_files())


def _num(d: dict, key: str) -> int:
    v = d.get(key)
    return int(v) if isinstance(v, (int, float)) and v > 0 else 0


def _stream_usage(data: dict):
    stream = data.get("stream")
    if not isinstance(stream, list):
        return None
    for rec in reversed(stream):
        chunk = rec.get("chunk") if isinstance(rec, dict) else None
        if isinstance(chunk, dict) and chunk.get("type") == "usage" and isinstance(chunk.get("usage"), dict):
            return chunk["usage"]
    return None


def _served_model(source) -> str:
    if not isinstance(source, dict):
        return ""
    replay = source.get("replayState")
    if isinstance(replay, dict) and isinstance(replay.get("response"), dict):
        rm = replay["response"].get("responseModel")
        if isinstance(rm, str) and rm.strip():
            return rm.strip()
    m = source.get("model")
    return m.strip() if isinstance(m, str) else ""


def _parse_dsh(path: Path) -> Session | None:
    raw = read_bytes(path)
    if raw is None:
        return None
    if path.name.endswith(".zstd") or raw[:4] == b"\x28\xb5\x2f\xfd":
        raw = zstd_decompress(raw)
        if raw is None:
            return _placeholder(path)
    sess = Session(harness=NAME, session_id=path.parent.name, project=path.parent.parent.name)
    seed = 0
    title = ""
    fallback_model = ""
    settled: dict[tuple, Event] = {}
    for rec in iter_json_lines(raw):
        etype = rec.get("type")
        if etype == "session":
            if isinstance(rec.get("id"), str):
                sess.session_id = rec["id"]
            if isinstance(rec.get("cwd"), str):
                sess.project = rec["cwd"]
            if isinstance(rec.get("seedLength"), int) and rec["seedLength"] > 0:
                seed = rec["seedLength"]
            depth = rec.get("delegationDepth")
            if isinstance(depth, (int, float)) and depth > 0:
                sess.is_subagent = True
            continue
        data = rec.get("data") if isinstance(rec.get("data"), dict) else {}
        if etype == "request/header":
            cfg = (data.get("header") or {}).get("config") if isinstance(data.get("header"), dict) else None
            if isinstance(cfg, dict) and isinstance(cfg.get("model"), str):
                fallback_model = cfg["model"]
            continue
        if etype == "session/title":
            if isinstance(data.get("title"), str):
                title = data["title"]
            continue
        seq = rec.get("seq")
        if seed and isinstance(seq, int) and seq < seed:
            continue
        ts = parse_ts(rec.get("time"))
        if ts is None:
            continue
        if etype == "user/message":
            source = data.get("source") if isinstance(data.get("source"), dict) else {}
            if source.get("kind") not in (None, "user"):
                continue
            text = text_of(data.get("content"))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif etype == "tool/call":
            sess.events.append(Event(ts=ts, role="tool", tool=str(data.get("name") or "")))
        elif etype in ("assistant/message", "assistant/attempt", "compaction/summary"):
            if etype == "assistant/attempt":
                usage = _stream_usage(data)
            elif etype == "assistant/message":
                usage = data.get("usage") if isinstance(data.get("usage"), dict) else _stream_usage(data)
            else:
                usage = data.get("usage") if isinstance(data.get("usage"), dict) else None
            msg = data.get("message") if isinstance(data.get("message"), dict) else {}
            model = _served_model(msg.get("source")) or fallback_model
            u = usage or {}
            reasoning = _num(u, "reasoningTokens")
            ev = Event(ts=ts, role="assistant", model=model, input_tokens=_num(u, "inputTokens"),
                       output_tokens=_num(u, "outputTokens"),
                       cache_read_tokens=_num(u, "cacheReadTokens"), cache_write_tokens=_num(u, "cacheWriteTokens"),
                       reasoning_tokens=reasoning)
            if etype == "assistant/message" and isinstance(data.get("turn"), int) and isinstance(data.get("step"), int):
                key = (data["turn"], data["step"])
                if key in settled:
                    old = settled[key]
                    old.ts, old.model = ev.ts, ev.model
                    old.input_tokens, old.output_tokens = ev.input_tokens, ev.output_tokens
                    old.cache_read_tokens, old.cache_write_tokens = ev.cache_read_tokens, ev.cache_write_tokens
                    old.reasoning_tokens = ev.reasoning_tokens
                    continue
                settled[key] = ev
            if etype != "assistant/message" and not usage:
                continue
            sess.events.append(ev)
    sess.title = clip(title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def _placeholder(path: Path) -> Session | None:
    created, _ = file_times(path)
    if created is None:
        return None
    sess = Session(harness=NAME, session_id=path.parent.name, project=path.parent.parent.name)
    sess.events.append(Event(ts=created, role="user"))
    return sess


def _parse_tui(path: Path) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("messages"), list):
        return None
    meta = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    sess = Session(harness=NAME, session_id=str(meta.get("id") or path.stem),
                   project=str(meta.get("workspace") or ""))
    default_ts = parse_ts(meta.get("created_at"))
    model_default = str(meta.get("model") or "")
    for m in data["messages"]:
        if not isinstance(m, dict):
            continue
        ts = parse_ts(m.get("timestamp")) or default_ts
        if ts is None:
            continue
        content = m.get("content")
        role = m.get("role")
        if role == "user":
            if isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
                continue
            text = text_of(content)
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif role == "assistant":
            model = str(m.get("model") or model_default)
            sess.events.append(Event(ts=ts, role="assistant", model=model))
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    sess.events.append(Event(ts=ts, role="tool", model=model,
                                             tool=str(b.get("name") or b.get("tool_name") or "")))
    title = meta.get("title")
    sess.title = clip(title) if isinstance(title, str) and title else (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    for path in _dsh_files():
        try:
            s = _parse_dsh(path)
        except Exception:
            continue
        if s:
            yield s
    for path in _tui_files():
        try:
            s = _parse_tui(path)
        except Exception:
            continue
        if s:
            yield s
