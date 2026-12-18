"""Moonshot Kimi CLI / Kimi Code: per-session wire.jsonl event logs under ~/.kimi/sessions."""

from __future__ import annotations

import hashlib
import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of

NAME = "kimi-cli"
LABEL = "Kimi CLI"
PATHS = [
    "~/.kimi/sessions/<md5(workdir)>/<session>/wire.jsonl",
    "~/.kimi-code/sessions/**/agents/<agent>/wire.jsonl",
    "~/Library/Application Support/kimi-desktop/daimon-share/daimon/runtime/kimi-code/home/sessions",
]


def _share_dir() -> Path:
    env = os.environ.get("KIMI_SHARE_DIR")
    return Path(env).expanduser() if env else HOME / ".kimi"


def _roots() -> list[Path]:
    return [
        _share_dir() / "sessions",
        HOME / ".kimi-code" / "sessions",
        APP_SUPPORT / "kimi-desktop" / "daimon-share" / "daimon" / "runtime" / "kimi-code" / "home" / "sessions",
    ]


def _wire_files() -> list[Path]:
    out = []
    for root in _roots():
        out.extend(safe_files(root, "**/wire.jsonl"))
    return out


def detect() -> bool:
    return bool(_wire_files())


def _workdir_map() -> dict[str, str]:
    data = read_json(_share_dir() / "kimi.json")
    out: dict[str, str] = {}
    if isinstance(data, dict):
        for wd in data.get("work_dirs") or []:
            if not isinstance(wd, dict) or not isinstance(wd.get("path"), str):
                continue
            digest = hashlib.md5(wd["path"].encode("utf-8")).hexdigest()
            kaos = wd.get("kaos")
            out[digest] = wd["path"]
            if isinstance(kaos, str) and kaos:
                out[f"{kaos}_{digest}"] = wd["path"]
    return out


def _layout(path: Path) -> tuple[Path, str, str, bool]:
    parts = path.parts
    if "agents" in parts:
        i = len(parts) - 1 - parts[::-1].index("agents")
        session_dir = Path(*parts[:i])
        agent = parts[i + 1] if i + 1 < len(parts) else ""
        workdir_key = session_dir.parent.name
        return session_dir, session_dir.name + (f":{agent}" if agent not in ("", "main") else ""), workdir_key, agent not in ("", "main")
    if "subagents" in parts:
        i = len(parts) - 1 - parts[::-1].index("subagents")
        session_dir = Path(*parts[:i])
        sub = parts[i + 1] if i + 1 < len(parts) else ""
        return session_dir, f"{session_dir.name}:{sub}", session_dir.parent.name, True
    session_dir = path.parent
    return session_dir, session_dir.name, session_dir.parent.name, False


def _usage(u: dict) -> tuple[int, int, int, int]:
    def n(*keys):
        for k in keys:
            v = u.get(k)
            if isinstance(v, (int, float)):
                return max(int(v), 0)
        return 0

    return (n("input_other", "inputOther"), n("output"), n("input_cache_read", "inputCacheRead"),
            n("input_cache_creation", "inputCacheCreation"))


def _parse(path: Path, workdirs: dict[str, str]) -> Session | None:
    session_dir, sid, wd_key, is_sub = _layout(path)
    sess = Session(harness=NAME, session_id=sid, is_subagent=is_sub)
    sess.project = workdirs.get(wd_key, wd_key)
    by_msg: dict[str, Event] = {}
    model = ""
    for rec in read_jsonl(path):
        env = rec.get("message")
        if isinstance(env, dict):
            mtype = env.get("type")
            payload = env.get("payload") if isinstance(env.get("payload"), dict) else {}
            ts = parse_ts(rec.get("timestamp"))
            if ts is None:
                continue
            if mtype in ("TurnBegin", "SteerInput"):
                text = text_of(payload.get("user_input"))
                if text.strip():
                    sess.events.append(Event(ts=ts, role="user"))
                    sess.user_texts.append(clip(text))
            elif mtype == "ToolCall":
                fn = payload.get("function") if isinstance(payload.get("function"), dict) else {}
                sess.events.append(Event(ts=ts, role="tool", tool=str(fn.get("name") or payload.get("name") or "")))
            elif mtype == "StatusUpdate":
                usage = payload.get("token_usage")
                if not isinstance(usage, dict):
                    continue
                inp, out, cr, cw = _usage(usage)
                if not (inp or out or cr or cw):
                    continue
                ev = Event(ts=ts, role="assistant", model=model, input_tokens=inp, output_tokens=out,
                           cache_read_tokens=cr, cache_write_tokens=cw)
                mid = payload.get("message_id")
                if isinstance(mid, str) and mid:
                    if mid in by_msg:
                        old = by_msg[mid]
                        old.input_tokens, old.output_tokens = inp, out
                        old.cache_read_tokens, old.cache_write_tokens = cr, cw
                        continue
                    by_msg[mid] = ev
                sess.events.append(ev)
            continue
        ltype = rec.get("type")
        ts = parse_ts(rec.get("time") or rec.get("timestamp"))
        if ltype == "llm.request":
            if isinstance(rec.get("model"), str):
                model = rec["model"].removeprefix("kimi-code/")
            continue
        if ts is None:
            continue
        if ltype == "usage.record" and rec.get("usageScope") in (None, "turn") and isinstance(rec.get("usage"), dict):
            inp, out, cr, cw = _usage(rec["usage"])
            if inp or out or cr or cw:
                m = rec.get("model") if isinstance(rec.get("model"), str) else model
                sess.events.append(Event(ts=ts, role="assistant", model=m.removeprefix("kimi-code/"),
                                         input_tokens=inp, output_tokens=out, cache_read_tokens=cr,
                                         cache_write_tokens=cw))
        elif ltype in ("user.message", "user.input", "agent.turn.started"):
            text = text_of(rec.get("input") or rec.get("content") or rec.get("text") or rec.get("user_input"))
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif ltype in ("tool.call", "tool.started") and isinstance(rec.get("name") or rec.get("toolName"), str):
            sess.events.append(Event(ts=ts, role="tool", tool=rec.get("name") or rec.get("toolName")))
    state = read_json(session_dir / "state.json")
    custom = state.get("custom_title") if isinstance(state, dict) else None
    if not custom:
        legacy = read_json(session_dir / "metadata.json")
        if isinstance(legacy, dict) and legacy.get("title") not in (None, "", "Untitled"):
            custom = legacy.get("title")
    sess.title = clip(custom) if isinstance(custom, str) and custom else (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    workdirs = _workdir_map()
    for path in _wire_files():
        try:
            s = _parse(path, workdirs)
        except Exception:
            continue
        if s:
            yield s
