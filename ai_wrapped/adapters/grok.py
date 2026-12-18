"""Grok Build CLI sessions (~/.grok/sessions) and Grok Bot desktop transcript replicas."""

from __future__ import annotations

import base64
import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of

NAME = "grok"
LABEL = "Grok"
PATHS = [
    "~/.grok/sessions/<urlencoded-cwd>/<session-id>/{summary.json,updates.jsonl,signals.json}",
    "~/Library/Application Support/Grok Bot/sand-client-persistence/*.blob (transcript.replicas.*)",
]

_DESKTOP = APP_SUPPORT / "Grok Bot" / "sand-client-persistence"
_TS_KEYS = ("timestamp", "ts", "time", "created_at", "createdAt", "timestampMs", "at")
_IN_KEYS = ("input_tokens", "prompt_tokens", "inputTokens", "promptTokens")
_OUT_KEYS = ("output_tokens", "completion_tokens", "outputTokens", "completionTokens")
_CACHE_READ_KEYS = ("cache_read_input_tokens", "cached_tokens", "cache_read_tokens", "cachedInputTokens", "cacheReadTokens", "cached_prompt_text_tokens")
_CACHE_WRITE_KEYS = ("cache_creation_input_tokens", "cache_write_tokens", "cacheWriteTokens", "cacheCreationTokens")
_REASON_KEYS = ("reasoning_tokens", "reasoningTokens")


def _grok_home() -> Path:
    configured = os.environ.get("GROK_HOME")
    return Path(configured).expanduser() if configured else HOME / ".grok"


def _session_dirs() -> Iterator[Path]:
    for summary in safe_files(_grok_home() / "sessions", "*/*/summary.json"):
        yield summary.parent


def _desktop_blobs() -> Iterator[tuple[str, Path]]:
    for path in safe_files(_DESKTOP, "*.blob"):
        stem = path.name[:-5].upper()
        try:
            key = base64.b32decode(stem + "=" * (-len(stem) % 8)).decode("utf-8", "replace")
        except (ValueError, UnicodeDecodeError):
            continue
        yield key, path


def detect() -> bool:
    """Return True when Grok CLI sessions or Grok Bot transcript replicas exist."""
    if any(_session_dirs()):
        return True
    return any(".transcript.replicas." in key for key, _ in _desktop_blobs())


def _int(value) -> int:
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return max(int(value), 0)
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return 0


def _pick(d: dict, keys) -> int:
    for k in keys:
        if k in d:
            return _int(d.get(k))
    return 0


def _find_usage(obj, depth: int = 0) -> dict | None:
    if depth > 4 or not isinstance(obj, dict):
        return None
    if any(k in obj for k in _IN_KEYS + _OUT_KEYS):
        return obj
    for key in ("usage", "token_usage", "tokenUsage", "tokens", "turn_usage", "turnUsage"):
        sub = obj.get(key)
        if isinstance(sub, dict):
            found = _find_usage(sub, depth + 1)
            if found:
                return found
    for value in obj.values():
        if isinstance(value, dict):
            found = _find_usage(value, depth + 1)
            if found:
                return found
    return None


def _apply_usage(ev: Event, usage: dict) -> None:
    inp = _pick(usage, _IN_KEYS)
    cache_read = _pick(usage, _CACHE_READ_KEYS)
    details = usage.get("prompt_tokens_details") or usage.get("input_tokens_details")
    if not cache_read and isinstance(details, dict):
        cache_read = _int(details.get("cached_tokens"))
    cache_write = _pick(usage, _CACHE_WRITE_KEYS)
    reasoning = _pick(usage, _REASON_KEYS)
    out_details = usage.get("completion_tokens_details") or usage.get("output_tokens_details")
    if not reasoning and isinstance(out_details, dict):
        reasoning = _int(out_details.get("reasoning_tokens"))
    if "prompt_tokens" in usage and cache_read and inp >= cache_read:
        inp -= cache_read
    ev.input_tokens = inp
    ev.output_tokens = _pick(usage, _OUT_KEYS)
    ev.cache_read_tokens = cache_read
    ev.cache_write_tokens = cache_write
    ev.reasoning_tokens = reasoning


def _record_ts(record: dict, update: dict):
    for src in (record, update, update.get("_meta") if isinstance(update.get("_meta"), dict) else {}):
        for k in _TS_KEYS:
            ts = parse_ts(src.get(k))
            if ts:
                return ts
    params = record.get("params")
    if isinstance(params, dict):
        for k in _TS_KEYS:
            ts = parse_ts(params.get(k))
            if ts:
                return ts
    return None


def _split(record: dict) -> tuple[bool, dict]:
    method = record.get("method")
    if isinstance(method, str) and method not in ("session/update", "_x.ai/session/update"):
        return False, {}
    params = record.get("params") if isinstance(record.get("params"), dict) else record
    update = params.get("update")
    return method == "_x.ai/session/update", update if isinstance(update, dict) else {}


