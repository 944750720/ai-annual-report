"""Cline tasks from VS Code-family globalStorage, the Cline CLI and the Cline SDK session store."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, safe_files, text_of
from . import _cline_like

NAME = "cline"
LABEL = "Cline"
EXT_ID = "saoudrizwan.claude-dev"
PATHS = [
    "~/Library/Application Support/<Code|Cursor|Windsurf|Antigravity|VSCodium|...>/User/globalStorage/saoudrizwan.claude-dev/tasks/<id>/ui_messages.json",
    "~/.cline/data/tasks/<id>/ui_messages.json",
    "~/.cline/data/sessions/<id>/<id>.messages.json",
]

CLINE_DATA = HOME / ".cline" / "data"
SDK_SESSIONS = CLINE_DATA / "sessions"


def _roots() -> list[Path]:
    roots = _cline_like.host_storage_dirs(EXT_ID)
    if (CLINE_DATA / "tasks").is_dir():
        roots.append(CLINE_DATA)
    return roots


def _sdk_files() -> list[Path]:
    return list(safe_files(SDK_SESSIONS, "*/*.messages.json"))


def detect() -> bool:
    """Return True when any Cline task folder or SDK session file exists."""
    for root in _roots():
        for _ in _cline_like.task_dirs(root):
            return True
    return bool(_sdk_files())


def _num(v) -> int:
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _sdk_session(path: Path) -> Session | None:
    payload = read_json(path)
    if isinstance(payload, list):
        payload = {"messages": payload}
    if not isinstance(payload, dict):
        return None
    stem = path.name[: -len(".messages.json")]
    manifest = read_json(path.with_name(f"{stem}.json"))
    manifest = manifest if isinstance(manifest, dict) else {}
    sid = str(payload.get("sessionId") or manifest.get("session_id") or stem)
    s = Session(harness=NAME, session_id=sid)
    s.project = str(manifest.get("cwd") or manifest.get("workspace_root") or "")
    s.is_subagent = payload.get("agent") in ("subagent", "teammate") or bool(manifest.get("parent_session_id")) or stem != path.parent.name
    meta = manifest.get("metadata") if isinstance(manifest.get("metadata"), dict) else {}
    if isinstance(meta.get("title"), str):
        s.title = clip(meta["title"])
    default_model = str(manifest.get("model") or "")
    last_ts = parse_ts(manifest.get("started_at")) or parse_ts(payload.get("updated_at"))
    for m in payload.get("messages") or []:
        if not isinstance(m, dict):
            continue
        ts = parse_ts(m.get("ts")) or last_ts
        if ts is None:
            continue
        last_ts = ts
        content = m.get("content")
        blocks = content if isinstance(content, list) else [{"type": "text", "text": content}] if isinstance(content, str) else []
        role = m.get("role")
        if role == "user":
            if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in blocks):
                continue
            text = text_of(blocks)
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                c = clip(text)
                if c:
                    s.user_texts.append(c)
        elif role == "assistant":
            mi = m.get("modelInfo") if isinstance(m.get("modelInfo"), dict) else {}
            met = m.get("metrics") if isinstance(m.get("metrics"), dict) else {}
            cost = met.get("cost")
            try:
                cost = None if cost is None else float(cost)
            except (TypeError, ValueError):
                cost = None
            s.events.append(
                Event(
                    ts=ts,
                    role="assistant",
                    model=str(mi.get("id") or default_model),
                    input_tokens=_num(met.get("inputTokens")),
                    output_tokens=_num(met.get("outputTokens")),
                    cache_read_tokens=_num(met.get("cacheReadTokens")),
                    cache_write_tokens=_num(met.get("cacheWriteTokens")),
                    cost_usd=cost,
                )
            )
            for b in blocks:
                if isinstance(b, dict) and b.get("type") == "tool_use" and isinstance(b.get("name"), str):
                    s.events.append(Event(ts=ts, role="tool", tool=b["name"]))
    if not s.title:
        if s.user_texts:
            s.title = s.user_texts[0]
        elif isinstance(manifest.get("prompt"), str):
            s.title = clip(manifest["prompt"])
    if not s.events:
        return None
    s.events.sort(key=lambda e: e.ts)
    return s


def collect() -> Iterator[Session]:
    """Yield every Cline task and SDK session."""
    seen: set[str] = set()
    for s in _cline_like.collect_tasks(NAME, _roots(), total_input=False):
        seen.add(s.session_id)
        yield s
    for f in _sdk_files():
        try:
            s = _sdk_session(f)
        except Exception:
            continue
        if s is not None and s.session_id not in seen:
            seen.add(s.session_id)
            yield s
