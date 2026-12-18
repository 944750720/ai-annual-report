"""Shared reader for Cline-format task folders (Cline, Roo Code, legacy Kilo Code)."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, is_secret_path, parse_ts, read_json

_CWD_RE = re.compile(r"# Current (?:Working|Workspace) Directory \((.+?)\) Files")
_MODEL_RE = re.compile(r"<model>([^<\n]{1,200})</model>")
_HEAD_BYTES = 262144

_TOOL_ASKS = {"tool", "command", "use_mcp_server", "browser_action_launch", "new_task", "use_subagents"}
_TOOL_SAYS = {"tool", "command", "use_mcp_server", "browser_action_launch"}
_USER_SAYS = {"task", "user_feedback"}


def host_storage_dirs(ext_id: str) -> list[Path]:
    """Return every VS Code-family globalStorage folder of one extension id (Code, Cursor, Windsurf, Antigravity, VSCodium, ...)."""
    out: list[Path] = []
    ext_lower = ext_id.lower()
    candidates = []
    try:
        candidates.extend(APP_SUPPORT.glob("*/User/globalStorage/*"))
    except OSError:
        pass
    for remote in (".vscode-server", ".vscode-server-insiders", ".cursor-server", ".windsurf-server"):
        try:
            candidates.extend((HOME / remote / "data" / "User" / "globalStorage").glob("*"))
        except OSError:
            continue
    for p in candidates:
        try:
            if p.name.lower() == ext_lower and p.is_dir():
                out.append(p)
        except OSError:
            continue
    return out


def task_dirs(root: Path) -> Iterator[Path]:
    """Yield task folders under root/tasks that contain ui_messages.json."""
    tasks = root / "tasks"
    try:
        if not tasks.is_dir():
            return
        for d in tasks.iterdir():
            if d.is_dir() and (d / "ui_messages.json").is_file():
                yield d
    except OSError:
        return


def _head(path: Path) -> str:
    if is_secret_path(path):
        return ""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(_HEAD_BYTES)
    except OSError:
        return ""


def _num(v) -> int:
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _cost(v) -> float | None:
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return None


def _json_text(text) -> dict:
    if not isinstance(text, str) or not text.startswith("{"):
        return {}
    try:
        d = json.loads(text)
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def _tool_name(m: dict, kind: str) -> str:
    if kind in ("command",):
        return "execute_command"
    if kind == "browser_action_launch":
        return "browser_action"
    if kind == "new_task":
        return "new_task"
    if kind == "use_subagents":
        return "use_subagents"
    info = _json_text(m.get("text"))
    if kind == "use_mcp_server":
        name = info.get("toolName") or info.get("uri") or "mcp"
        server = info.get("serverName")
        return f"mcp:{server}/{name}" if server else f"mcp:{name}"
    name = info.get("tool")
    return name if isinstance(name, str) and name else ""


def load_history_index(roots: list[Path]) -> dict[str, dict]:
    """Merge taskHistory.json style index entries keyed by task id."""
    out: dict[str, dict] = {}
    for root in roots:
        for f in (root / "state" / "taskHistory.json", root / "tasks" / "taskHistory.json", root / "tasks" / "_index.json"):
            d = read_json(f)
            items = d
            if isinstance(d, dict):
                items = d.get("items") or d.get("tasks") or d.get("history") or []
            if isinstance(items, list):
                for it in items:
                    if isinstance(it, dict) and isinstance(it.get("id"), str):
                        out.setdefault(it["id"], {}).update(it)
    return out


def _model_timeline(task: Path) -> list[tuple]:
    meta = read_json(task / "task_metadata.json")
    out = []
    if isinstance(meta, dict):
        for m in meta.get("model_usage") or []:
            if isinstance(m, dict) and m.get("model_id"):
                ts = parse_ts(m.get("ts"))
                if ts is not None:
                    out.append((ts, str(m["model_id"])))
    out.sort(key=lambda x: x[0])
    return out


def _model_at(timeline: list[tuple], ts, default: str) -> str:
    model = default
    for t, m in timeline:
        if t <= ts:
            model = m
        else:
            break
    return model


def parse_task(harness: str, task: Path, history: dict | None, total_input: bool) -> Session | None:
    """Parse one task folder; total_input=True means tokensIn includes cache tokens when apiProtocol is recorded."""
    msgs = read_json(task / "ui_messages.json")
    if not isinstance(msgs, list):
        return None
    hist = dict(history or {})
    item = read_json(task / "history_item.json")
    if isinstance(item, dict):
        hist.update(item)
    s = Session(harness=harness, session_id=task.name)
    api_head = _head(task / "api_conversation_history.json")
    m = _CWD_RE.search(api_head)
    s.project = str(hist.get("cwdOnTaskInitialization") or hist.get("workspace") or (m.group(1) if m else "") or "")
    if hist.get("parentTaskId") or hist.get("rootTaskId") and hist.get("rootTaskId") != task.name:
        s.is_subagent = True
    models = _MODEL_RE.findall(api_head)
    default_model = str(hist.get("modelId") or (models[-1].strip() if models else ""))
    timeline = _model_timeline(task)
    seen_ts: set = set()
    pending: Event | None = None
    for msg in msgs:
        if not isinstance(msg, dict) or msg.get("partial"):
            continue
        ts = parse_ts(msg.get("ts"))
        if ts is None:
            continue
        typ = msg.get("type")
        say = msg.get("say") if typ == "say" else None
        ask = msg.get("ask") if typ == "ask" else None
        key = (msg.get("ts"), typ, say or ask)
        if key in seen_ts:
            continue
        seen_ts.add(key)
        if say in _USER_SAYS:
            text = msg.get("text")
            if isinstance(text, str) and text.strip():
                s.events.append(Event(ts=ts, role="user"))
                c = clip(text)
                if c:
                    s.user_texts.append(c)
                    if not s.title and say == "task":
                        s.title = c
            continue
        if say in ("api_req_started", "subagent_usage"):
            info = _json_text(msg.get("text"))
            mi = msg.get("modelInfo") if isinstance(msg.get("modelInfo"), dict) else {}
            model = str(mi.get("modelId") or _model_at(timeline, ts, default_model) or "")
            tin = _num(info.get("tokensIn"))
            cr = _num(info.get("cacheReads"))
            cw = _num(info.get("cacheWrites"))
            if total_input and info.get("apiProtocol") and tin >= cr + cw:
                tin -= cr + cw
            ev = Event(
                ts=ts,
                role="assistant",
                model=model,
                input_tokens=tin,
                output_tokens=_num(info.get("tokensOut")),
                cache_read_tokens=cr,
                cache_write_tokens=cw,
                cost_usd=_cost(info.get("cost")),
            )
            s.events.append(ev)
            pending = ev if (say == "api_req_started" and "tokensIn" not in info and "tokensOut" not in info) else None
            continue
        if say == "api_req_finished":
            info = _json_text(msg.get("text"))
            if pending is not None:
                pending.input_tokens = _num(info.get("tokensIn"))
                pending.output_tokens = _num(info.get("tokensOut"))
                pending.cache_read_tokens = _num(info.get("cacheReads"))
                pending.cache_write_tokens = _num(info.get("cacheWrites"))
                pending.cost_usd = _cost(info.get("cost"))
                pending = None
            continue
        kind = ask if ask in _TOOL_ASKS else (say if say in _TOOL_SAYS else None)
        if kind:
            name = _tool_name(msg, kind)
            if name:
                s.events.append(Event(ts=ts, role="tool", tool=name))
    if not s.title:
        t = hist.get("task")
        if isinstance(t, str):
            s.title = clip(t)
    if not s.events:
        return None
    s.events.sort(key=lambda e: e.ts)
    return s


def collect_tasks(harness: str, roots: list[Path], total_input: bool) -> Iterator[Session]:
    """Yield sessions from every task folder under the given storage roots, de-duplicated by task id."""
    index = load_history_index(roots)
    seen: set[str] = set()
    for root in roots:
        for task in task_dirs(root):
            if task.name in seen:
                continue
            try:
                s = parse_task(harness, task, index.get(task.name), total_input)
            except Exception:
                continue
            if s is not None:
                seen.add(task.name)
                yield s
