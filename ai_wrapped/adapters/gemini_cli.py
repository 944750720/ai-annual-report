"""Gemini CLI adapter: reads ~/.gemini/tmp/<project>/chats session files and logs.json."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, is_secret_path, parse_ts, read_json, safe_files, text_of

NAME = "gemini-cli"
LABEL = "Gemini CLI"
PATHS = ["~/.gemini/tmp/<project>/chats/session-*.json[l]", "~/.gemini/tmp/<project>/logs.json"]

ROOT = HOME / ".gemini" / "tmp"


def detect() -> bool:
    """Return True when any Gemini CLI chat or prompt log exists."""
    if not ROOT.is_dir():
        return False
    for pattern in ("*/chats/*.json", "*/chats/*.jsonl", "*/chats/*/*.jsonl", "*/logs.json"):
        for _ in safe_files(ROOT, pattern):
            return True
    return False


def _int(v) -> int:
    try:
        return max(int(v or 0), 0)
    except (TypeError, ValueError):
        return 0


def _apply_patch(order: list[str], msgs: dict[str, dict], patch: dict) -> None:
    items = []
    if isinstance(patch.get("id"), str):
        items.append(patch)
    if isinstance(patch.get("updates"), list):
        items.extend(u for u in patch["updates"] if isinstance(u, dict))
    for upd in items:
        mid = upd.get("id")
        if isinstance(mid, str) and mid in msgs:
            msgs[mid] = {**msgs[mid], **{k: v for k, v in upd.items() if k != "id"}}
    remove = patch.get("removeIds")
    if isinstance(remove, list):
        gone = set(r for r in remove if isinstance(r, str))
        order[:] = [m for m in order if m not in gone]
        for r in gone:
            msgs.pop(r, None)
    ordering = patch.get("orderIds")
    if isinstance(ordering, list):
        order[:] = [m for m in ordering if isinstance(m, str) and m in msgs]


def _load_jsonl(path: Path) -> tuple[dict, list[dict]]:
    meta: dict = {}
    order: list[str] = []
    msgs: dict[str, dict] = {}

    def put_messages(arr) -> None:
        order.clear()
        msgs.clear()
        for m in arr:
            if isinstance(m, dict) and isinstance(m.get("id"), str):
                if m["id"] not in msgs:
                    order.append(m["id"])
                msgs[m["id"]] = m

    try:
        fh = open(path, "r", encoding="utf-8", errors="replace")
    except OSError:
        return meta, []
    with fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if not isinstance(rec, dict):
                continue
            if "$rewindTo" in rec:
                target = rec.get("$rewindTo")
                if target in order:
                    cut = order.index(target)
                    for mid in order[cut:]:
                        msgs.pop(mid, None)
                    del order[cut:]
            elif isinstance(rec.get("$patch"), dict):
                _apply_patch(order, msgs, rec["$patch"])
            elif isinstance(rec.get("id"), str) and "type" in rec:
                if rec["id"] not in msgs:
                    order.append(rec["id"])
                msgs[rec["id"]] = rec
            elif isinstance(rec.get("$set"), dict):
                s = rec["$set"]
                if isinstance(s.get("messages"), list):
                    put_messages(s["messages"])
                meta.update({k: v for k, v in s.items() if k != "messages"})
            elif isinstance(rec.get("sessionId"), str):
                if isinstance(rec.get("messages"), list):
                    put_messages(rec["messages"])
                meta.update({k: v for k, v in rec.items() if k != "messages"})
    return meta, [msgs[m] for m in order if m in msgs]


def _load(path: Path) -> tuple[dict, list[dict]]:
    if path.suffix == ".jsonl":
        return _load_jsonl(path)
    data = read_json(path)
    if not isinstance(data, dict):
        return {}, []
    msgs = data.get("messages")
    meta = {k: v for k, v in data.items() if k != "messages"}
    return meta, [m for m in msgs if isinstance(m, dict)] if isinstance(msgs, list) else []


def _project_of(project_dir: Path, meta: dict) -> str:
    dirs = meta.get("directories")
    if isinstance(dirs, list):
        for d in dirs:
            if isinstance(d, str) and d:
                return d
    marker = project_dir / ".project_root"
    if marker.is_file() and not is_secret_path(marker):
        try:
            text = marker.read_text(encoding="utf-8", errors="replace").strip()
            if text:
                return text
        except OSError:
            pass
    return str(meta.get("projectHash") or project_dir.name)


def _user_text(msg: dict) -> str:
    disp = msg.get("displayContent")
    text = text_of(disp) if disp else ""
    return text or text_of(msg.get("content"))


def _session_from_file(path: Path, project_dir: Path, is_sub: bool) -> Session | None:
    meta, messages = _load(path)
    if not messages and not meta:
        return None
    sid = str(meta.get("sessionId") or path.stem)
    sess = Session(
        harness=NAME,
        session_id=sid,
        project=_project_of(project_dir, meta),
        is_subagent=is_sub or meta.get("kind") == "subagent",
    )
    seen_tool: set[str] = set()
    for msg in messages:
        ts = parse_ts(msg.get("timestamp"))
        mtype = msg.get("type")
        if mtype == "user":
            text = _user_text(msg)
            if text.strip().startswith("/") and len(text.strip().split()) == 1:
                continue
            if ts is None:
                continue
            sess.events.append(Event(ts=ts, role="user"))
            c = clip(text)
            if c:
                sess.user_texts.append(c)
        elif mtype == "gemini":
            tok = msg.get("tokens") if isinstance(msg.get("tokens"), dict) else {}
            cached = _int(tok.get("cached"))
            prompt = _int(tok.get("input")) + _int(tok.get("tool"))
            if ts is not None:
                sess.events.append(
                    Event(
                        ts=ts,
                        role="assistant",
                        model=str(msg.get("model") or ""),
                        input_tokens=max(prompt - cached, 0),
                        output_tokens=_int(tok.get("output")),
                        cache_read_tokens=cached,
                        reasoning_tokens=_int(tok.get("thoughts")),
                    )
                )
            calls = msg.get("toolCalls")
            if isinstance(calls, list):
                for call in calls:
                    if not isinstance(call, dict):
                        continue
                    cid = str(call.get("id") or "")
                    if cid and cid in seen_tool:
                        continue
                    if cid:
                        seen_tool.add(cid)
                    cts = parse_ts(call.get("timestamp")) or ts
                    if cts is None:
                        continue
                    sess.events.append(Event(ts=cts, role="tool", tool=str(call.get("name") or "unknown")))
    summary = meta.get("summary")
    sess.title = clip(summary) if isinstance(summary, str) and summary else (sess.user_texts[0] if sess.user_texts else "")
    if not sess.events:
        return None
    sess.events.sort(key=lambda e: e.ts)
    return sess


def _sessions_from_logs(path: Path, known: set[str], project: str) -> Iterator[Session]:
    data = read_json(path)
    if not isinstance(data, list):
        return
    grouped: dict[str, Session] = {}
    for row in data:
        if not isinstance(row, dict) or row.get("type") != "user":
            continue
        sid = str(row.get("sessionId") or "")
        if not sid or sid in known:
            continue
        ts = parse_ts(row.get("timestamp"))
        if ts is None:
            continue
        sess = grouped.setdefault(sid, Session(harness=NAME, session_id=sid, project=project))
        sess.events.append(Event(ts=ts, role="user"))
        c = clip(row.get("message"))
        if c:
            sess.user_texts.append(c)
    for sess in grouped.values():
        sess.events.sort(key=lambda e: e.ts)
        sess.title = sess.user_texts[0] if sess.user_texts else ""
        yield sess


def collect() -> Iterator[Session]:
    """Yield every Gemini CLI session found under ~/.gemini/tmp."""
    if not ROOT.is_dir():
        return
    try:
        project_dirs = [p for p in ROOT.iterdir() if p.is_dir()]
    except OSError:
        return
    emitted: set[str] = set()
    for pdir in project_dirs:
        chats = pdir / "chats"
        files: list[tuple[Path, bool]] = []
        for pattern in ("session-*.json", "session-*.jsonl"):
            files.extend((p, False) for p in safe_files(chats, pattern))
        files.extend((p, True) for p in safe_files(chats, "*/*.jsonl"))
        by_stem: dict[str, tuple[Path, bool]] = {}
        for p, sub in files:
            key = str(p.with_suffix(""))
            if key not in by_stem or p.suffix == ".jsonl":
                by_stem[key] = (p, sub)
        project = ""
        for p, sub in by_stem.values():
            try:
                sess = _session_from_file(p, pdir, sub)
            except Exception:
                continue
            if sess is None or sess.session_id in emitted:
                continue
            emitted.add(sess.session_id)
            project = project or sess.project
            yield sess
        logs = pdir / "logs.json"
        if logs.is_file():
            try:
                for sess in list(_sessions_from_logs(logs, emitted, project or _project_of(pdir, {}))):
                    emitted.add(sess.session_id)
                    yield sess
            except Exception:
                continue
