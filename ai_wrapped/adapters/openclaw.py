"""OpenClaw (formerly Clawdbot/Moltbot): pi-style transcripts in per-agent SQLite (2026.8+) or legacy sessions/*.jsonl."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import HOME, clip, safe_files
from ._bits import env_path, loads, sqlite_rows, unique_dirs
from ._fmt_helpers import zstd_decompress
from ._pi_like import parse_records, read_records

NAME = "openclaw"
LABEL = "OpenClaw"
PATHS = [
    "~/.openclaw/agents/<agentId>/agent/openclaw-agent.sqlite (transcript_events)",
    "~/.openclaw/agents/<agentId>/sessions/<sessionId>.jsonl (legacy)",
    "~/.openclaw-<profile>, ~/.clawdbot, ~/.moltbot",
]


def _roots() -> list[Path]:
    cands = [env_path("OPENCLAW_STATE_DIR"), HOME / ".openclaw"]
    prof = os.environ.get("OPENCLAW_PROFILE")
    if prof:
        cands.append(HOME / f".openclaw-{prof}")
    try:
        cands.extend(sorted(HOME.glob(".openclaw-*")))
    except OSError:
        pass
    cands.extend([HOME / ".clawdbot", HOME / ".moltbot", HOME / ".moldbot"])
    return unique_dirs(cands)


def _dbs() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(safe_files(root / "agents", "*/agent/*openclaw-agent.sqlite"))
    return sorted(out)


def _jsonls() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(p for p in safe_files(root / "agents", "*/sessions/*.jsonl") if p.name.count(".") == 1)
    return sorted(out)


def detect() -> bool:
    """Return True when an OpenClaw agent database or legacy transcript exists."""
    return bool(_dbs() or _jsonls())


def _event_json(row: dict):
    obj = loads(row.get("event_json"))
    if obj is None and row.get("event_zstd") is not None:
        raw = zstd_decompress(bytes(row["event_zstd"]))
        obj = loads(raw) if raw else None
    return obj if isinstance(obj, dict) else None


def _from_db(path: Path, seen: set) -> Iterator[Session]:
    data = sqlite_rows(path, {
        "transcript_events": "SELECT * FROM transcript_events ORDER BY session_id, seq",
        "session_windows": "SELECT * FROM session_windows",
    })
    meta = {str(r.get("session_id")): r for r in data["session_windows"]}
    groups: dict[str, list[dict]] = {}
    for row in data["transcript_events"]:
        obj = _event_json(row)
        if obj is not None:
            groups.setdefault(str(row.get("session_id")), []).append(obj)
    for sid, recs in groups.items():
        s = parse_records(NAME, recs, seen, sid)
        if s is None:
            continue
        m = meta.get(sid) or {}
        if not s.title and isinstance(m.get("display_name"), str):
            s.title = clip(m["display_name"])
        if "incognito" in path.name:
            s.project = s.project or "incognito"
        yield s


def collect() -> Iterator[Session]:
    """Yield sessions from agent databases first, then legacy JSONL not already imported."""
    seen: set = set()
    ids: set[str] = set()
    for db in _dbs():
        try:
            for s in _from_db(db, seen):
                ids.add(s.session_id)
                yield s
        except Exception:
            continue
    for path in _jsonls():
        try:
            s = parse_records(NAME, read_records(path), seen, path.stem)
        except Exception:
            continue
        if s and s.session_id not in ids:
            ids.add(s.session_id)
            yield s
