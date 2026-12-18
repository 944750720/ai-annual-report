"""OpenAI Codex (CLI, desktop app and IDE extension) from ~/.codex rollouts and state databases."""

from __future__ import annotations

import io
import json
import os
import re
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, safe_files, read_jsonl, parse_ts, clip, text_of, open_sqlite, is_secret_path

NAME = "codex"
LABEL = "Codex"
PATHS = [
    "~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl",
    "~/.codex/archived_sessions/rollout-*.jsonl",
    "~/.codex/state_*.sqlite",
    "~/.codex/thread_history_*.sqlite",
    "~/.codex/session_index.jsonl",
    "~/.codex/history.jsonl",
]

_TOOL_CALL_TYPES = {
    "function_call",
    "custom_tool_call",
    "local_shell_call",
    "web_search_call",
    "tool_search_call",
    "image_generation_call",
}
_INJECTED_PREFIXES = (
    "<environment_context",
    "<user_instructions",
    "<turn_aborted",
    "<subagent_notification",
    "# AGENTS.md instructions",
)
_SUBAGENT_SOURCES = {"subagent", "guardian_review"}
_ROLLOUT_RE = re.compile(
    r"rollout-.*?([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"
)


def _home() -> Path:
    env = os.environ.get("CODEX_HOME")
    if env:
        p = Path(env).expanduser()
        if p.is_dir():
            return p
    return HOME / ".codex"


def _zstd_module():
    try:
        from compression import zstd
    except ImportError:
        return None
    return zstd


def _rollout_files(root: Path) -> list[Path]:
    files: list[Path] = []
    patterns = ["rollout-*.jsonl"]
    if _zstd_module() is not None:
        patterns.append("rollout-*.jsonl.zst")
    for sub, deep in (("sessions", True), ("archived_sessions", False)):
        base = root / sub
        for pat in patterns:
            files.extend(safe_files(base, ("**/" if deep else "") + pat))
    return sorted(set(files))


def _read_lines(path: Path) -> Iterator[dict]:
    if path.suffix != ".zst":
        yield from read_jsonl(path)
        return
    zstd = _zstd_module()
    if zstd is None or is_secret_path(path):
        return
    try:
        with zstd.open(path, "rb") as raw, io.TextIOWrapper(raw, encoding="utf-8", errors="replace") as f:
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
    except (OSError, EOFError, ValueError):
        return


def detect() -> bool:
    """Return True when any Codex rollout or thread database exists."""
    root = _home()
    if not root.is_dir():
        return False
    if _rollout_files(root):
        return True
    return any(safe_files(root, "state_*.sqlite")) or any(safe_files(root, "thread_history_*.sqlite"))


def _int(v) -> int:
    try:
        return max(int(v or 0), 0)
    except (TypeError, ValueError):
        return 0


def _usage_event(ts, model: str, u: dict) -> Event:
    inp = _int(u.get("input_tokens"))
    cached = _int(u.get("cached_input_tokens"))
    write = _int(u.get("cache_write_input_tokens"))
    return Event(
        ts=ts,
        role="assistant",
        model=model,
        input_tokens=max(inp - cached - write, 0),
        output_tokens=_int(u.get("output_tokens")),
        cache_read_tokens=cached,
        cache_write_tokens=write,
        reasoning_tokens=_int(u.get("reasoning_output_tokens")),
    )


def _usage_delta(cur: dict, prev: dict | None, last: dict | None) -> dict | None:
    keys = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens", "reasoning_output_tokens", "total_tokens")
    if prev is not None:
        d = {k: _int(cur.get(k)) - _int(prev.get(k)) for k in keys}
        if all(v >= 0 for v in d.values()):
            return d if d["total_tokens"] > 0 or d["input_tokens"] > 0 or d["output_tokens"] > 0 else None
    if isinstance(last, dict):
        return last
    return None


def _is_subagent_source(src) -> bool:
    if isinstance(src, dict):
        return "subagent" in src
    if isinstance(src, str):
        s = src.strip()
        if s.startswith("{"):
            try:
                return _is_subagent_source(json.loads(s))
            except ValueError:
                return "subagent" in s
        return s in _SUBAGENT_SOURCES or s.startswith("subagent")
    return False


def _norm_type(t) -> str:
    if not isinstance(t, str) or not t:
        return ""
    return t[0].lower() + t[1:]


