"""Google Antigravity adapter: reads brain transcripts, per-conversation step databases and summary indexes."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

from ..model import Event, Session
from ..util import HOME, clip, open_sqlite, parse_ts, read_jsonl, safe_files

NAME = "antigravity"
LABEL = "Antigravity"
PATHS = [
    "~/.gemini/antigravity/brain/<id>/.system_generated/logs/transcript_full.jsonl",
    "~/.gemini/antigravity/conversations/<id>.db",
    "~/.gemini/antigravity/conversation_summaries.db",
    "~/.gemini/antigravity-cli",
]

ROOTS = [HOME / ".gemini" / "antigravity", HOME / ".gemini" / "antigravity-cli"]
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
_REQ = re.compile(r"<USER_REQUEST>(.*?)</USER_REQUEST>", re.S)
STEP_USER_INPUT = 14
STEP_PLANNER = 15


def _varint(b: bytes, i: int) -> tuple[int, int]:
    r = 0
    s = 0
    while True:
        x = b[i]
        i += 1
        r |= (x & 0x7F) << s
        s += 7
        if x < 0x80:
            return r, i
        if s > 70:
            raise ValueError("varint")


def _pb(b: bytes | None) -> list[tuple[int, int, object]]:
    """Decode one protobuf message level into (field, wiretype, value) triples."""
    if not b:
        return []
    out = []
    i = 0
    n = len(b)
    while i < n:
        key, i = _varint(b, i)
        f, t = key >> 3, key & 7
        if f == 0:
            raise ValueError("field")
        if t == 0:
            v, i = _varint(b, i)
        elif t == 1:
            v = b[i:i + 8]
            i += 8
        elif t == 5:
            v = b[i:i + 4]
            i += 4
        elif t == 2:
            ln, i = _varint(b, i)
            v = b[i:i + ln]
            i += ln
        else:
            raise ValueError("wiretype")
        if i > n:
            raise ValueError("truncated")
        out.append((f, t, v))
    return out


def _first(b, field: int, wt: int):
    try:
        for f, t, v in _pb(b):
            if f == field and t == wt:
                return v
    except (ValueError, IndexError):
        return None
    return None


def _ints(b) -> dict[int, int]:
    try:
        return {f: v for f, t, v in _pb(b) if t == 0}
    except (ValueError, IndexError):
        return {}


def _pb_ts(b) -> datetime | None:
    vals = _ints(b)
    sec = vals.get(1)
    if not sec or sec < 1_000_000_000:
        return None
    try:
        return datetime.fromtimestamp(sec + vals.get(2, 0) / 1e9, timezone.utc).astimezone()
    except (OverflowError, OSError, ValueError):
        return None


def _str(b) -> str:
    if isinstance(b, (bytes, bytearray)):
        try:
            return bytes(b).decode("utf-8")
        except UnicodeDecodeError:
            return ""
    return ""


def detect() -> bool:
    """Return True when any Antigravity conversation data exists."""
    for root in ROOTS:
        for pattern in ("conversations/*.db", "conversations/*.pb", "brain/*/.system_generated/logs/transcript*.jsonl"):
            for _ in safe_files(root, pattern):
                return True
        if (root / "conversation_summaries.db").is_file():
            return True
    return False


def _summaries(root: Path) -> dict[str, dict]:
    conn = open_sqlite(root / "conversation_summaries.db")
    if conn is None:
        return {}
    out: dict[str, dict] = {}
    try:
        for row in conn.execute("SELECT * FROM conversation_summaries"):
            d = dict(row)
            cid = str(d.get("conversation_id") or "")
            if cid:
                out[cid] = d
    except Exception:
        pass
    finally:
        conn.close()
    return out


def _project(summary: dict) -> str:
    raw = summary.get("workspace_uris") or ""
    uris: list[str] = []
    if isinstance(raw, str) and raw.strip():
        try:
            val = json.loads(raw)
            if isinstance(val, list):
                uris = [u for u in val if isinstance(u, str)]
            elif isinstance(val, str):
                uris = [val]
        except ValueError:
            uris = [u for u in re.split(r"[\s,;]+", raw) if u]
    for u in uris:
        if u.startswith("file://"):
            return unquote(urlparse(u).path)
        if u:
            return u
    pid = str(summary.get("project_id") or "")
    return "" if pid in ("", "outside-of-project") else pid


def _user_request(content) -> str:
    if not isinstance(content, str):
        return ""
    parts = _REQ.findall(content)
    if parts:
        return "\n".join(p.strip() for p in parts)
    return content


def _step_db(path: Path) -> tuple[dict[int, dict], dict[int, str]]:
    """Return per-step decoded metadata and a model-enum to model-name map from a conversation db."""
    steps: dict[int, dict] = {}
    models: dict[int, str] = {}
    conn = open_sqlite(path)
    if conn is None:
        return steps, models
    try:
        for idx, data in conn.execute("SELECT idx, data FROM gen_metadata"):
            try:
                inner = _first(data, 1, 2)
                name = _str(_first(inner, 19, 2))
                enum = _ints(_first(inner, 4, 2)).get(1)
                if name and enum:
                    models.setdefault(enum, name)
            except Exception:
                continue
        for idx, stype, meta in conn.execute("SELECT idx, step_type, metadata FROM steps ORDER BY idx"):
            try:
                rec: dict = {"type": stype, "ts": _pb_ts(_first(meta, 1, 2))}
                usage = _first(meta, 9, 2)
                if usage is not None:
                    rec["usage"] = _ints(usage)
                    rec["msg_id"] = _str(_first(usage, 7, 2))
                call = _first(meta, 4, 2)
                if call is not None:
                    rec["tool"] = _str(_first(call, 2, 2))
                rec["model_enum"] = _ints(meta).get(11)
                steps[int(idx)] = rec
            except Exception:
                continue
    except Exception:
        pass
    finally:
        conn.close()
    return steps, models


def _assistant_from_usage(ts: datetime, u: dict[int, int], model: str) -> Event:
    output = u.get(3, 0)
    thinking = u.get(9, 0)
    return Event(
        ts=ts,
        role="assistant",
        model=model,
        input_tokens=u.get(2, 0),
        output_tokens=max(output - thinking, 0),
        cache_read_tokens=u.get(5, 0),
        cache_write_tokens=u.get(4, 0),
        reasoning_tokens=thinking,
    )


def _from_transcript(path: Path, sess: Session, steps: dict[int, dict]) -> bool:
    seen: set = set()
    for row in read_jsonl(path):
        key = row.get("step_index")
        if key is not None:
            if key in seen:
                continue
            seen.add(key)
        ts = parse_ts(row.get("created_at"))
        if ts is None:
            continue
        rtype = row.get("type")
        if rtype == "USER_INPUT" and str(row.get("source", "")).startswith("USER"):
            sess.events.append(Event(ts=ts, role="user"))
            c = clip(_user_request(row.get("content")))
            if c:
                sess.user_texts.append(c)
            continue
        if any(k in row for k in ("input_tokens", "output_tokens", "cache_read_tokens")) or rtype == "PLANNER_RESPONSE":
            model = str(row.get("model") or "")
            u = steps.get(key, {}).get("usage") if isinstance(key, int) else None
            if u:
                ev = _assistant_from_usage(ts, u, model)
            else:
                ev = Event(
                    ts=ts,
                    role="assistant",
                    model=model,
                    input_tokens=int(row.get("input_tokens") or 0),
                    output_tokens=int(row.get("output_tokens") or 0),
                    cache_read_tokens=int(row.get("cache_read_tokens") or 0),
                )
            sess.events.append(ev)
            calls = row.get("tool_calls")
            if isinstance(calls, list):
                for call in calls:
                    if isinstance(call, dict):
                        sess.events.append(Event(ts=ts, role="tool", tool=str(call.get("name") or "unknown")))
    return bool(sess.events)


def _from_steps(steps: dict[int, dict], models: dict[int, str], sess: Session) -> bool:
    seen_msg: set[str] = set()
    for idx in sorted(steps):
        rec = steps[idx]
        ts = rec.get("ts")
        if ts is None:
            continue
        if rec.get("type") == STEP_USER_INPUT:
            sess.events.append(Event(ts=ts, role="user"))
            continue
        u = rec.get("usage")
        if u:
            mid = rec.get("msg_id") or ""
            if mid and mid in seen_msg:
                continue
            if mid:
                seen_msg.add(mid)
            enum = u.get(1) or rec.get("model_enum")
            model = models.get(enum, f"model-{enum}" if enum else "")
            sess.events.append(_assistant_from_usage(ts, u, model))
        elif rec.get("tool"):
            sess.events.append(Event(ts=ts, role="tool", tool=rec["tool"]))
    return bool(sess.events)


def _fallback_time(cid: str, root: Path, summary: dict) -> datetime | None:
    raw = summary.get("raw_summary")
    if isinstance(raw, (bytes, bytearray)):
        ts = _pb_ts(_first(raw, 7, 2))
        if ts:
            return ts
    for key in ("last_user_input_time", "last_modified_time"):
        ts = parse_ts(summary.get(key))
        if ts:
            return ts
    for p in (root / "brain" / cid, root / "conversations" / f"{cid}.pb"):
        try:
            st = p.stat()
        except OSError:
            continue
        birth = getattr(st, "st_birthtime", None) or st.st_mtime
        return parse_ts(birth)
    return None


def _collect_root(root: Path, emitted: set[str]) -> Iterator[Session]:
    summaries = _summaries(root)
    ids: set[str] = set(summaries)
    for p in safe_files(root / "conversations", "*"):
        if p.suffix in (".db", ".pb") and _UUID.match(p.stem):
            ids.add(p.stem)
    brain = root / "brain"
    if brain.is_dir():
        try:
            ids.update(p.name for p in brain.iterdir() if p.is_dir() and _UUID.match(p.name))
        except OSError:
            pass
    for cid in sorted(ids):
        if cid in emitted:
            continue
        try:
            summary = summaries.get(cid, {})
            sess = Session(
                harness=NAME,
                session_id=cid,
                project=_project(summary),
                is_subagent=bool(summary.get("parent_conversation_id")) or int(summary.get("nesting_depth") or 0) > 0,
            )
            db = root / "conversations" / f"{cid}.db"
            steps, models = _step_db(db) if db.is_file() else ({}, {})
            logs = brain / cid / ".system_generated" / "logs"
            transcript = next((p for p in (logs / "transcript_full.jsonl", logs / "transcript.jsonl") if p.is_file()), None)
            ok = False
            if transcript is not None:
                ok = _from_transcript(transcript, sess, steps)
            if not ok and steps:
                sess.events.clear()
                sess.user_texts.clear()
                ok = _from_steps(steps, models, sess)
            if not ok:
                ts = _fallback_time(cid, root, summary)
                if ts is None:
                    continue
                sess.events = [Event(ts=ts, role="user")]
            sess.events.sort(key=lambda e: e.ts)
            title = summary.get("title")
            sess.title = clip(title) if isinstance(title, str) and title else (sess.user_texts[0] if sess.user_texts else "")
            emitted.add(cid)
            yield sess
        except Exception:
            continue


def collect() -> Iterator[Session]:
    """Yield every Antigravity conversation found in the IDE and CLI data directories."""
    emitted: set[str] = set()
    for root in ROOTS:
        if root.is_dir():
            yield from _collect_root(root, emitted)
