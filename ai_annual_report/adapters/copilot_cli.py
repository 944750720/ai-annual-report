"""GitHub Copilot CLI: session-state event logs, session-store.db and legacy history files."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, open_sqlite, parse_ts, read_json, read_jsonl, safe_files, text_of

NAME = "copilot-cli"
LABEL = "Copilot CLI"
PATHS = [
    "~/.copilot/session-state/<id>/events.jsonl",
    "~/.copilot/session-state/<id>.jsonl",
    "~/.copilot/session-store.db",
    "~/.copilot/history-session-state/*.json",
]

_USAGE_TYPES = ("session.usage_record", "assistant.usage")


def _roots() -> list[Path]:
    """Return candidate Copilot CLI home directories that exist."""
    cands = []
    env = os.environ.get("COPILOT_HOME")
    if env:
        cands.append(Path(env).expanduser())
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        cands.append(Path(xdg).expanduser() / ".copilot")
    cands.append(HOME / ".copilot")
    seen, out = set(), []
    for c in cands:
        try:
            key = c.resolve()
        except OSError:
            continue
        if key in seen or not c.is_dir():
            continue
        seen.add(key)
        out.append(c)
    return out


def _event_files(root: Path) -> Iterator[tuple[str, Path]]:
    """Yield (session_id, events file) for both directory and flat layouts."""
    state = root / "session-state"
    for p in safe_files(state, "*/events.jsonl"):
        yield p.parent.name, p
    for p in safe_files(state, "*.jsonl"):
        yield p.stem, p


def detect() -> bool:
    """Return True when any Copilot CLI session data exists."""
    for root in _roots():
        for _ in _event_files(root):
            return True
        if (root / "session-store.db").is_file():
            return True
        for _ in safe_files(root / "history-session-state", "*.json"):
            return True
    return False


def _read_yaml_flat(path: Path) -> dict:
    """Parse the top-level scalar keys of a simple workspace.yaml."""
    out: dict = {}
    if not path.is_file():
        return out
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line or line[0] in " \t-#" or ":" not in line:
                    continue
                key, _, val = line.partition(":")
                val = val.strip()
                if len(val) >= 2 and val[0] == val[-1] and val[0] in "'\"":
                    val = val[1:-1]
                out[key.strip()] = val
    except OSError:
        pass
    return out


def _int(v) -> int:
    """Coerce a token count to a non-negative int."""
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _usage_event(ts, usage: dict, fallback_model: str) -> Event:
    """Build an assistant event from a Copilot usage payload."""
    inp = _int(usage.get("inputTokens"))
    cr = _int(usage.get("cacheReadTokens"))
    cw = _int(usage.get("cacheWriteTokens"))
    if cr + cw <= inp:
        inp -= cr + cw
    return Event(
        ts=ts,
        role="assistant",
        model=str(usage.get("model") or usage.get("responseModel") or fallback_model or ""),
        input_tokens=inp,
        output_tokens=_int(usage.get("outputTokens")),
        cache_read_tokens=cr,
        cache_write_tokens=cw,
        reasoning_tokens=_int(usage.get("reasoningTokens")),
    )


def _strip_provider(model: str) -> str:
    """Drop the provider-kind prefix that session.model_change adds to a model id."""
    if not model:
        return ""
    head, sep, rest = model.partition("/")
    if sep and head in ("customendpoint", "anthropic", "gemini", "openai", "copilot", "github", "azure", "byok"):
        return rest
    return model


class _Builder:
    """Accumulate events for one main session and its inline sub-agents."""

    def __init__(self, sid: str):
        self.sid = sid
        self.main = Session(harness=NAME, session_id=sid)
        self.subs: dict[str, Session] = {}

    def target(self, agent_id) -> Session:
        if not agent_id:
            return self.main
        s = self.subs.get(agent_id)
        if s is None:
            s = Session(harness=NAME, session_id=f"{self.sid}:{agent_id}", is_subagent=True)
            self.subs[agent_id] = s
        return s


def _shutdown_fallback(b: _Builder, shutdowns: list) -> None:
    """Turn cumulative shutdown model metrics into per-interval token events."""
    prev: dict[str, dict] = {}
    for ts, metrics in shutdowns:
        if not isinstance(metrics, dict):
            continue
        for model, m in metrics.items():
            usage = (m or {}).get("usage") or {}
            cur = {k: _int(usage.get(k)) for k in ("inputTokens", "outputTokens", "cacheReadTokens", "cacheWriteTokens", "reasoningTokens")}
            old = prev.get(model, {})
            delta = {k: max(0, v - old.get(k, 0)) for k, v in cur.items()}
            prev[model] = cur
            if not any(delta.values()):
                continue
            target = None
            for ev in reversed(b.main.events):
                if ev.role == "assistant" and ev.ts <= ts and (ev.model == model or not ev.model):
                    target = ev
                    break
            if target is None:
                b.main.events.append(_usage_event(ts, {**delta, "model": model}, model))
                continue
            filled = _usage_event(ts, {**delta, "model": model}, model)
            target.model = target.model or model
            target.input_tokens += filled.input_tokens
            target.output_tokens += filled.output_tokens
            target.cache_read_tokens += filled.cache_read_tokens
            target.cache_write_tokens += filled.cache_write_tokens
            target.reasoning_tokens += filled.reasoning_tokens


def _parse_events(sid: str, path: Path, meta: dict) -> list[Session]:
    """Parse one events.jsonl file into the main session plus sub-agent sessions."""
    b = _Builder(sid)
    main = b.main
    main.project = meta.get("cwd", "")
    main.title = clip(meta.get("name") or meta.get("summary") or "")
    model = ""
    usage_ids: set[str] = set()
    msg_ids: set[str] = set()
    pending_msgs: list[tuple] = []
    shutdowns: list = []
    has_usage = False
    for obj in read_jsonl(path):
        typ = obj.get("type")
        data = obj.get("data")
        if not isinstance(data, dict):
            data = {}
        ts = parse_ts(obj.get("timestamp"))
        agent_id = obj.get("agentId")
        if typ == "session.start":
            model = _strip_provider(str(data.get("selectedModel") or "")) or model
            ctx = data.get("context") or {}
            if not main.project and isinstance(ctx, dict):
                main.project = str(ctx.get("cwd") or ctx.get("gitRoot") or "")
            continue
        if typ == "session.resume":
            model = _strip_provider(str(data.get("selectedModel") or "")) or model
            continue
        if typ == "session.model_change":
            model = _strip_provider(str(data.get("newModel") or "")) or model
            continue
        if typ == "session.shutdown":
            if ts is not None:
                shutdowns.append((ts, data.get("modelMetrics")))
            cc = data.get("codeChanges") or {}
            if isinstance(cc, dict):
                main.lines_added = max(main.lines_added, _int(cc.get("linesAdded")))
                main.lines_removed = max(main.lines_removed, _int(cc.get("linesRemoved")))
            continue
        if ts is None:
            continue
        if typ == "user.message":
            text = data.get("content")
            if not isinstance(text, str):
                text = text_of(text)
            if agent_id or not text.strip() or data.get("source") in ("system", "agent"):
                continue
            main.events.append(Event(ts=ts, role="user"))
            main.user_texts.append(clip(text))
            if not main.title:
                main.title = clip(text)
        elif typ in _USAGE_TYPES:
            usage = data.get("usage") if isinstance(data.get("usage"), dict) else data
            acc = usage.get("accounting") if isinstance(usage.get("accounting"), dict) else {}
            uid = str(acc.get("usageId") or usage.get("apiCallId") or obj.get("id") or "")
            if uid in usage_ids:
                continue
            usage_ids.add(uid)
            has_usage = True
            b.target(agent_id).events.append(_usage_event(ts, usage, model))
        elif typ == "assistant.message":
            key = str(data.get("apiCallId") or data.get("messageId") or obj.get("id") or "")
            if key in msg_ids:
                continue
            msg_ids.add(key)
            pending_msgs.append((agent_id, ts, str(data.get("model") or model), str(data.get("apiCallId") or "")))
        elif typ == "tool.execution_start":
            name = str(data.get("toolName") or data.get("toolTitle") or "")
            if name:
                b.target(agent_id).events.append(Event(ts=ts, role="tool", tool=name))
    for agent_id, ts, m, api in pending_msgs:
        if api and api in usage_ids:
            continue
        b.target(agent_id).events.append(Event(ts=ts, role="assistant", model=_strip_provider(m)))
    if not has_usage and shutdowns:
        main.events.sort(key=lambda e: e.ts)
        _shutdown_fallback(b, shutdowns)
    out = [main]
    for s in b.subs.values():
        s.project = main.project
        s.title = main.title
        out.append(s)
    for s in out:
        s.events.sort(key=lambda e: e.ts)
    return [s for s in out if s.events]


def _from_store(root: Path, skip: set[str]) -> Iterator[Session]:
    """Rebuild sessions from session-store.db for ids without an events file."""
    conn = open_sqlite(root / "session-store.db")
    if conn is None:
        return
    try:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "sessions" not in tables:
            return
        for row in conn.execute("SELECT * FROM sessions").fetchall():
            sid = str(row["id"])
            if sid in skip:
                continue
            s = Session(harness=NAME, session_id=sid, project=str(row["cwd"] or ""), title=clip(row["summary"] or ""))
            if "turns" in tables:
                for t in conn.execute("SELECT user_message, timestamp FROM turns WHERE session_id=? ORDER BY turn_index", (sid,)):
                    ts = parse_ts(t["timestamp"])
                    text = t["user_message"] or ""
                    if ts is None or not str(text).strip():
                        continue
                    s.events.append(Event(ts=ts, role="user"))
                    s.user_texts.append(clip(text))
                    if not s.title:
                        s.title = clip(text)
            if "assistant_usage_events" in tables:
                seen: set[str] = set()
                for u in conn.execute("SELECT * FROM assistant_usage_events WHERE session_id=? ORDER BY id", (sid,)):
                    key = str(u["event_id"] or u["id"])
                    if key in seen:
                        continue
                    seen.add(key)
                    ts = parse_ts(u["created_at"])
                    if ts is None:
                        continue
                    s.events.append(_usage_event(ts, {
                        "model": u["model"],
                        "inputTokens": u["input_tokens"],
                        "outputTokens": u["output_tokens"],
                        "cacheReadTokens": u["cache_read_tokens"],
                        "cacheWriteTokens": u["cache_write_tokens"],
                        "reasoningTokens": u["reasoning_tokens"],
                    }, ""))
            s.events.sort(key=lambda e: e.ts)
            if s.events:
                yield s
    except Exception:
        return
    finally:
        conn.close()


def _from_legacy(path: Path) -> Session | None:
    """Parse a legacy history-session-state JSON file."""
    data = read_json(path)
    if not isinstance(data, dict):
        return None
    sid = str(data.get("sessionId") or path.stem)
    model = str(data.get("selectedModel") or "")
    s = Session(harness=NAME, session_id=sid)
    for item in data.get("timeline") or []:
        if not isinstance(item, dict):
            continue
        ts = parse_ts(item.get("timestamp"))
        if ts is None:
            continue
        typ = item.get("type")
        if typ == "user":
            text = item.get("text") or text_of(item.get("content"))
            if not str(text).strip():
                continue
            s.events.append(Event(ts=ts, role="user"))
            s.user_texts.append(clip(text))
            if not s.title:
                s.title = clip(text)
        elif typ in ("copilot", "assistant"):
            s.events.append(Event(ts=ts, role="assistant", model=model))
        elif typ in ("tool_call_requested", "tool_call"):
            name = str(item.get("name") or item.get("toolName") or item.get("toolTitle") or "tool")
            s.events.append(Event(ts=ts, role="tool", tool=name))
    s.events.sort(key=lambda e: e.ts)
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield every Copilot CLI session found on this machine."""
    for root in _roots():
        done: set[str] = set()
        for sid, path in _event_files(root):
            if sid in done:
                continue
            done.add(sid)
            try:
                meta = _read_yaml_flat(path.parent / "workspace.yaml") if path.name == "events.jsonl" else {}
                yield from _parse_events(sid, path, meta)
            except Exception:
                continue
        try:
            yield from _from_store(root, done)
        except Exception:
            pass
        for p in safe_files(root / "history-session-state", "*.json"):
            try:
                s = _from_legacy(p)
            except Exception:
                continue
            if s is not None and s.session_id not in done:
                done.add(s.session_id)
                yield s
