"""DeepSeek-Reasonix: OpenAI-style message JSONL sessions plus per-request token stats under ~/.reasonix."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

from ..model import Event, Session
from ..util import HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of
from ._bits import env_path, num, unique_dirs

NAME = "reasonix"
LABEL = "Reasonix"
PATHS = [
    "~/.reasonix/sessions/<YYYYMMDD-HHMMSS.ns>-<model>.jsonl (+ .jsonl.meta)",
    "~/.reasonix/projects/<slug>/sessions/*.jsonl",
    "~/.reasonix/stats/YYYY-MM-DD.jsonl (per-request tokens)",
]

_SLACK = timedelta(minutes=5)


def _state() -> Path:
    return env_path("REASONIX_STATE_HOME") or env_path("REASONIX_HOME") or HOME / ".reasonix"


def _session_files() -> list[Path]:
    out: list[Path] = []
    for root in unique_dirs([_state()]):
        out.extend(safe_files(root / "sessions", "*.jsonl"))
        out.extend(safe_files(root / "projects", "*/sessions/*.jsonl"))
    return sorted(p for p in out if not p.name.endswith((".events.jsonl", ".execution.jsonl", ".log.jsonl", ".history.jsonl")))


def _stats_files() -> list[Path]:
    return sorted(safe_files(_state() / "stats", "*.jsonl"))


def detect() -> bool:
    """Return True when Reasonix session or stats files exist."""
    return bool(_session_files() or _stats_files())


def _model(ref) -> str:
    return ref.split("/", 1)[1] if isinstance(ref, str) and "/" in ref else str(ref or "")


def _stat_event(rec: dict) -> Event | None:
    ts = parse_ts(rec.get("ts"))
    if ts is None or rec.get("turn"):
        return None
    hit, write = num(rec.get("cache_hit")), num(rec.get("cache_write"))
    prompt = num(rec.get("prompt"))
    miss = num(rec.get("cache_miss"))
    inp = miss if "cache_miss" in rec else max(prompt - hit - write, 0)
    cost = rec.get("cost_total", rec.get("cost_usd", rec.get("cost")))
    return Event(
        ts=ts, role="assistant", model=_model(rec.get("model")),
        input_tokens=inp, output_tokens=num(rec.get("completion")),
        cache_read_tokens=hit, cache_write_tokens=write, reasoning_tokens=num(rec.get("reasoning")),
        cost_usd=float(cost) if isinstance(cost, (int, float)) and not isinstance(cost, bool) else None,
    )


def _parse(path: Path, with_replies: bool) -> Session | None:
    meta = read_json(Path(str(path) + ".meta"))
    meta = meta if isinstance(meta, dict) else {}
    sub = path.name.startswith("subagent-")
    s = Session(harness=NAME, session_id=str(meta.get("id") or path.stem),
                project=str(meta.get("workspace_root") or (path.parent.parent.name if path.parent.parent.parent.name == "projects" else "")),
                is_subagent=sub)
    for m in read_jsonl(path):
        ts = parse_ts(m.get("createdAt"))
        if ts is None:
            continue
        role = m.get("role")
        model = _model(m.get("modelRef"))
        if role == "user" and not m.get("tool_call_id"):
            text = text_of(m.get("content"))
            if text.strip():
                s.events.append(Event(ts=ts, role="user"))
                s.user_texts.append(clip(text))
        elif role == "assistant":
            if with_replies:
                s.events.append(Event(ts=ts, role="assistant", model=model))
            for c in m.get("tool_calls") or []:
                if isinstance(c, dict):
                    fn = c.get("function") if isinstance(c.get("function"), dict) else {}
                    s.events.append(Event(ts=ts, role="tool", model=model, tool=str(c.get("name") or fn.get("name") or "")))
    title = meta.get("custom_title") or meta.get("topic_title")
    s.title = clip(title) if isinstance(title, str) and title.strip() else (s.user_texts[0] if s.user_texts else "")
    return s


def collect() -> Iterator[Session]:
    """Yield sessions; when stats exist each request row is attached to the session whose time span contains it."""
    stats = [e for p in _stats_files() for e in (_stat_event(r) for r in read_jsonl(p)) if e is not None]
    sessions: list[Session] = []
    for p in _session_files():
        try:
            s = _parse(p, with_replies=not stats)
        except Exception:
            continue
        if s is not None:
            sessions.append(s)
    spans = []
    for s in sessions:
        if s.events and not s.is_subagent:
            times = [e.ts for e in s.events]
            spans.append((min(times), max(times) + _SLACK, s))
    spans.sort(key=lambda x: x[0])
    orphans: dict[str, Session] = {}
    for ev in stats:
        owner = None
        for start, end, s in spans:
            if start - _SLACK <= ev.ts <= end:
                owner = s
        if owner is None:
            day = ev.ts.strftime("%Y-%m-%d")
            owner = orphans.setdefault(day, Session(harness=NAME, session_id=f"stats-{day}", title=""))
        owner.events.append(ev)
    for s in sessions + list(orphans.values()):
        if s.events:
            s.events.sort(key=lambda e: e.ts)
            yield s
