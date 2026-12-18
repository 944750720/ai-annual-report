"""Mistral Vibe CLI session logs: ~/.vibe/logs/session/session_<ts>_<id>/{meta.json,messages.jsonl}."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._bits import env_path, num, unique_dirs

NAME = "mistral-vibe"
LABEL = "Mistral Vibe"
PATHS = ["~/.vibe/logs/session/session_<YYYYMMDD_HHMMSS>_<id8>/{meta.json,messages.jsonl}"]


def _roots() -> list[Path]:
    home = env_path("VIBE_HOME") or HOME / ".vibe"
    return unique_dirs([env_path("VIBE_SESSION_LOGGING__SAVE_DIR"), home / "logs" / "session"])


def _metas() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(p for p in safe_files(root, "*/meta.json") if (p.parent / "messages.jsonl").is_file())
    return sorted(out)


def detect() -> bool:
    """Return True when any Vibe 2.x session directory exists."""
    return bool(_metas())


def _model(meta: dict) -> str:
    cfg = meta.get("config") if isinstance(meta.get("config"), dict) else {}
    m = cfg.get("active_model")
    if isinstance(m, dict):
        m = m.get("name") or m.get("alias")
    return str(m or "")


def _parse(meta_path: Path) -> Session | None:
    meta = read_json(meta_path)
    if not isinstance(meta, dict):
        return None
    start = parse_ts(meta.get("start_time"))
    if start is None:
        return None
    end = parse_ts(meta.get("end_time")) or start
    msgs = [m for m in read_jsonl(meta_path.parent / "messages.jsonl") if m.get("role") in ("user", "assistant")]
    env = meta.get("environment") if isinstance(meta.get("environment"), dict) else {}
    s = Session(
        harness=NAME,
        session_id=str(meta.get("session_id") or meta_path.parent.name),
        project=str(env.get("working_directory") or ""),
        is_subagent=bool(meta.get("parent_session_id")),
    )
    model = _model(meta)
    n = max(len(msgs) - 1, 1)
    span = end - start
    last_asst: Event | None = None
    for i, m in enumerate(msgs):
        ts = start + span * (i / n)
        if m["role"] == "user":
            text = text_of(m.get("content"))
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        else:
            last_asst = Event(ts=ts, role="assistant", model=model)
            s.events.append(last_asst)
            for call in m.get("tool_calls") or []:
                if isinstance(call, dict):
                    fn = call.get("function") if isinstance(call.get("function"), dict) else {}
                    s.events.append(Event(ts=ts, role="tool", model=model, tool=str(fn.get("name") or call.get("name") or "")))
    stats = meta.get("stats") if isinstance(meta.get("stats"), dict) else {}
    pin, pout = num(stats.get("session_prompt_tokens")), num(stats.get("session_completion_tokens"))
    if pin or pout:
        if last_asst is None:
            last_asst = Event(ts=end, role="assistant", model=model)
            s.events.append(last_asst)
        last_asst.input_tokens, last_asst.output_tokens = pin, pout
    title = meta.get("title")
    s.title = clip(title) if isinstance(title, str) and title.strip() else (s.user_texts[0] if s.user_texts else "")
    return s if s.events else None


def collect() -> Iterator[Session]:
    """Yield sessions; message times are interpolated between start/end and session token totals go on the last reply."""
    for p in _metas():
        try:
            s = _parse(p)
        except Exception:
            continue
        if s:
            yield s
