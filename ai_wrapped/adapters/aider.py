"""Aider chat logs (.aider.chat.history.md) found in common project folders."""

from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from ..model import Event, Session
from ..util import clip, is_secret_path
from ._scan import find_named

NAME = "aider"
LABEL = "Aider"
FILE_NAME = ".aider.chat.history.md"
PATHS = ["<project>/.aider.chat.history.md (scanned under ~/Code, ~/Projects, ~/src, ~/dev, ~/work, ... depth <= 3)"]

_START_RE = re.compile(r"^# aider chat started at (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*$")
_MODEL_RE = re.compile(r"^>\s*(?:Main model|Model):\s*(\S+)")
_TOKENS_RE = re.compile(r"^>\s*Tokens:\s*(.+?)\s*$")
_PART_RE = re.compile(r"([\d.,]+)\s*([kKmM]?)\s+(sent|received|cache write|cache hit)")
_COST_RE = re.compile(r"Cost:\s*\$([\d.]+)\s*message")
_PROMPT_COMMANDS = ("/ask ", "/code ", "/architect ", "/chat ", "/context ")


def _files() -> list[Path]:
    return [p for p in find_named(FILE_NAME, max_depth=3) if not is_secret_path(p)]


def detect() -> bool:
    """Return True when at least one Aider chat history file is found."""
    for _ in find_named(FILE_NAME, max_depth=3):
        return True
    return False


def _tok(num: str, suffix: str) -> int:
    try:
        v = float(num.replace(",", ""))
    except ValueError:
        return 0
    if suffix in ("k", "K"):
        v *= 1000
    elif suffix in ("m", "M"):
        v *= 1_000_000
    return int(round(v))


def _local_ts(text: str):
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").astimezone()
    except (ValueError, OverflowError, OSError):
        return None


def _parse(path: Path) -> list[Session]:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return []
    project = str(path.parent)
    sessions: list[Session] = []
    cur: Session | None = None
    ts = None
    model = ""
    user_buf: list[str] = []
    state = {"awaiting": False, "reply": None}

    def flush_user():
        if cur is None or ts is None or not user_buf:
            user_buf.clear()
            return
        state["awaiting"] = False
        state["reply"] = None
        text = "\n".join(user_buf).strip()
        user_buf.clear()
        if not text:
            return
        if text.startswith("/"):
            for prefix in _PROMPT_COMMANDS:
                if text.startswith(prefix):
                    text = text[len(prefix):].strip()
                    break
            else:
                return
        if not text:
            return
        cur.events.append(Event(ts=ts, role="user"))
        state["awaiting"] = True
        c = clip(text)
        if c:
            cur.user_texts.append(c)
            if not cur.title:
                cur.title = c

    for line in lines:
        m = _START_RE.match(line)
        if m:
            flush_user()
            ts = _local_ts(m.group(1))
            model = ""
            cur = Session(harness=NAME, session_id=f"{project}#{m.group(1)}", project=project) if ts else None
            if cur is not None:
                sessions.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("#### "):
            user_buf.append(line[5:].rstrip())
            continue
        if line.strip() == "####":
            continue
        flush_user()
        mm = _MODEL_RE.match(line)
        if mm:
            model = mm.group(1)
            continue
        tm = _TOKENS_RE.match(line)
        if tm:
            body = tm.group(1)
            vals = {"sent": 0, "received": 0, "cache write": 0, "cache hit": 0}
            for num, suf, kind in _PART_RE.findall(body):
                vals[kind] = _tok(num, suf)
            cw, ch = vals["cache write"], vals["cache hit"]
            inp = max(0, vals["sent"] - cw - ch)
            cm = _COST_RE.search(body)
            ev = state["reply"]
            if ev is None:
                ev = Event(ts=ts, role="assistant", model=model)
                cur.events.append(ev)
            state["reply"] = None
            state["awaiting"] = False
            ev.model = ev.model or model
            ev.input_tokens = inp
            ev.output_tokens = vals["received"]
            ev.cache_read_tokens = ch
            ev.cache_write_tokens = cw
            ev.cost_usd = float(cm.group(1)) if cm else None
            continue
        if state["awaiting"] and line.strip() and not line.startswith(">") and not line.startswith("#"):
            ev = Event(ts=ts, role="assistant", model=model)
            cur.events.append(ev)
            state["reply"] = ev
            state["awaiting"] = False
            continue
        cmatch = _COST_RE.search(line)
        if cmatch and line.startswith(">") and cur.events and cur.events[-1].role == "assistant" and cur.events[-1].cost_usd is None:
            try:
                cur.events[-1].cost_usd = float(cmatch.group(1))
            except ValueError:
                pass
    flush_user()
    return [s for s in sessions if s.events]


def collect() -> Iterator[Session]:
    """Yield one session per "aider chat started" block in every history file found."""
    for path in _files():
        try:
            yield from _parse(path)
        except Exception:
            continue