def _item_tool(itype: str, item: dict) -> str:
    if itype == "commandExecution":
        return "shell"
    if itype == "mcpToolCall":
        server = item.get("server") or ""
        tool = item.get("tool") or ""
        return f"mcp__{server}__{tool}" if server else str(tool or "mcp")
    if itype == "webSearch":
        return "web_search"
    if itype == "extension":
        kind = item.get("kind") or "extension"
        return "web_search" if kind == "web.search" else str(kind)
    if itype == "fileChange":
        return "apply_patch"
    if itype == "imageGeneration":
        return "image_generation"
    if itype == "imageView":
        return "view_image"
    if itype in ("collabAgentToolCall", "dynamicToolCall"):
        return str(item.get("tool") or item.get("name") or itype)
    return ""


def _response_tool(p: dict) -> str:
    t = p.get("type")
    if t == "local_shell_call":
        return "shell"
    if t == "web_search_call":
        return "web_search"
    if t == "image_generation_call":
        return "image_generation"
    if t == "tool_search_call":
        return "tool_search"
    name = str(p.get("name") or t)
    ns = p.get("namespace")
    if isinstance(ns, str) and ns.startswith("mcp__"):
        return f"{ns}__{name}"
    return name


def _user_text(item_or_payload) -> str:
    if isinstance(item_or_payload, dict):
        if isinstance(item_or_payload.get("message"), str):
            return item_or_payload["message"]
        return text_of(item_or_payload.get("content"))
    return ""


def _is_injected(text: str) -> bool:
    s = text.lstrip()
    return not s or s.startswith(_INJECTED_PREFIXES)


class _Thread:
    __slots__ = ("sid", "events", "titles", "user_texts", "project", "subagent", "imported", "model", "turns")

    def __init__(self, sid: str):
        self.sid = sid
        self.events: list[Event] = []
        self.titles: list[str] = []
        self.user_texts: list[str] = []
        self.project = ""
        self.subagent = False
        self.imported = False
        self.model = ""
        self.turns: set[str] = set()


