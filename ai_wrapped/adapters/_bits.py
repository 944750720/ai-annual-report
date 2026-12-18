"""Small shared helpers for the long-tail harness adapters: token normalisation and SQLite probing."""

from __future__ import annotations

import json
import os
from pathlib import Path

from ..model import Event
from ..util import open_sqlite

_IN = ("input", "inputTokens", "input_tokens", "prompt_tokens", "promptTokens", "request_tokens")
_OUT = ("output", "outputTokens", "output_tokens", "completion_tokens", "completionTokens", "response_tokens")
_CR = ("cacheRead", "cacheReadTokens", "cache_read_tokens", "cache_read_input_tokens", "cachedInputTokens", "cached_tokens")
_CW = ("cacheWrite", "cacheWriteTokens", "cache_write_tokens", "cache_creation_input_tokens", "cache_creation_tokens", "cacheCreationTokens")
_RS = ("reasoning", "reasoningTokens", "reasoning_tokens")


def num(value) -> int:
    """Coerce a JSON number-ish value into a non-negative int."""
    if isinstance(value, bool):
        return 0
    try:
        v = int(value)
    except (TypeError, ValueError):
        return 0
    return v if v > 0 else 0


def pick(d: dict, keys) -> int:
    """Return the first present numeric value among keys."""
    for k in keys:
        if k in d and d.get(k) is not None:
            return num(d.get(k))
    return 0


def loads(raw):
    """Parse JSON text or bytes, passing dicts and lists through."""
    if isinstance(raw, (dict, list)):
        return raw
    if isinstance(raw, (bytes, bytearray)):
        raw = bytes(raw).decode("utf-8", "replace")
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        return json.loads(raw)
    except ValueError:
        return None


def token_event(ts, model: str, usage: dict, input_includes_cache: bool = False, cost=None) -> Event:
    """Build an assistant Event from any common usage dict shape."""
    usage = usage if isinstance(usage, dict) else {}
    inp = pick(usage, _IN)
    cr = pick(usage, _CR)
    cw = pick(usage, _CW)
    details = usage.get("prompt_tokens_details") or usage.get("input_tokens_details")
    if not cr and isinstance(details, dict):
        cr = num(details.get("cached_tokens"))
    if input_includes_cache:
        inp = max(inp - cr - cw, 0)
    if cost is None:
        c = usage.get("cost")
        if isinstance(c, dict):
            c = c.get("total")
        if c is None:
            c = usage.get("costUsd", usage.get("cost_usd"))
        cost = c
    return Event(
        ts=ts,
        role="assistant",
        model=model or "",
        input_tokens=inp,
        output_tokens=pick(usage, _OUT),
        cache_read_tokens=cr,
        cache_write_tokens=cw,
        reasoning_tokens=pick(usage, _RS),
        cost_usd=float(cost) if isinstance(cost, (int, float)) and not isinstance(cost, bool) else None,
    )


def env_path(name: str) -> Path | None:
    """Return an expanded path from an environment variable, or None."""
    v = os.environ.get(name)
    return Path(v).expanduser() if v else None


def unique_dirs(paths) -> list[Path]:
    """Keep existing directories, de-duplicated by resolved path."""
    out, seen = [], set()
    for p in paths:
        if p is None:
            continue
        try:
            if not p.is_dir():
                continue
            key = str(p.resolve())
        except OSError:
            continue
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def sqlite_rows(path: Path, table_sql: dict[str, str]) -> dict[str, list[dict]]:
    """Run one SELECT per table that exists in a snapshot of the database; missing tables yield []."""
    out: dict[str, list[dict]] = {k: [] for k in table_sql}
    conn = open_sqlite(path)
    if conn is None:
        return out
    try:
        names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table, sql in table_sql.items():
            if table not in names:
                continue
            try:
                out[table] = [dict(r) for r in conn.execute(sql)]
            except Exception:
                try:
                    out[table] = [dict(r) for r in conn.execute(f"SELECT * FROM {table}")]
                except Exception:
                    out[table] = []
    except Exception:
        pass
    finally:
        try:
            conn.close()
        except Exception:
            pass
    return out
