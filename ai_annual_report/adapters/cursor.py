"""Cursor (now Grok Build) IDE composer/chat history and cursor-agent CLI chats."""

from __future__ import annotations

import json
import re
import sqlite3
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlparse

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, open_sqlite, parse_ts, safe_files

NAME = "cursor"
LABEL = "Cursor"
PATHS = [
    "~/Library/Application Support/Cursor/User/globalStorage/state.vscdb",
    "~/Library/Application Support/Cursor/User/workspaceStorage/*/state.vscdb",
    "~/.cursor/chats/*/*/store.db",
    "~/.cursor/acp-sessions/*/store.db",
    "~/.cursor/ai-tracking/ai-code-tracking.db",
]

_USER_ROOT = APP_SUPPORT / "Cursor" / "User"
_GLOBAL_DB = _USER_ROOT / "globalStorage" / "state.vscdb"
_WS_ROOT = _USER_ROOT / "workspaceStorage"
_DOT = HOME / ".cursor"
_TRACKING_DB = _DOT / "ai-tracking" / "ai-code-tracking.db"
_USER_QUERY = re.compile(r"<user_query>(.*?)</user_query>", re.S)


def detect() -> bool:
    """Return True when any Cursor IDE or CLI history store exists."""
    if _GLOBAL_DB.is_file():
        return True
    if any(_WS_ROOT.glob("*/state.vscdb")):
        return True
    return any(_DOT.glob("chats/*/*/store.db")) or any(_DOT.glob("acp-sessions/*/store.db"))


def collect() -> Iterator[Session]:
    """Yield every Cursor IDE composer, legacy inline generation group and CLI chat."""
    workspaces = _workspace_folders()
    lines = _tracked_lines()
    seen: set[str] = set()
    for sess in _ide_sessions(workspaces, lines):
        seen.add(sess.session_id)
        yield sess
    for sess in _cli_sessions():
        if sess.session_id not in seen:
            seen.add(sess.session_id)
            yield sess


def _loads(value):
    if value is None:
        return None
    if isinstance(value, (bytes, bytearray, memoryview)):
        try:
            value = bytes(value).decode("utf-8")
        except UnicodeDecodeError:
            return None
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return None


def _uri_path(uri) -> str:
    if isinstance(uri, dict):
        p = uri.get("fsPath") or uri.get("path")
        return p if isinstance(p, str) else ""
    if isinstance(uri, str):
        if uri.startswith("file://"):
            return unquote(urlparse(uri).path)
        return uri
    return ""