def _parse_rollout(path: Path, threads: dict[str, _Thread]) -> None:
    lines = list(_read_lines(path))
    if not lines:
        return
    sid = ""
    meta: dict = {}
    for o in lines[:5]:
        if o.get("type") == "session_meta" and isinstance(o.get("payload"), dict):
            meta = o["payload"]
            sid = str(meta.get("id") or meta.get("session_id") or "")
            break
        if "id" in o and "timestamp" in o and "type" not in o:
            meta = o
            sid = str(o.get("id") or "")
            break
    if not sid:
        m = _ROLLOUT_RE.search(path.name)
        if not m:
            return
        sid = m.group(1)
    th = threads.get(sid)
    if th is None:
        th = threads[sid] = _Thread(sid)
    if isinstance(meta.get("cwd"), str) and meta["cwd"] and not th.project:
        th.project = meta["cwd"]
    if _is_subagent_source(meta.get("source")) or meta.get("thread_source") in _SUBAGENT_SOURCES:
        th.subagent = True
    originator = str(meta.get("originator") or "")
    imported = "import" in originator.lower()
    th.imported = th.imported or imported

    has_items = any(o.get("type") == "event_msg" and (o.get("payload") or {}).get("type") == "item_completed" for o in lines)
    has_user_msg = any(o.get("type") == "event_msg" and (o.get("payload") or {}).get("type") == "user_message" for o in lines)
    has_records = any(o.get("type") == "token_usage_record" for o in lines)
    has_counts = any(
        o.get("type") == "event_msg"
        and (o.get("payload") or {}).get("type") == "token_count"
        and isinstance((o.get("payload") or {}).get("info"), dict)
        for o in lines
    )

    model = th.model
    turn = ""
    live = not imported
    prev_total: dict | None = None
    seen_resp: set[str] = set()
    seen_calls: set[str] = set()
    events = th.events

    for o in lines:
        typ = o.get("type")
        p = o.get("payload")
        if not isinstance(p, dict):
            continue
        ts = parse_ts(o.get("timestamp"))
        if typ == "turn_context":
            live = True
            if isinstance(p.get("model"), str) and p["model"]:
                model = p["model"]
            if p.get("turn_id"):
                turn = str(p["turn_id"])
                th.turns.add(turn)
            if isinstance(p.get("cwd"), str) and p["cwd"] and not th.project:
                th.project = p["cwd"]
            continue
        if typ == "token_usage_record":
            if not live or ts is None:
                continue
            rid = str(p.get("response_id") or "")
            if rid and rid in seen_resp:
                continue
            seen_resp.add(rid)
            u = p.get("usage")
            if isinstance(u, dict):
                events.append(_usage_event(ts, model, u))
            continue
        if typ == "response_item":
            ptype = p.get("type")
            if ptype in _TOOL_CALL_TYPES and not has_items and live and ts is not None:
                cid = str(p.get("call_id") or p.get("id") or "")
                if cid and cid in seen_calls:
                    continue
                seen_calls.add(cid)
                events.append(Event(ts=ts, role="tool", model=model, tool=_response_tool(p)))
            elif (
                ptype == "message"
                and p.get("role") == "assistant"
                and not has_records
                and not has_counts
                and not has_items
                and live
                and ts is not None
            ):
                events.append(Event(ts=ts, role="assistant", model=model))
            continue
        if typ != "event_msg":
            continue
        et = p.get("type")
        if et == "task_started":
            if p.get("turn_id"):
                turn = str(p["turn_id"])
                th.turns.add(turn)
            continue
        if et == "thread_settings_applied":
            st = p.get("thread_settings")
            if isinstance(st, dict) and isinstance(st.get("model"), str) and st["model"]:
                model = st["model"]
            continue
        if et == "token_count":
            info = p.get("info")
            if has_records or not isinstance(info, dict):
                continue
            total = info.get("total_token_usage")
            last = info.get("last_token_usage")
            if not isinstance(total, dict):
                continue
            if prev_total is not None and _int(total.get("total_tokens")) == _int(prev_total.get("total_tokens")):
                continue
            d = _usage_delta(total, prev_total, last)
            prev_total = total
            if d and live and ts is not None:
                events.append(_usage_event(ts, model, d))
            continue
        if et == "user_message":
            if not live or ts is None or th.subagent:
                continue
            text = _user_text(p)
            if _is_injected(text):
                continue
            events.append(Event(ts=ts, role="user", model=model))
            th.user_texts.append(clip(text))
            continue
        if et == "agent_message" and not has_items and not has_records and not has_counts:
            if live and ts is not None:
                events.append(Event(ts=ts, role="assistant", model=model))
            continue
        if et == "item_completed":
            item = p.get("item")
            if not isinstance(item, dict):
                continue
            if p.get("turn_id"):
                th.turns.add(str(p["turn_id"]))
            if not live:
                continue
            its = parse_ts(p.get("started_at_ms") or p.get("completed_at_ms")) or ts
            if its is None:
                continue
            itype = _norm_type(item.get("type"))
            if itype == "userMessage":
                if has_user_msg or th.subagent:
                    continue
                text = _user_text(item)
                if _is_injected(text):
                    continue
                events.append(Event(ts=its, role="user", model=model))
                th.user_texts.append(clip(text))
            elif itype == "agentMessage":
                if not has_records and not has_counts:
                    events.append(Event(ts=its, role="assistant", model=model))
            else:
                tool = _item_tool(itype, item)
                if tool:
                    iid = str(item.get("id") or "")
                    if iid and iid in seen_calls:
                        continue
                    seen_calls.add(iid)
                    events.append(Event(ts=its, role="tool", model=model, tool=tool))
    th.model = model


def _latest_db(root: Path, prefix: str) -> Path | None:
    best: tuple[int, Path] | None = None
    for p in safe_files(root, f"{prefix}_*.sqlite"):
        m = re.fullmatch(rf"{prefix}_(\d+)\.sqlite", p.name)
        if not m:
            continue
        v = int(m.group(1))
        if best is None or v > best[0]:
            best = (v, p)
    return best[1] if best else None


