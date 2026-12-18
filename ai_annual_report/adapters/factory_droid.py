"""Factory Droid CLI: ~/.factory/sessions/<project>/<uuid>.jsonl with session totals in <uuid>.settings.json."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files

NAME = "factory-droid"
LABEL = "Factory Droid"
PATHS = ["~/.factory/sessions/<project>/<uuid>.jsonl", "~/.factory/sessions/<project>/<uuid>.settings.json"]

ROOT = HOME / ".factory" / "sessions"


def _files() -> list[Path]:
    return [p for p in safe_files(ROOT, "**/*.jsonl")]


def detect() -> bool:
    return bool(_files())


def _settings(path: Path) -> dict:
    data = read_json(path.with_name(path.stem + ".settings.json"))
    return data if isinstance(data, dict) else {}


def _num(d: dict, key: str) -> int:
    v = d.get(key)
    return int(v) if isinstance(v, (int, float)) and v > 0 else 0


def _user_text(msg: dict) -> str:
    if msg.get("visibility") == "llm_only" or msg.get("hookEventName"):
        return ""
    content = msg.get("content")
    if isinstance(content, str):
        return "" if content.lstrip().startswith("<system-reminder>") else content
    if not isinstance(content, list):
        return ""
    texts = []
    for part in content:
        if not isinstance(part, dict):
            continue
        if part.get("type") == "tool_result":
            return ""
        if part.get("type") == "text" and isinstance(part.get("text"), str):
            t = part["text"]
            if t.lstrip().startswith("<system-reminder>"):
                continue
            texts.append(t)
    return "\n".join(texts)


def _parse(path: Path, settings: dict, children: set[str]) -> Session | None:
    sess = Session(harness=NAME, session_id=path.stem, project=path.parent.name)
    title = ""
    assistants: list[Event] = []
    last_ts = None
    default_model = settings.get("model") if isinstance(settings.get("model"), str) else ""
    for rec in read_jsonl(path):
        rtype = rec.get("type")
        if rtype == "session_start":
            if isinstance(rec.get("id"), str):
                sess.session_id = rec["id"]
            if isinstance(rec.get("cwd"), str):
                sess.project = rec["cwd"]
            if isinstance(rec.get("title"), str):
                title = rec["title"]
            continue
        if rtype != "message" or not isinstance(rec.get("message"), dict):
            continue
        ts = parse_ts(rec.get("timestamp"))
        if ts is None:
            continue
        last_ts = ts
        msg = rec["message"]
        role = msg.get("role")
        if role == "user":
            text = _user_text(msg)
            if text.strip():
                sess.events.append(Event(ts=ts, role="user"))
                sess.user_texts.append(clip(text))
        elif role == "assistant":
            model = msg.get("modelId") if isinstance(msg.get("modelId"), str) else default_model
            ev = Event(ts=ts, role="assistant", model=model)
            assistants.append(ev)
            sess.events.append(ev)
            for part in msg.get("content") or []:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    sess.events.append(Event(ts=ts, role="tool", model=model, tool=str(part.get("name") or "")))
    usage = settings.get("tokenUsage") if isinstance(settings.get("tokenUsage"), dict) else {}
    totals = [_num(usage, "inputTokens"), _num(usage, "outputTokens"), _num(usage, "cacheReadTokens"),
              _num(usage, "cacheCreationTokens"), _num(usage, "thinkingTokens")]
    if any(totals):
        if not assistants and last_ts is not None:
            ev = Event(ts=last_ts, role="assistant", model=default_model)
            assistants.append(ev)
            sess.events.append(ev)
        if assistants:
            k = len(assistants)
            shares = []
            for total in totals:
                base, rem = divmod(total, k)
                shares.append([base + (1 if i < rem else 0) for i in range(k)])
            for i, ev in enumerate(assistants):
                ev.input_tokens = shares[0][i]
                ev.output_tokens = shares[1][i]
                ev.cache_read_tokens = shares[2][i]
                ev.cache_write_tokens = shares[3][i]
                ev.reasoning_tokens = shares[4][i]
    sess.is_subagent = sess.session_id in children
    sess.title = clip(title) or (sess.user_texts[0] if sess.user_texts else "")
    return sess if sess.events else None


def collect() -> Iterator[Session]:
    files = _files()
    settings = {p: _settings(p) for p in files}
    children: set[str] = set()
    for s in settings.values():
        kids = s.get("childInclusiveTokenUsageBySessionId")
        if isinstance(kids, dict):
            children.update(k for k in kids if isinstance(k, str))
    for path in files:
        try:
            s = _parse(path, settings[path], children)
        except Exception:
            continue
        if s:
            yield s
