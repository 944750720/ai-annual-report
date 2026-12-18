"""Tencent CodeBuddy: CLI / IDE 5.x JSONL transcripts in ~/.codebuddy/projects and IDE 4.x history JSON."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._fmt_helpers import maybe_json

NAME = "codebuddy"
LABEL = "CodeBuddy"
PATHS = [
    "~/.codebuddy/projects/<project>/<session>.jsonl",
    "~/Library/Application Support/CodeBuddyExtension/Data/**/history/<ws>/<conversation>/index.json",
]

CLI_ROOT = HOME / ".codebuddy" / "projects"
IDE_ROOT = APP_SUPPORT / "CodeBuddyExtension" / "Data"
_QUERY = re.compile(r"<user_query>(.*?)</user_query>", re.S)


def _cli_files() -> list[Path]:
    return list(safe_files(CLI_ROOT, "**/*.jsonl"))


def _ide_files() -> list[Path]:
    return [p for p in safe_files(IDE_ROOT, "**/history/*/*/index.json")]


def detect() -> bool:
    return bool(_cli_files() or _ide_files())


def _first(d: dict, keys, positive=False):
    vals = [d.get(k) for k in keys if isinstance(d.get(k), (int, float))]
    if positive:
        for v in vals:
            if v > 0:
                return int(v)
    return max(int(vals[0]), 0) if vals else None


def _usage(u: dict) -> tuple[int, int, int, int, int]:
    details = u.get("prompt_tokens_details") if isinstance(u.get("prompt_tokens_details"), dict) else {}
    cache_read = _first(u, ["cache_read_input_tokens", "cacheReadInputTokens", "cacheTokens",
                            "prompt_cache_hit_tokens", "cached_tokens"], True) or _first(details, ["cached_tokens"]) or 0
    cache_write = _first(u, ["cache_creation_input_tokens", "cacheCreationInputTokens", "cachedWriteTokens",
                             "prompt_cache_write_tokens"], True) or 0
    output = _first(u, ["output_tokens", "outputTokens", "completion_tokens"]) or 0
    reasoning = _first(u, ["completion_thinking_tokens", "completionThinkingTokens", "reasoningTokens"]) or 0
    miss = _first(u, ["cachedMissTokens", "cacheMissTokens"])
    if miss is not None:
        inp = miss
    else:
        inp = _first(u, ["input_tokens", "inputTokens", "prompt_tokens"]) or 0
        total = _first(u, ["total_tokens", "totalTokens"])
        openai_style = "prompt_tokens" in u and "input_tokens" not in u and "inputTokens" not in u
        if cache_read and (openai_style or (total is not None and total == inp + output)):
            inp = max(inp - cache_read, 0)
    return inp, output, cache_read, cache_write, reasoning


def _query_text(text: str) -> str:
    m = _QUERY.search(text)
    if m:
        return m.group(1).strip()
    stripped = text.lstrip()
    if stripped.startswith("<"):
        return ""
    return text


def _parse_cli(path: Path) -> Session | None:
    sess = Session(harness=NAME, session_id=path.stem, project=path.parent.name)
    if "subagents" in path.parts:
        sess.is_subagent = True
        sess.session_id = f"{path.parent.parent.name}:{path.stem}"
    titles: dict[str, str] = {}
    by_msg: dict[str, Event] = {}
    for rec in read_jsonl(path):
        itype = rec.get("type")
        if itype in ("custom-title", "ai-title", "topic"):
            field = {"custom-title": "customTitle", "ai-title": "aiTitle", "topic": "topic"}[itype]
            if isinstance(rec.get(field), str) and rec[field].strip():
                titles[itype] = rec[field]
            continue
        if not sess.is_subagent and isinstance(rec.get("sessionId"), str):
            sess.session_id = rec["sessionId"]
        if isinstance(rec.get("cwd"), str) and rec["cwd"]:
            sess.project = rec["cwd"]
        ts = parse_ts(rec.get("timestamp"))
        if ts is None:
            continue
        role = rec.get("role")
        pdata = rec.get("providerData") if isinstance(rec.get("providerData"), dict) else {}
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        if itype == "message" and role == "user":
            if pdata.get("isSummary") or rec.get("isSummary"):
                continue
            text = _query_text(text_of(rec.get("content") if rec.get("content") is not None else msg.get("content")))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
            continue
        if itype == "function_call":
            sess.events.append(Event(ts=ts, role="tool", tool=str(rec.get("name") or "")))
        if itype not in ("message", "function_call", "model-usage"):
            continue
        if itype == "message" and role != "assistant":
            continue
        if rec.get("status") not in (None, "completed"):
            continue
        usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else None
        usage = usage or (pdata.get("usage") if isinstance(pdata.get("usage"), dict) else None)
        usage = usage or (pdata.get("rawUsage") if isinstance(pdata.get("rawUsage"), dict) else None)
        model = str(pdata.get("model") or pdata.get("requestModelId") or msg.get("model") or "")
        mid = pdata.get("messageId") or pdata.get("traceId")
        if itype != "message" and usage is None:
            continue
        if isinstance(mid, str) and mid in by_msg:
            ev = by_msg[mid]
            if usage and not (ev.input_tokens or ev.output_tokens or ev.cache_read_tokens):
                ev.input_tokens, ev.output_tokens, ev.cache_read_tokens, ev.cache_write_tokens, ev.reasoning_tokens = _usage(usage)
            continue
        ev = Event(ts=ts, role="assistant", model=model)
        if usage:
            ev.input_tokens, ev.output_tokens, ev.cache_read_tokens, ev.cache_write_tokens, ev.reasoning_tokens = _usage(usage)
        if isinstance(mid, str):
            by_msg[mid] = ev
        sess.events.append(ev)
    title = titles.get("custom-title") or titles.get("ai-title") or titles.get("topic") or ""
    sess.title = clip(title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def _parse_ide(index: Path) -> Session | None:
    manifest = read_json(index)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("messages"), list):
        return None
    conv_dir = index.parent
    ws_dir = conv_dir.parent
    sess = Session(harness=NAME, session_id=conv_dir.name, project=ws_dir.name)
    ws_index = read_json(ws_dir / "index.json")
    title = ""
    default_model = ""
    if isinstance(ws_index, dict):
        for conv in ws_index.get("conversations") or []:
            if isinstance(conv, dict) and conv.get("id") == conv_dir.name:
                title = conv.get("name") if isinstance(conv.get("name"), str) else ""
                default_model = conv.get("selectedModelId") if isinstance(conv.get("selectedModelId"), str) else ""
    for ref in manifest["messages"]:
        if not isinstance(ref, dict) or not isinstance(ref.get("id"), str):
            continue
        data = read_json(conv_dir / "messages" / f"{ref['id']}.json")
        if not isinstance(data, dict):
            continue
        ts = parse_ts(data.get("createdAt"))
        if ts is None:
            continue
        role = data.get("role")
        inner = maybe_json(data.get("message")) or {}
        extra = maybe_json(data.get("extra")) or {}
        if not isinstance(inner, dict):
            inner = {}
        if not isinstance(extra, dict):
            extra = {}
        model = str(extra.get("modelId") or default_model)
        if role == "user":
            text = _query_text(text_of(inner.get("content")))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
                if "Workspace Folder:" in text_of(inner.get("content")) and sess.project == ws_dir.name:
                    m = re.search(r"Workspace Folder:\s*([^\s<]+)", text_of(inner.get("content")))
                    if m:
                        sess.project = m.group(1)
        elif role == "assistant":
            stats = extra.get("statsSnapshot") if isinstance(extra.get("statsSnapshot"), dict) else {}

            def n(v):
                return int(v) if isinstance(v, (int, float)) and v > 0 else 0

            inp = n(extra.get("lastStepInputTokens", stats.get("inputTokens")))
            cached = n(extra.get("lastStepCachedInputTokens"))
            out = n(extra.get("lastStepOutputTokens", stats.get("outputTokens")))
            sess.events.append(Event(ts=ts, role="assistant", model=model, input_tokens=max(inp - cached, 0),
                                     output_tokens=out, cache_read_tokens=cached,
                                     reasoning_tokens=n(stats.get("thinkingTokens"))))
            for blk in inner.get("content") or []:
                if isinstance(blk, dict) and blk.get("type") in ("tool-call", "tool_use", "tool-use"):
                    sess.events.append(Event(ts=ts, role="tool", model=model,
                                             tool=str(blk.get("toolName") or blk.get("name") or "")))
    sess.title = clip(title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    for path in _cli_files():
        try:
            s = _parse_cli(path)
        except Exception:
            continue
        if s:
            yield s
    for path in _ide_files():
        try:
            s = _parse_ide(path)
        except Exception:
            continue
        if s:
            yield s