def _columns(conn, table: str) -> set[str]:
    try:
        return {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
    except Exception:
        return set()


def _load_state(root: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    path = _latest_db(root, "state")
    if path is None:
        return out
    conn = open_sqlite(path)
    if conn is None:
        return out
    try:
        cols = _columns(conn, "threads")
        if not cols or "id" not in cols:
            return out
        want = [c for c in ("id", "created_at", "source", "thread_source", "cwd", "title", "name", "first_user_message", "model", "originator", "agent_path") if c in cols]
        for r in conn.execute(f"SELECT {', '.join(want)} FROM threads"):
            out[str(r["id"])] = {k: r[k] for k in want}
    except Exception:
        pass
    finally:
        conn.close()
    return out


def _load_titles(root: Path) -> dict[str, str]:
    titles: dict[str, str] = {}
    for o in read_jsonl(root / "history.jsonl"):
        sid = o.get("session_id")
        if isinstance(sid, str) and sid not in titles and isinstance(o.get("text"), str):
            titles[sid] = o["text"]
    for o in read_jsonl(root / "session_index.jsonl"):
        sid = o.get("id")
        name = o.get("thread_name")
        if isinstance(sid, str) and isinstance(name, str) and name.strip():
            titles[sid] = name
    return titles


def _supplement_from_history(root: Path, threads: dict[str, _Thread], state: dict[str, dict]) -> None:
    path = _latest_db(root, "thread_history")
    if path is None:
        return
    conn = open_sqlite(path)
    if conn is None:
        return
    try:
        turns: dict[tuple[str, str], int | None] = {}
        for r in conn.execute("SELECT thread_id, turn_id, started_at FROM thread_turns"):
            turns[(str(r["thread_id"]), str(r["turn_id"]))] = r["started_at"]
        cur = conn.execute(
            "SELECT thread_id, turn_id, item_type, item_json, created_at_ms, started_at_ms "
            "FROM thread_items ORDER BY thread_id, rollout_ordinal"
        )
        for r in cur:
            try:
                tid = str(r["thread_id"])
                turn = str(r["turn_id"])
                th = threads.get(tid)
                if th is not None and turn in th.turns:
                    continue
                meta = state.get(tid, {})
                imported = th.imported if th is not None else "import" in str(meta.get("originator") or "").lower()
                if imported:
                    started = turns.get((tid, turn))
                    created = meta.get("created_at")
                    if started is not None and created is not None and int(started) < int(created) - 300:
                        continue
                ts = parse_ts(r["started_at_ms"] or r["created_at_ms"])
                if ts is None:
                    continue
                itype = _norm_type(r["item_type"])
                if itype not in ("userMessage", "agentMessage") and not _item_tool(itype, {}):
                    continue
                if th is None:
                    th = threads[tid] = _Thread(tid)
                    th.imported = imported
                    th.subagent = _is_subagent_source(meta.get("source")) or meta.get("thread_source") in _SUBAGENT_SOURCES
                    th.project = str(meta.get("cwd") or "")
                    th.model = str(meta.get("model") or "")
                model = th.model or str(meta.get("model") or "")
                if itype == "userMessage":
                    if th.subagent:
                        continue
                    item = json.loads(r["item_json"])
                    text = _user_text(item)
                    if _is_injected(text):
                        continue
                    th.events.append(Event(ts=ts, role="user", model=model))
                    th.user_texts.append(clip(text))
                elif itype == "agentMessage":
                    th.events.append(Event(ts=ts, role="assistant", model=model))
                else:
                    item = json.loads(r["item_json"])
                    tool = _item_tool(itype, item if isinstance(item, dict) else {})
                    if tool:
                        th.events.append(Event(ts=ts, role="tool", model=model, tool=tool))
            except (ValueError, TypeError, KeyError):
                continue
    except Exception:
        pass
    finally:
        conn.close()


def collect() -> Iterator[Session]:
    """Yield one Session per Codex thread, merging paginated rollouts and the thread-history database."""
    root = _home()
    if not root.is_dir():
        return
    threads: dict[str, _Thread] = {}
    for path in _rollout_files(root):
        try:
            _parse_rollout(path, threads)
        except Exception:
            continue
    state = _load_state(root)
    titles = _load_titles(root)
    _supplement_from_history(root, threads, state)

    for sid, th in threads.items():
        if not th.events:
            continue
        meta = state.get(sid, {})
        fallback_model = str(meta.get("model") or "")
        for e in th.events:
            if not e.model:
                e.model = fallback_model or th.model
        th.events.sort(key=lambda e: e.ts)
        title = (
            titles.get(sid)
            or str(meta.get("name") or "")
            or str(meta.get("title") or "")
            or str(meta.get("first_user_message") or "")
            or (th.user_texts[0] if th.user_texts else "")
        )
        subagent = th.subagent or _is_subagent_source(meta.get("source")) or meta.get("thread_source") in _SUBAGENT_SOURCES
        if subagent:
            th.events = [e for e in th.events if e.role != "user"]
            if not th.events:
                continue
        yield Session(
            harness=NAME,
            session_id=sid,
            events=th.events,
            title=clip(title),
            project=th.project or str(meta.get("cwd") or ""),
            user_texts=[] if subagent else [t for t in th.user_texts if t],
            is_subagent=bool(subagent),
        )
