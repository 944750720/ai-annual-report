"""AWS Kiro IDE and Kiro CLI / Amazon Q Developer CLI conversations (JSON files and data.sqlite3)."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, open_sqlite, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._fmt_helpers import file_times

NAME = "kiro"
LABEL = "Kiro"
PATHS = [
    "~/Library/Application Support/Kiro/User/globalStorage/kiro.kiroagent/",
    "~/.kiro/sessions/",
    "~/Library/Application Support/kiro-cli/data.sqlite3",
    "~/Library/Application Support/amazon-q/data.sqlite3",
]

IDE_ROOT = APP_SUPPORT / "Kiro" / "User" / "globalStorage" / "kiro.kiroagent"
SESSIONS_ROOT = HOME / ".kiro" / "sessions"
DBS = [
    APP_SUPPORT / "kiro-cli" / "data.sqlite3",
    APP_SUPPORT / "amazon-q" / "data.sqlite3",
    HOME / ".local" / "share" / "kiro-cli" / "data.sqlite3",
    HOME / ".local" / "share" / "amazon-q" / "data.sqlite3",
]


def _cli_headers() -> list[Path]:
    return [p for p in safe_files(SESSIONS_ROOT / "cli", "*.json")]


def _ide_session_dirs() -> list[Path]:
    return [p for p in safe_files(SESSIONS_ROOT, "*/sess_*/session.json")]


def _ws_sessions() -> list[Path]:
    return [p for p in safe_files(IDE_ROOT / "workspace-sessions", "*/*.json") if p.name != "sessions.json"]


def _chat_files() -> list[Path]:
    return list(safe_files(IDE_ROOT, "*/*.chat"))


def detect() -> bool:
    return bool(any(p.is_file() for p in DBS) or _cli_headers() or _ide_session_dirs() or _ws_sessions()
                or _chat_files())


def _num(d: dict, *keys) -> int:
    for k in keys:
        v = d.get(k)
        if isinstance(v, (int, float)) and v > 0:
            return int(v)
    return 0


def _token_fields(meta: dict) -> tuple[int, int, int, int, int]:
    nested = meta.get("token_usage") or meta.get("usage")
    nested = nested if isinstance(nested, dict) else {}

    def pick(*keys):
        return _num(meta, *keys) or _num(nested, *keys)

    return (pick("input_tokens", "uncached_input_tokens", "input_token_count"),
            pick("output_tokens", "output_token_count"),
            pick("cache_read_input_tokens", "cache_read_tokens", "cache_read", "cache_read_input_token_count"),
            pick("cache_write_input_tokens", "cache_write_tokens", "cache_creation_input_tokens", "cache_write",
                 "cache_write_input_token_count"),
            pick("reasoning_tokens", "reasoning_token_count", "thinking_tokens"))


def _apply_tokens(ev: Event, t: tuple[int, int, int, int, int]) -> None:
    ev.input_tokens += t[0]
    ev.output_tokens += t[1]
    ev.cache_read_tokens += t[2]
    ev.cache_write_tokens += t[3]
    ev.reasoning_tokens += t[4]


def _db_conversation(conv_id: str, cwd: str, value: dict, fallback_ts) -> Session | None:
    sess = Session(harness=NAME, session_id=str(value.get("conversation_id") or conv_id), project=cwd)
    info = value.get("model_info") if isinstance(value.get("model_info"), dict) else {}
    conv_model = str(info.get("model_id") or value.get("model") or "")
    last_ts = fallback_ts
    for turn in value.get("history") or []:
        if isinstance(turn, list) and len(turn) >= 2:
            turn = {"user": turn[0], "assistant": turn[1]}
        if not isinstance(turn, dict):
            continue
        user = turn.get("user") if isinstance(turn.get("user"), dict) else {}
        meta = turn.get("request_metadata") if isinstance(turn.get("request_metadata"), dict) else {}
        uts = parse_ts(user.get("timestamp")) or parse_ts(meta.get("request_start_timestamp_ms")) or last_ts
        if not sess.project:
            env = user.get("env_context") if isinstance(user.get("env_context"), dict) else {}
            state = env.get("env_state") if isinstance(env.get("env_state"), dict) else {}
            if isinstance(state.get("current_working_directory"), str):
                sess.project = state["current_working_directory"]
        content = user.get("content") if isinstance(user.get("content"), dict) else {}
        prompt = content.get("Prompt") if isinstance(content.get("Prompt"), dict) else None
        if prompt and uts is not None:
            text = prompt.get("prompt") if isinstance(prompt.get("prompt"), str) else ""
            if text.strip():
                sess.events.append(Event(ts=uts, role="user"))
                sess.user_texts.append(clip(text))
        asst = turn.get("assistant") if isinstance(turn.get("assistant"), dict) else {}
        ats = parse_ts(meta.get("stream_end_timestamp_ms")) or uts
        if ats is None or not asst:
            continue
        last_ts = ats
        model = str(meta.get("model_id") or conv_model)
        ev = Event(ts=ats, role="assistant", model=model)
        _apply_tokens(ev, _token_fields(meta))
        sess.events.append(ev)
        body = asst.get("ToolUse") if isinstance(asst.get("ToolUse"), dict) else None
        for use in (body or {}).get("tool_uses") or []:
            if isinstance(use, dict):
                sess.events.append(Event(ts=ats, role="tool", model=model, tool=str(use.get("name") or "")))
    sess.title = sess.user_texts[0] if sess.user_texts else ""
    return sess if sess.events else None


def _from_dbs() -> Iterator[Session]:
    for db in DBS:
        conn = open_sqlite(db)
        if conn is None:
            continue
        rows = []
        try:
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            if "conversations_v2" in tables:
                cols = {r[1] for r in conn.execute("PRAGMA table_info(conversations_v2)").fetchall()}
                ts_col = "updated_at" if "updated_at" in cols else ("created_at" if "created_at" in cols else "NULL")
                rows += [(r[0], r[1], r[2], r[3]) for r in conn.execute(
                    f"SELECT key, conversation_id, value, {ts_col} FROM conversations_v2").fetchall()]
            if "conversations" in tables:
                rows += [(r[0], "", r[1], None) for r in conn.execute("SELECT key, value FROM conversations").fetchall()]
        except Exception:
            pass
        finally:
            try:
                conn.close()
            except Exception:
                pass
        _, db_mtime = file_times(db)
        for key, conv_id, value, ts in rows:
            try:
                data = json.loads(value) if isinstance(value, str) else None
                if not isinstance(data, dict):
                    continue
                s = _db_conversation(str(conv_id or key), str(key or ""), data, parse_ts(ts) or db_mtime)
            except Exception:
                continue
            if s:
                yield s


def _cli_session(header_path: Path) -> Session | None:
    header = read_json(header_path)
    if not isinstance(header, dict):
        return None
    sess = Session(harness=NAME, session_id=str(header.get("session_id") or header_path.stem),
                   project=str(header.get("cwd") or ""))
    state = header.get("session_state") if isinstance(header.get("session_state"), dict) else {}
    rts = state.get("rts_model_state") if isinstance(state.get("rts_model_state"), dict) else {}
    info = rts.get("model_info") if isinstance(rts.get("model_info"), dict) else {}
    model = str(info.get("model_id") or "")
    last_ts = parse_ts(header.get("created_at"))
    by_id: dict[str, Event] = {}
    for rec in read_jsonl(header_path.with_suffix(".jsonl")):
        kind = rec.get("kind")
        data = rec.get("data") if isinstance(rec.get("data"), dict) else {}
        meta = data.get("meta") if isinstance(data.get("meta"), dict) else {}
        ts = parse_ts(meta.get("timestamp")) or last_ts
        if ts is None:
            continue
        last_ts = ts
        parts = data.get("content") if isinstance(data.get("content"), list) else []
        if kind == "Prompt":
            text = "\n".join(p.get("data") for p in parts
                             if isinstance(p, dict) and p.get("kind") == "text" and isinstance(p.get("data"), str))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif kind == "AssistantMessage":
            ev = Event(ts=ts, role="assistant", model=model)
            sess.events.append(ev)
            if isinstance(data.get("message_id"), str):
                by_id[data["message_id"]] = ev
            for p in parts:
                if isinstance(p, dict) and p.get("kind") in ("toolUse", "tool_use", "ToolUse"):
                    body = p.get("data") if isinstance(p.get("data"), dict) else p
                    sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(body.get("name") or "")))
    meta_block = state.get("conversation_metadata") if isinstance(state.get("conversation_metadata"), dict) else {}
    for turn in meta_block.get("user_turn_metadatas") or []:
        if not isinstance(turn, dict):
            continue
        tokens = (_num(turn, "input_token_count"), _num(turn, "output_token_count"),
                  _num(turn, "cache_read_input_token_count"), _num(turn, "cache_write_input_token_count"), 0)
        if not any(tokens):
            continue
        target = None
        for mid in turn.get("message_ids") or []:
            if isinstance(mid, str) and mid in by_id:
                target = by_id[mid]
        if target is None:
            ts = parse_ts(turn.get("end_timestamp")) or last_ts
            if ts is None:
                continue
            target = Event(ts=ts, role="assistant", model=model)
            sess.events.append(target)
        _apply_tokens(target, tokens)
    title = header.get("title") if isinstance(header.get("title"), str) else ""
    sess.title = clip(title) if title and title != sess.session_id else (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def _ide_dir_session(session_json: Path) -> Session | None:
    meta = read_json(session_json)
    meta = meta if isinstance(meta, dict) else {}
    paths = meta.get("workspacePaths") if isinstance(meta.get("workspacePaths"), list) else []
    sess = Session(harness=NAME, session_id=str(meta.get("id") or session_json.parent.name),
                   project=str(paths[0]) if paths else session_json.parent.parent.name)
    model = str(meta.get("modelId") or "")
    last_ts = parse_ts(meta.get("createdAt"))
    for rec in read_jsonl(session_json.with_name("messages.jsonl")):
        payload = rec.get("payload") if isinstance(rec.get("payload"), dict) else None
        if payload is None:
            continue
        ts = parse_ts(rec.get("timestamp")) or last_ts
        if ts is None:
            continue
        last_ts = ts
        ptype = payload.get("type")
        if ptype == "user":
            text = text_of(payload.get("content"))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif ptype == "assistant":
            sess.events.append(Event(ts=ts, role="assistant", model=model))
        elif ptype == "tool_call":
            sess.events.append(Event(ts=ts, role="tool", model=model,
                                     tool=str(payload.get("name") or payload.get("toolName") or "")))
    sess.title = sess.user_texts[0] if sess.user_texts else ""
    return sess if sess.events else None


def _ws_session(path: Path, index: dict[str, dict], referenced: set[str]) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("history"), list):
        return None
    sid = str(data.get("sessionId") or path.stem)
    entry = index.get(sid, {})
    created, modified = file_times(path)
    start = parse_ts(entry.get("dateCreated")) or created or modified
    end = modified or start
    if start is None:
        return None
    sess = Session(harness=NAME, session_id=sid,
                   project=str(data.get("workspaceDirectory") or entry.get("workspaceDirectory") or ""))
    for item in data["history"]:
        if not isinstance(item, dict):
            continue
        if isinstance(item.get("executionId"), str):
            referenced.add(item["executionId"])
        msg = item.get("message") if isinstance(item.get("message"), dict) else {}
        role = msg.get("role")
        if role == "user":
            text = text_of(msg.get("content"))
            if text.strip():
                sess.events.append(Event(ts=start, role="user"))
                sess.user_texts.append(clip(text))
        elif role == "assistant":
            sess.events.append(Event(ts=end, role="assistant"))
    title = data.get("title") or entry.get("title")
    sess.title = clip(title) if isinstance(title, str) and title else (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def _chat_session(path: Path) -> Session | None:
    data = read_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("chat"), list):
        return None
    meta = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    created, modified = file_times(path)
    start = parse_ts(meta.get("startTime")) or modified or created
    end = parse_ts(meta.get("endTime")) or start
    if start is None:
        return None
    model = str(meta.get("modelId") or "")
    sess = Session(harness=NAME, session_id=str(data.get("executionId") or path.stem), project=path.parent.name)
    for m in data["chat"]:
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        if role in ("human", "user"):
            text = text_of(m.get("content"))
            if text.strip():
                sess.events.append(Event(ts=start, role="user"))
                sess.user_texts.append(clip(text))
        elif role in ("bot", "assistant"):
            sess.events.append(Event(ts=end, role="assistant", model=model))
        elif role == "tool":
            sess.events.append(Event(ts=end, role="tool", model=model))
    sess.title = sess.user_texts[0] if sess.user_texts else ""
    return sess if sess.events else None


def _ide_sessions() -> Iterator[Session]:
    index: dict[str, dict] = {}
    for sj in safe_files(IDE_ROOT / "workspace-sessions", "*/sessions.json"):
        data = read_json(sj)
        entries = data if isinstance(data, list) else (data.get("sessions") if isinstance(data, dict) else None)
        for e in entries or []:
            if isinstance(e, dict) and isinstance(e.get("sessionId"), str):
                index[e["sessionId"]] = e
    referenced: set[str] = set()
    for path in _ws_sessions():
        try:
            s = _ws_session(path, index, referenced)
        except Exception:
            continue
        if s:
            yield s
    for path in _chat_files():
        try:
            data_id = None
            s = _chat_session(path)
            if s:
                data_id = s.session_id
        except Exception:
            continue
        if s and data_id not in referenced:
            yield s


def collect() -> Iterator[Session]:
    seen: set[str] = set()
    sources = [_from_dbs()]

    def files(paths, fn):
        for p in paths:
            try:
                s = fn(p)
            except Exception:
                continue
            if s:
                yield s

    sources.append(files(_cli_headers(), _cli_session))
    sources.append(files(_ide_session_dirs(), _ide_dir_session))
    sources.append(_ide_sessions())
    for src in sources:
        for s in src:
            if s.session_id in seen:
                continue
            seen.add(s.session_id)
            yield s
