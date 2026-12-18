"""ByteDance Trae / Trae CN / TRAE SOLO IDE chat state plus TRAE CLI (traex rollouts and legacy coco events)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._fmt_helpers import vscdb_items

NAME = "trae"
LABEL = "Trae"
PATHS = [
    "~/Library/Application Support/Trae/User/{globalStorage,workspaceStorage/*}/state.vscdb",
    "~/Library/Application Support/Trae CN/User/{globalStorage,workspaceStorage/*}/state.vscdb",
    "~/.trae/cli/sessions/YYYY/MM/DD/rollout-*.jsonl",
    "~/Library/Caches/coco/sessions/<id>/events.jsonl",
]

APPS = ["Trae", "Trae CN", "TRAE SOLO", "TRAE SOLO CN"]
CLI_ROOTS = [HOME / ".trae" / "cli" / "sessions", HOME / ".trae" / "cli" / "archived_sessions"]
COCO_ROOT = HOME / "Library" / "Caches" / "coco" / "sessions"
_WHERE = ("key LIKE 'memento/icube-ai-agent-storage%' OR key LIKE '%icube-ai-chat-storage%' "
          "OR key LIKE '%icube-ai-ng-chat-storage%'")


def _state_dbs() -> list[Path]:
    out = []
    for app in APPS:
        user = APP_SUPPORT / app / "User"
        g = user / "globalStorage" / "state.vscdb"
        if g.is_file():
            out.append(g)
        out.extend(safe_files(user / "workspaceStorage", "*/state.vscdb"))
    return out


def _rollouts() -> list[Path]:
    out = []
    for root in CLI_ROOTS:
        out.extend(safe_files(root, "**/rollout-*.jsonl"))
    return out


def _coco_files() -> list[Path]:
    return list(safe_files(COCO_ROOT, "*/events.jsonl"))


def detect() -> bool:
    return bool(_rollouts() or _coco_files() or _state_dbs())


def _num(d: dict, key: str) -> int:
    v = d.get(key)
    return int(v) if isinstance(v, (int, float)) and v > 0 else 0


def _find_sessions(obj, depth: int = 0) -> Iterator[dict]:
    if depth > 6:
        return
    if isinstance(obj, dict):
        if isinstance(obj.get("messages"), list) and (obj.get("sessionId") or obj.get("id")):
            yield obj
            return
        for v in obj.values():
            yield from _find_sessions(v, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            yield from _find_sessions(v, depth + 1)


def _ide_session(raw: dict, project: str) -> Session | None:
    created = parse_ts(raw.get("createdAt"))
    updated = parse_ts(raw.get("updatedAt")) or created
    sess = Session(harness=NAME, session_id=str(raw.get("sessionId") or raw.get("id")), project=project)
    model = str(raw.get("model") or "")
    for m in raw["messages"]:
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        if role == "user":
            ts = parse_ts(m.get("timestamp")) or created or updated
            text = text_of(m.get("content"))
            if ts is None or not text.strip():
                continue
            sess.events.append(Event(ts=ts, role="user"))
            sess.user_texts.append(clip(text))
        elif role == "assistant":
            ts = parse_ts(m.get("timestamp")) or updated or created
            if ts is not None:
                sess.events.append(Event(ts=ts, role="assistant", model=model))
    title = raw.get("title") if isinstance(raw.get("title"), str) else ""
    sess.title = clip(title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def _workspace_folder(db: Path) -> str:
    meta = read_json(db.parent / "workspace.json")
    if isinstance(meta, dict):
        folder = meta.get("folder") or meta.get("workspace")
        if isinstance(folder, str):
            return folder.removeprefix("file://")
    return ""


def _from_ide() -> Iterator[Session]:
    best: dict[str, Session] = {}
    for db in _state_dbs():
        project = _workspace_folder(db)
        for _, value in vscdb_items(db, _WHERE):
            for raw in _find_sessions(value):
                try:
                    s = _ide_session(raw, project)
                except Exception:
                    continue
                if s and (s.session_id not in best or len(s.events) > len(best[s.session_id].events)):
                    best[s.session_id] = s
    yield from best.values()


def _user_prompt(text: str) -> str:
    stripped = text.lstrip()
    if stripped.startswith("<") or stripped.startswith("# AGENTS.md") or stripped.startswith("# Context from my IDE"):
        return ""
    return text


def _parse_rollout(path: Path) -> Session | None:
    sess = Session(harness=NAME, session_id=path.stem)
    model = ""
    typed: list[tuple] = []
    items: list[tuple] = []
    by_resp: dict[str, Event] = {}
    last_total = None
    has_records = False
    pending_counts: list[Event] = []
    for rec in read_jsonl(path):
        rtype = rec.get("type")
        payload = rec.get("payload") if isinstance(rec.get("payload"), dict) else {}
        ts = parse_ts(rec.get("timestamp"))
        if rtype == "session_meta":
            if isinstance(payload.get("id"), str):
                sess.session_id = payload["id"]
            if isinstance(payload.get("cwd"), str):
                sess.project = payload["cwd"]
            src = payload.get("source")
            if isinstance(src, dict) and "subagent" in src:
                sess.is_subagent = True
            continue
        if rtype == "turn_context":
            if isinstance(payload.get("model"), str):
                model = payload["model"]
            if not sess.project and isinstance(payload.get("cwd"), str):
                sess.project = payload["cwd"]
            continue
        if ts is None:
            continue
        if rtype == "event_msg":
            ptype = payload.get("type")
            if ptype == "user_message" and isinstance(payload.get("message"), str):
                typed.append((ts, payload["message"]))
            elif ptype == "token_count":
                info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
                total = info.get("total_token_usage") if isinstance(info.get("total_token_usage"), dict) else None
                last = info.get("last_token_usage") if isinstance(info.get("last_token_usage"), dict) else None
                if total is None or last is None:
                    continue
                key = tuple(sorted((k, v) for k, v in total.items() if isinstance(v, (int, float))))
                if key == last_total:
                    continue
                last_total = key
                pending_counts.append(_codex_usage_event(ts, model, last))
            continue
        if rtype == "token_usage_record":
            usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else None
            if usage is None:
                continue
            has_records = True
            ev = _codex_usage_event(ts, model, usage)
            rid = payload.get("response_id")
            if isinstance(rid, str) and rid:
                if rid in by_resp:
                    continue
                by_resp[rid] = ev
            sess.events.append(ev)
            continue
        batch = []
        if rtype == "response_item":
            batch = [payload]
        elif rtype == "history_mutation" and isinstance(payload.get("items"), list):
            batch = payload["items"]
        for item in batch:
            if not isinstance(item, dict):
                continue
            itype = item.get("type")
            if itype == "message" and item.get("role") == "user":
                items.append((ts, text_of(item.get("content"))))
            elif itype in ("function_call", "custom_tool_call", "local_shell_call", "web_search_call"):
                sess.events.append(Event(ts=ts, role="tool", model=model,
                                         tool=str(item.get("name") or itype.removesuffix("_call"))))
    if not has_records:
        sess.events.extend(pending_counts)
    prompts = typed if typed else [(ts, _user_prompt(t)) for ts, t in items]
    for ts, text in prompts:
        if text.strip():
            sess.events.append(Event(ts=ts, role="user"))
            sess.user_texts.append(clip(text))
    sess.title = sess.user_texts[0] if sess.user_texts else ""
    return sess if sess.events else None


def _codex_usage_event(ts, model: str, u: dict) -> Event:
    cached = _num(u, "cached_input_tokens")
    write = _num(u, "cache_write_input_tokens") or _num(u, "cache_creation_input_tokens")
    return Event(ts=ts, role="assistant", model=model,
                 input_tokens=max(_num(u, "input_tokens") - cached - write, 0),
                 output_tokens=_num(u, "output_tokens"),
                 cache_read_tokens=cached, cache_write_tokens=write,
                 reasoning_tokens=_num(u, "reasoning_output_tokens"))


def _parse_coco(path: Path) -> Session | None:
    sess = Session(harness=NAME, session_id=path.parent.name)
    for rec in read_jsonl(path):
        ts = parse_ts(rec.get("created_at"))
        outer = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        msg = outer.get("message") if isinstance(outer.get("message"), dict) else None
        if ts is None or msg is None:
            continue
        extra = outer.get("extra") if isinstance(outer.get("extra"), dict) else (
            rec.get("extra") if isinstance(rec.get("extra"), dict) else {})
        role = msg.get("role")
        if role == "user":
            if not extra.get("is_original_user_input"):
                continue
            text = text_of(msg.get("content"))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif role == "assistant":
            meta = outer.get("response_meta") if isinstance(outer.get("response_meta"), dict) else (
                rec.get("response_meta") if isinstance(rec.get("response_meta"), dict) else {})
            usage = meta.get("usage") if isinstance(meta.get("usage"), dict) else {}
            details = usage.get("prompt_tokens_details") if isinstance(usage.get("prompt_tokens_details"), dict) else {}
            cached = _num(details, "cached_tokens") or _num(usage, "cache_read_input_tokens")
            prompt = _num(usage, "prompt_tokens") or _num(usage, "input_tokens")
            model = str(meta.get("model_name") or meta.get("model") or "")
            sess.events.append(Event(ts=ts, role="assistant", model=model,
                                     input_tokens=max(prompt - cached, 0) if "prompt_tokens" in usage else prompt,
                                     output_tokens=_num(usage, "completion_tokens") or _num(usage, "output_tokens"),
                                     cache_read_tokens=cached))
            for call in msg.get("tool_calls") or []:
                fn = call.get("function") if isinstance(call, dict) and isinstance(call.get("function"), dict) else {}
                sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(fn.get("name") or "")))
    sess.title = sess.user_texts[0] if sess.user_texts else ""
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    seen: set[str] = set()

    def emit(it):
        for s in it:
            if s.session_id not in seen:
                seen.add(s.session_id)
                yield s

    def files(paths, fn):
        for p in paths:
            try:
                s = fn(p)
            except Exception:
                continue
            if s:
                yield s

    yield from emit(files(_rollouts(), _parse_rollout))
    yield from emit(files(_coco_files(), _parse_coco))
    try:
        yield from emit(_from_ide())
    except Exception:
        return