def _workspace_folders() -> dict[str, str]:
    out: dict[str, str] = {}
    for wj in safe_files(_WS_ROOT, "*/workspace.json"):
        try:
            d = json.loads(wj.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        if not isinstance(d, dict):
            continue
        folder = _uri_path(d.get("folder") or d.get("workspace") or "")
        if folder:
            out[wj.parent.name] = folder
    return out


def _tracked_lines() -> dict[str, int]:
    out: dict[str, int] = defaultdict(int)
    conn = open_sqlite(_TRACKING_DB)
    if conn is None:
        return out
    try:
        for row in conn.execute(
            "SELECT conversationId, COUNT(*) FROM ai_code_hashes "
            "WHERE source = 'composer' AND conversationId IS NOT NULL GROUP BY conversationId"
        ):
            out[row[0]] = int(row[1] or 0)
    except sqlite3.Error:
        pass
    finally:
        conn.close()
    return out


def _int(v) -> int:
    try:
        return int(v or 0)
    except (TypeError, ValueError):
        return 0


def _bubble_ts(b: dict):
    for v in (
        b.get("createdAt"),
        b.get("startedAtMs"),
        (b.get("timingInfo") or {}).get("clientStartTime") if isinstance(b.get("timingInfo"), dict) else None,
        (b.get("timingInfo") or {}).get("clientRpcSendTime") if isinstance(b.get("timingInfo"), dict) else None,
        b.get("completedAtMs"),
    ):
        ts = parse_ts(v)
        if ts is not None:
            return ts
    return None


def _bubble_type(b: dict) -> int:
    t = b.get("type")
    if t in (1, "1", "user"):
        return 1
    if t in (2, "2", "ai", "assistant"):
        return 2
    return 0


def _bubble_model(b: dict) -> str:
    mi = b.get("modelInfo")
    if isinstance(mi, dict) and isinstance(mi.get("modelName"), str):
        return mi["modelName"]
    m = b.get("modelType") or b.get("model")
    return m if isinstance(m, str) else ""


def _bubble_tokens(b: dict) -> tuple[int, int]:
    tc = b.get("tokenCount")
    if isinstance(tc, dict):
        return _int(tc.get("inputTokens")), _int(tc.get("outputTokens"))
    return 0, 0


def _composer_model(cd: dict) -> str:
    mc = cd.get("modelConfig")
    if isinstance(mc, dict) and isinstance(mc.get("modelName"), str):
        return mc["modelName"]
    return ""


def _events_from_bubbles(bubbles: list[dict], default_model: str) -> tuple[list[Event], list[str]]:
    events: list[Event] = []
    texts: list[str] = []
    call: Event | None = None
    call_tool_id: str | None = None
    prev_kind = ""
    last_ts = None
    for b in bubbles:
        kind = _bubble_type(b)
        ts = _bubble_ts(b)
        if ts is None:
            ts = last_ts
        if ts is None:
            continue
        last_ts = ts
        if kind == 1:
            call = None
            call_tool_id = None
            prev_kind = "user"
            if b.get("isSimulatedMsg") or b.get("isSummary"):
                continue
            text = b.get("text") if isinstance(b.get("text"), str) else ""
            events.append(Event(ts=ts, role="user"))
            if text.strip():
                texts.append(clip(text))
            continue
        if kind != 2:
            continue
        tf = b.get("toolFormerData")
        model = _bubble_model(b) or default_model
        inp, out = _bubble_tokens(b)
        if isinstance(tf, dict) and tf:
            mcid = tf.get("modelCallId") if isinstance(tf.get("modelCallId"), str) and tf.get("modelCallId") else None
            if call is None:
                new_call = True
            elif mcid is None:
                new_call = False
            elif call_tool_id is None:
                new_call = prev_kind == "tool"
            else:
                new_call = mcid != call_tool_id
            if new_call:
                call = Event(ts=ts, role="assistant", model=model)
                events.append(call)
                call_tool_id = None
            if call_tool_id is None:
                call_tool_id = mcid
            name = tf.get("name") if isinstance(tf.get("name"), str) else ""
            events.append(Event(ts=ts, role="tool", tool=name or str(tf.get("tool") or "unknown")))
            prev_kind = "tool"
        else:
            if call is None or prev_kind == "tool":
                call = Event(ts=ts, role="assistant", model=model)
                call_tool_id = None
                events.append(call)
            prev_kind = "assistant"
        if call is not None:
            call.input_tokens += inp
            call.output_tokens += out
            if not call.model and model:
                call.model = model
    return events, texts


def _ordered(bubbles: dict[str, dict], order: list[str]) -> list[dict]:
    out: list[dict] = []
    used: set[str] = set()
    for bid in order:
        b = bubbles.get(bid)
        if b is not None and bid not in used:
            out.append(b)
            used.add(bid)
    rest = [b for bid, b in bubbles.items() if bid not in used]
    if not rest:
        return out
    if out:
        out.extend(rest)
    else:
        out = rest
    keyed = [(_bubble_ts(b), i, b) for i, b in enumerate(out)]
    keyed.sort(key=lambda x: (x[0].timestamp() if x[0] else float("inf"), x[1]))
    return [b for _, _, b in keyed]


def _header_ids(headers) -> list[str]:
    ids: list[str] = []
    if isinstance(headers, list):
        for h in headers:
            if isinstance(h, dict) and isinstance(h.get("bubbleId"), str):
                ids.append(h["bubbleId"])
    return ids


def _ide_sessions(workspaces: dict[str, str], lines: dict[str, int]) -> Iterator[Session]:
    composers: dict[str, dict] = {}
    headers: dict[str, dict] = {}
    conv_headers: dict[str, list[str]] = {}
    bubbles: dict[str, dict[str, dict]] = defaultdict(dict)
    ws_of: dict[str, str] = {}

    conn = open_sqlite(_GLOBAL_DB)
    if conn is not None:
        try:
            _read_global(conn, composers, headers, conv_headers, bubbles)
        finally:
            conn.close()

    legacy: list[Session] = []
    for db in safe_files(_WS_ROOT, "*/state.vscdb"):
        ws_id = db.parent.name
        wconn = open_sqlite(db)
        if wconn is None:
            continue
        try:
            legacy.extend(_read_workspace(wconn, ws_id, workspaces.get(ws_id, ""), composers, ws_of, bubbles))
        finally:
            wconn.close()

    ids = set(composers) | set(headers) | set(bubbles)
    for cid in ids:
        try:
            sess = _build_ide_session(cid, composers.get(cid) or {}, headers.get(cid) or {},
                                      conv_headers.get(cid), bubbles.get(cid) or {}, workspaces, ws_of, lines)
        except (TypeError, ValueError, AttributeError, KeyError):
            continue
        if sess is not None and sess.events:
            yield sess
    for sess in legacy:
        if sess.events:
            yield sess


def _read_global(conn, composers, headers, conv_headers, bubbles) -> None:
    try:
        for key, value in conn.execute("SELECT key, value FROM cursorDiskKV WHERE key LIKE 'composerData:%'"):
            d = _loads(value)
            if isinstance(d, dict):
                composers[key.split(":", 1)[1]] = d
    except sqlite3.Error:
        pass
    try:
        pages: dict[str, list[tuple[str, list[str]]]] = defaultdict(list)
        for key, value in conn.execute("SELECT key, value FROM cursorDiskKV WHERE key LIKE 'composerConvHeaders:%'"):
            rest = key.split(":", 1)[1]
            cid, _, page = rest.rpartition(":")
            if not cid or not page.isdigit():
                cid, page = rest, "0"
            ids = _header_ids(_loads(value))
            if ids:
                pages[cid].append((page.zfill(12), ids))
        for cid, plist in pages.items():
            plist.sort()
            conv_headers[cid] = [bid for _, ids in plist for bid in ids]
    except sqlite3.Error:
        pass
    try:
        for key, value in conn.execute("SELECT key, value FROM cursorDiskKV WHERE key LIKE 'bubbleId:%'"):
            parts = key.split(":", 2)
            if len(parts) < 3:
                continue
            d = _loads(value)
            if isinstance(d, dict):
                bubbles[parts[1]][parts[2]] = d
    except sqlite3.Error:
        pass
    try:
        for row in conn.execute(
            "SELECT composerId, workspaceId, createdAt, lastUpdatedAt, isSubagent, value FROM composerHeaders"
        ):
            h = _loads(row[5])
            h = h if isinstance(h, dict) else {}
            h["_workspaceId"] = row[1]
            h["_createdAt"] = row[2]
            h["_isSubagent"] = row[4]
            headers[row[0]] = h
    except sqlite3.Error:
        pass


def _read_workspace(conn, ws_id: str, folder: str, composers, ws_of, bubbles) -> list[Session]:
    out: list[Session] = []
    try:
        row = conn.execute("SELECT value FROM ItemTable WHERE key = 'composer.composerData'").fetchone()
    except sqlite3.Error:
        row = None
    d = _loads(row[0]) if row else None
    if isinstance(d, dict):
        for c in d.get("allComposers") or []:
            if not isinstance(c, dict) or not isinstance(c.get("composerId"), str):
                continue
            cid = c["composerId"]
            ws_of.setdefault(cid, ws_id)
            base = composers.setdefault(cid, {})
            for k, v in c.items():
                base.setdefault(k, v)
            conv = c.get("conversation")
            if isinstance(conv, list):
                for i, b in enumerate(conv):
                    if isinstance(b, dict):
                        bid = b.get("bubbleId") if isinstance(b.get("bubbleId"), str) else f"ws{i}"
                        bubbles[cid].setdefault(bid, b)
    try:
        row = conn.execute("SELECT value FROM ItemTable WHERE key = 'aiService.generations'").fetchone()
    except sqlite3.Error:
        row = None
    gens = _loads(row[0]) if row else None
    if isinstance(gens, list):
        sess = Session(harness=NAME, session_id=f"cursor-inline-{ws_id}", project=folder, title="Cursor inline edits")
        for g in gens:
            if not isinstance(g, dict) or g.get("type") in (None, "composer", "chat"):
                continue
            ts = parse_ts(g.get("unixMs"))
            if ts is None:
                continue
            sess.events.append(Event(ts=ts, role="user"))
            if isinstance(g.get("textDescription"), str) and g["textDescription"].strip():
                sess.user_texts.append(clip(g["textDescription"]))
        if sess.events:
            sess.events.sort(key=lambda e: e.ts)
            out.append(sess)
    return out


def _build_ide_session(cid, cd, hd, conv_order, bmap, workspaces, ws_of, lines) -> Session | None:
    order = conv_order or _header_ids(cd.get("fullConversationHeadersOnly"))
    if not bmap and isinstance(cd.get("conversation"), list):
        for i, b in enumerate(cd["conversation"]):
            if isinstance(b, dict):
                bmap[b.get("bubbleId") if isinstance(b.get("bubbleId"), str) else f"c{i}"] = b
    blist = _ordered(bmap, order)
    events, texts = _events_from_bubbles(blist, _composer_model(cd))
    events.sort(key=lambda e: e.ts)

    ws_id = ""
    wi = cd.get("workspaceIdentifier") or hd.get("workspaceIdentifier")
    project = ""
    if isinstance(wi, dict):
        ws_id = wi.get("id") if isinstance(wi.get("id"), str) else ""
        project = _uri_path(wi.get("uri"))
    ws_id = ws_id or hd.get("_workspaceId") or ws_of.get(cid, "")
    if not project and ws_id:
        project = workspaces.get(ws_id, "")
        if not project and ws_id not in ("empty-window",) and (_DOT / "projects" / ws_id).is_dir():
            project = ws_id

    sub = bool(hd.get("_isSubagent")) or isinstance(cd.get("subagentInfo"), dict) or cid.startswith("task-")
    title = cd.get("name") if isinstance(cd.get("name"), str) and cd.get("name").strip() else ""
    sess = Session(
        harness=NAME,
        session_id=cid,
        events=events,
        title=clip(title or (texts[0] if texts else "")),
        project=project,
        user_texts=texts,
        is_subagent=sub,
        lines_added=_int(cd.get("totalLinesAdded") or hd.get("totalLinesAdded")),
        lines_removed=_int(cd.get("totalLinesRemoved") or hd.get("totalLinesRemoved")),
    )
    if not sess.lines_added:
        sess.lines_added = lines.get(cid, 0)
    return sess


def _cli_meta(conn) -> dict:
    meta: dict = {}
    try:
        rows = conn.execute("SELECT key, value FROM meta").fetchall()
    except sqlite3.Error:
        return meta
    for _key, value in rows:
        d = None
        if isinstance(value, str):
            try:
                d = json.loads(bytes.fromhex(value).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                d = _loads(value)
        else:
            d = _loads(value)
        if isinstance(d, dict):
            meta.update(d)
    return meta


def _content_text(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    if isinstance(content, list):
        for p in content:
            if isinstance(p, dict) and p.get("type") == "text" and isinstance(p.get("text"), str):
                parts.append(p["text"])
    return "\n".join(parts)


def _cli_sessions() -> Iterator[Session]:
    stores = list(safe_files(_DOT / "chats", "*/*/store.db")) + list(safe_files(_DOT / "acp-sessions", "*/store.db"))
    for db in stores:
        conn = open_sqlite(db)
        if conn is None:
            continue
        try:
            sess = _cli_session(conn, db)
        except (sqlite3.Error, TypeError, ValueError, AttributeError):
            sess = None
        finally:
            conn.close()
        if sess is not None and sess.events:
            yield sess


def _cli_session(conn, db: Path) -> Session | None:
    meta = _cli_meta(conn)
    ts = parse_ts(meta.get("createdAt"))
    if ts is None:
        return None
    model = meta.get("lastUsedModel") if isinstance(meta.get("lastUsedModel"), str) else ""
    sid = meta.get("agentId") if isinstance(meta.get("agentId"), str) else db.parent.name
    sess = Session(harness=NAME, session_id=sid, project="")
    for (data,) in conn.execute("SELECT data FROM blobs"):
        raw = bytes(data) if isinstance(data, (bytes, memoryview)) else (data.encode() if isinstance(data, str) else b"")
        if not raw.startswith(b"{"):
            continue
        d = _loads(raw)
        if not isinstance(d, dict):
            continue
        role = d.get("role")
        content = d.get("content")
        po = (d.get("providerOptions") or {}).get("cursor") if isinstance(d.get("providerOptions"), dict) else None
        if role == "user":
            if isinstance(po, dict) and po.get("isSummary"):
                continue
            text = _content_text(content)
            m = _USER_QUERY.search(text)
            if m:
                text = m.group(1)
            elif text.lstrip().startswith("<"):
                continue
            sess.events.append(Event(ts=ts, role="user"))
            if text.strip():
                sess.user_texts.append(clip(text))
        elif role == "assistant":
            sess.events.append(Event(ts=ts, role="assistant", model=model))
            if isinstance(content, list):
                for p in content:
                    if isinstance(p, dict) and p.get("type") == "tool-call":
                        sess.events.append(Event(ts=ts, role="tool", tool=str(p.get("toolName") or "unknown")))
    name = meta.get("name") if isinstance(meta.get("name"), str) else ""
    sess.title = clip(name or (sess.user_texts[0] if sess.user_texts else ""))
    return sess
