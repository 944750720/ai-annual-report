"""Alibaba Qoder IDE / Qoder CLI / Qoder CN: Claude-Code-style JSONL transcripts under ~/.qoder/projects."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_jsonl, safe_files, text_of

NAME = "qoder"
LABEL = "Qoder"
PATHS = [
    "~/.qoder/projects/<project>/<session>.jsonl",
    "~/.qoder-cn/projects/<project>/<session>.jsonl",
    "~/Library/Application Support/Qoder/SharedClientCache/cli/projects/<project>/<session>.jsonl",
]

_NOISE = ("<command-", "<local-command", "<system-reminder>", "Caveat:", "<bash-", "[Request interrupted")


def _roots() -> list[Path]:
    roots = []
    for env in ("QODER_CONFIG_DIR", "QODERCN_CONFIG_DIR"):
        if os.environ.get(env):
            roots.append(Path(os.environ[env]).expanduser() / "projects")
    roots += [
        HOME / ".qoder" / "projects",
        HOME / ".qoder-cn" / "projects",
        HOME / ".qoderwork" / "projects",
        APP_SUPPORT / "Qoder" / "SharedClientCache" / "cli" / "projects",
        APP_SUPPORT / "Qoder CN" / "SharedClientCache" / "cli" / "projects",
    ]
    return roots


def _files() -> list[Path]:
    out = []
    for root in _roots():
        for p in safe_files(root, "**/*.jsonl"):
            if p.name == "journal.jsonl" or p.name.endswith(".checkpoints.jsonl"):
                continue
            out.append(p)
    return out


def detect() -> bool:
    return bool(_files())


def _num(d: dict, key: str) -> int:
    v = d.get(key)
    return int(v) if isinstance(v, (int, float)) and v > 0 else 0


def _user_text(content) -> str:
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return ""
    text = text_of(content)
    if text.lstrip().startswith(_NOISE):
        return ""
    return text


def _parse(path: Path) -> Session | None:
    sub = "subagents" in path.parts or path.stem.startswith("agent-")
    sess = Session(harness=NAME, session_id=path.stem, is_subagent=sub)
    if sub and "subagents" in path.parts:
        sess.session_id = f"{path.parent.parent.name}:{path.stem}"
    by_msg: dict[str, Event] = {}
    seen_tools: set[str] = set()
    title = ""
    for rec in read_jsonl(path):
        rtype = rec.get("type")
        if rtype == "summary" and isinstance(rec.get("summary"), str):
            title = title or rec["summary"]
            continue
        if rtype in ("custom-title", "ai-title"):
            t = rec.get("customTitle") or rec.get("aiTitle") or rec.get("title")
            if isinstance(t, str) and t.strip():
                title = t
            continue
        if not sub and isinstance(rec.get("sessionId"), str):
            sess.session_id = rec["sessionId"]
        if isinstance(rec.get("cwd"), str) and not sess.project:
            sess.project = rec["cwd"]
        if rec.get("isSidechain"):
            sess.is_subagent = True
        ts = parse_ts(rec.get("timestamp"))
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else None
        if ts is None or msg is None:
            continue
        if rtype == "user":
            if rec.get("isMeta") or rec.get("isCompactSummary"):
                continue
            text = _user_text(msg.get("content"))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif rtype == "assistant":
            model = str(msg.get("model") or "")
            if model == "<synthetic>":
                continue
            usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else {}
            mid = msg.get("id") if isinstance(msg.get("id"), str) else None
            ev = by_msg.get(mid) if mid else None
            if ev is None:
                ev = Event(ts=ts, role="assistant", model=model)
                sess.events.append(ev)
                if mid:
                    by_msg[mid] = ev
            if usage:
                ev.input_tokens = max(ev.input_tokens, _num(usage, "input_tokens"))
                ev.output_tokens = max(ev.output_tokens, _num(usage, "output_tokens"))
                ev.cache_read_tokens = max(ev.cache_read_tokens, _num(usage, "cache_read_input_tokens"))
                ev.cache_write_tokens = max(ev.cache_write_tokens, _num(usage, "cache_creation_input_tokens"))
            for block in msg.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    tid = str(block.get("id") or "")
                    if tid and tid in seen_tools:
                        continue
                    seen_tools.add(tid)
                    sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(block.get("name") or "")))
    if not sess.project:
        sess.project = (path.parent.parent if "subagents" in path.parts else path.parent).name
    sess.title = clip(title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    seen: set[str] = set()
    for path in _files():
        try:
            s = _parse(path)
        except Exception:
            continue
        if s and s.session_id not in seen:
            seen.add(s.session_id)
            yield s