def _cli_session(sdir: Path) -> Session | None:
    summary = read_json(sdir / "summary.json")
    if not isinstance(summary, dict):
        return None
    info = summary.get("info") if isinstance(summary.get("info"), dict) else {}
    sid = info.get("id") or sdir.name
    kind = summary.get("session_kind") if isinstance(summary.get("session_kind"), str) else ""
    model = summary.get("current_model_id") or summary.get("model_id") or ""
    title = summary.get("generated_title") or summary.get("session_summary") or ""
    s = Session(
        harness=NAME,
        session_id=str(sid),
        title=clip(title) if isinstance(title, str) else "",
        project=info.get("cwd") or summary.get("git_root_dir") or "",
        is_subagent="subagent" in kind or bool(summary.get("hidden")) or sdir.parent.name == "subagents",
    )
    clock = parse_ts(summary.get("created_at"))
    last_prompt = None
    turn_assistant: Event | None = None
    turn_has_usage = False
    seen_tools: set[str] = set()
    any_usage = False
    prev_tag = cur_tag = ""
    prompts: list[str] = []
    for record in read_jsonl(sdir / "updates.jsonl"):
        is_xai, update = _split(record)
        tag = update.get("sessionUpdate")
        if not isinstance(tag, str):
            continue
        ts = _record_ts(record, update)
        if ts:
            clock = ts
        if clock is None:
            continue
        meta = update.get("_meta") if isinstance(update.get("_meta"), dict) else {}
        prev_tag, cur_tag = cur_tag, tag
        ev_model = meta.get("model") or meta.get("modelId") or update.get("model_id") or model
        if not is_xai:
            if tag == "user_message_chunk":
                if meta.get("hostTurn"):
                    continue
                text = text_of(update.get("content"))
                idx = meta.get("promptIndex")
                fresh = prev_tag != "user_message_chunk" if idx is None else idx != last_prompt
                if fresh:
                    last_prompt = idx
                    s.events.append(Event(ts=clock, role="user"))
                    prompts.append(text)
                    turn_assistant = None
                    turn_has_usage = False
                elif prompts:
                    prompts[-1] += text
            elif tag in ("agent_message_chunk", "agent_thought_chunk"):
                if turn_assistant is None:
                    turn_assistant = Event(ts=clock, role="assistant", model=str(ev_model or ""))
                    s.events.append(turn_assistant)
            elif tag == "tool_call":
                call_id = update.get("toolCallId")
                if not isinstance(call_id, str) or call_id in seen_tools:
                    continue
                seen_tools.add(call_id)
                tool_meta = meta.get("x.ai/tool") if isinstance(meta.get("x.ai/tool"), dict) else {}
                name = tool_meta.get("name") or update.get("kind") or update.get("title") or "tool"
                s.events.append(Event(ts=clock, role="tool", tool=str(name)[:80]))
            continue
        usage = _find_usage(update)
        if tag == "turn_completed" or usage:
            if usage and not turn_has_usage:
                if turn_assistant is None:
                    turn_assistant = Event(ts=clock, role="assistant", model=str(ev_model or ""))
                    s.events.append(turn_assistant)
                _apply_usage(turn_assistant, usage)
                turn_has_usage = True
                any_usage = True
            if tag == "turn_completed":
                turn_assistant = None
                turn_has_usage = False
    s.user_texts = [clip(t) for t in prompts if t.strip()]
    if not any_usage:
        signals = read_json(sdir / "signals.json")
        usage = _find_usage(signals) if isinstance(signals, dict) else None
        if usage:
            target = next((e for e in reversed(s.events) if e.role == "assistant"), None)
            if target is None and clock is not None:
                target = Event(ts=clock, role="assistant", model=str(model or ""))
                s.events.append(target)
            if target is not None:
                _apply_usage(target, usage)
    if not s.title and s.user_texts:
        s.title = s.user_texts[0]
    return s if s.events else None


def _roster() -> dict[str, dict]:
    rows: dict[str, dict] = {}
    for key, path in _desktop_blobs():
        if not key.endswith(".roster.last-roster"):
            continue
        data = read_json(path)
        value = data.get("value") if isinstance(data, dict) else None
        for row in (value or {}).get("rows") or []:
            if isinstance(row, dict) and isinstance(row.get("id"), str):
                rows[row["id"]] = row
    return rows


def _desktop_sessions() -> Iterator[Session]:
    roster = _roster()
    for key, path in _desktop_blobs():
        marker = ".transcript.replicas."
        if marker not in key:
            continue
        agent_id = key.split(marker, 1)[1]
        try:
            data = read_json(path)
            entries = ((data or {}).get("value") or {}).get("entries") or []
            row = roster.get(agent_id, {})
            title = row.get("title") or row.get("name") or ""
            s = Session(
                harness=NAME,
                session_id="desktop:" + agent_id,
                title=clip(title) if isinstance(title, str) else "",
                project=row.get("path") or "",
                synced=True,
            )
            seen: set[str] = set()
            for e in entries:
                if not isinstance(e, dict):
                    continue
                eid = e.get("id")
                if isinstance(eid, str):
                    if eid in seen:
                        continue
                    seen.add(eid)
                ts = parse_ts(e.get("timestampMs"))
                if ts is None:
                    continue
                kind = e.get("kind")
                if kind == "message" and e.get("role") == "user":
                    if e.get("fromAgent") or e.get("channelSender") or e.get("fromUser"):
                        continue
                    s.events.append(Event(ts=ts, role="user"))
                    text = e.get("content") or e.get("richText") or ""
                    if isinstance(text, str) and text.strip():
                        s.user_texts.append(clip(text))
                elif kind == "message" and e.get("role") == "assistant":
                    s.events.append(Event(ts=ts, role="assistant"))
                elif kind == "send-message":
                    s.events.append(Event(ts=ts, role="assistant"))
            if not s.events:
                continue
            s.events.sort(key=lambda ev: ev.ts)
            if not s.title and s.user_texts:
                s.title = s.user_texts[0]
            yield s
        except (AttributeError, TypeError, ValueError):
            continue


def collect() -> Iterator[Session]:
    """Yield Grok CLI sessions and Grok Bot desktop agent conversations."""
    for sdir in _session_dirs():
        try:
            s = _cli_session(sdir)
        except (AttributeError, TypeError, ValueError, OSError):
            continue
        if s is not None:
            yield s
    yield from _desktop_sessions()
