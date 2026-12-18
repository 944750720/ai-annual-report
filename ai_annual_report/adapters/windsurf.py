"""Windsurf (Codeium) Cascade: encrypted per-conversation .pb files plus readable chat state in state.vscdb."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_json, safe_files, text_of
from ._fmt_helpers import file_times, vscdb_items

NAME = "windsurf"
LABEL = "Windsurf"
PATHS = [
    "~/.codeium/windsurf/cascade/<cascade-id>.pb",
    "~/Library/Application Support/Windsurf/User/{globalStorage,workspaceStorage/*}/state.vscdb",
]

CASCADE_DIRS = [HOME / ".codeium" / "windsurf" / "cascade", HOME / ".codeium" / "windsurf-next" / "cascade"]
APPS = ["Windsurf", "Windsurf - Next"]
_CHAT_KEYS = ("workbench.panel.aichat.view.aichat.chatdata", "aiChat.chatdata")
_WHERE = "key IN (?, ?) OR key LIKE '%cascade%'"
_ID_KEYS = ("cascadeId", "cascade_id", "trajectoryId", "sessionId", "id")
_TITLE_KEYS = ("summary", "title", "name", "chatTitle")
_START_KEYS = ("createdTime", "createdAt", "creationDate", "created_at", "startTime")
_END_KEYS = ("lastModifiedTime", "lastUpdatedAt", "updatedAt", "lastMessageDate", "updated_at")


def _pb_files() -> list[Path]:
    out = []
    for d in CASCADE_DIRS:
        out.extend(safe_files(d, "*.pb"))
    return out


def _state_dbs() -> list[Path]:
    out = []
    for app in APPS:
        user = APP_SUPPORT / app / "User"
        g = user / "globalStorage" / "state.vscdb"
        if g.is_file():
            out.append(g)
        out.extend(safe_files(user / "workspaceStorage", "*/state.vscdb"))
    return out


def detect() -> bool:
    return bool(_pb_files() or _state_dbs())


def _first(d: dict, keys):
    for k in keys:
        v = d.get(k)
        if v not in (None, ""):
            return v
    return None


def _ts_value(v):
    if isinstance(v, dict):
        v = v.get("seconds") or v.get("time")
    return parse_ts(v)


def _walk_meta(obj, out: dict, depth: int = 0) -> None:
    if depth > 6:
        return
    if isinstance(obj, dict):
        cid = _first(obj, _ID_KEYS)
        if isinstance(cid, str) and (_first(obj, _TITLE_KEYS) or _first(obj, _START_KEYS)):
            title = _first(obj, _TITLE_KEYS)
            out.setdefault(cid, {
                "title": title if isinstance(title, str) else "",
                "start": _ts_value(_first(obj, _START_KEYS)),
                "end": _ts_value(_first(obj, _END_KEYS)),
            })
        for k, v in obj.items():
            if isinstance(v, dict) and isinstance(k, str) and len(k) >= 32 and k not in out:
                title = _first(v, _TITLE_KEYS)
                if title or _first(v, _START_KEYS):
                    out[k] = {"title": title if isinstance(title, str) else "",
                              "start": _ts_value(_first(v, _START_KEYS)),
                              "end": _ts_value(_first(v, _END_KEYS))}
            _walk_meta(v, out, depth + 1)
    elif isinstance(obj, list):
        for v in obj:
            _walk_meta(v, out, depth + 1)


def _workspace_folder(db: Path) -> str:
    meta = read_json(db.parent / "workspace.json")
    if isinstance(meta, dict) and isinstance(meta.get("folder"), str):
        return meta["folder"].removeprefix("file://")
    return ""


def _chat_sessions(value, project: str, fallback_ts) -> list[Session]:
    out = []
    if not isinstance(value, dict):
        return out
    if isinstance(value.get("requests"), list):
        start = parse_ts(value.get("creationDate")) or fallback_ts
        sess = Session(harness=NAME, session_id=str(value.get("sessionId") or ""), project=project)
        for req in value["requests"]:
            if not isinstance(req, dict):
                continue
            ts = parse_ts(req.get("timestamp")) or start
            if ts is None:
                continue
            msg = req.get("message") if isinstance(req.get("message"), dict) else {}
            text = msg.get("text") if isinstance(msg.get("text"), str) else text_of(req.get("message"))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
            if req.get("response"):
                sess.events.append(Event(ts=ts, role="assistant"))
        title = value.get("customTitle")
        sess.title = clip(title) if isinstance(title, str) and title else (sess.user_texts[0] if sess.user_texts else "")
        if sess.events and sess.session_id:
            out.append(sess)
    for tab in value.get("tabs") or []:
        if not isinstance(tab, dict) or fallback_ts is None:
            continue
        sess = Session(harness=NAME, session_id=str(tab.get("tabId") or ""), project=project)
        for b in tab.get("bubbles") or []:
            if not isinstance(b, dict):
                continue
            kind = str(b.get("type"))
            ts = parse_ts(b.get("timestamp")) or fallback_ts
            if kind in ("user", "1"):
                text = b.get("text") or b.get("rawText") or b.get("initText") or ""
                if isinstance(text, str) and text.strip():
                    sess.events.append(Event(ts=ts, role="user"))
                    sess.user_texts.append(clip(text))
            elif kind in ("assistant", "ai", "2"):
                sess.events.append(Event(ts=ts, role="assistant"))
        title = tab.get("chatTitle")
        sess.title = clip(title) if isinstance(title, str) and title else (sess.user_texts[0] if sess.user_texts else "")
        if sess.events and sess.session_id:
            out.append(sess)
    return out


def collect() -> Iterator[Session]:
    meta: dict[str, dict] = {}
    projects: dict[str, str] = {}
    chats: list[Session] = []
    for db in _state_dbs():
        project = _workspace_folder(db)
        _, db_mtime = file_times(db)
        try:
            items = vscdb_items(db, _WHERE, _CHAT_KEYS)
        except Exception:
            continue
        for key, value in items:
            try:
                if key in _CHAT_KEYS:
                    chats.extend(_chat_sessions(value, project, db_mtime))
                else:
                    found: dict[str, dict] = {}
                    _walk_meta(value, found)
                    for cid, info in found.items():
                        meta.setdefault(cid, info)
                        if project:
                            projects.setdefault(cid, project)
            except Exception:
                continue
    seen: set[str] = set()
    for path in _pb_files():
        try:
            created, modified = file_times(path)
            info = meta.get(path.stem, {})
            start = info.get("start") or created or modified
            if start is None:
                continue
            sess = Session(harness=NAME, session_id=path.stem, project=projects.get(path.stem, ""))
            sess.events.append(Event(ts=start, role="user"))
            sess.title = clip(info.get("title") or "")
        except Exception:
            continue
        seen.add(sess.session_id)
        yield sess
    for sess in chats:
        if sess.session_id not in seen:
            seen.add(sess.session_id)
            yield sess
