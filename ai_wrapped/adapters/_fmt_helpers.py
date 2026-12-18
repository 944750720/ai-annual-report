"""Small read-only helpers shared by several best-effort adapters."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from ..util import is_secret_path, open_sqlite, parse_ts


def zstd_decompress(data: bytes) -> bytes | None:
    """Decompress zstd data with the stdlib codec when this Python ships one (3.14+)."""
    try:
        from compression import zstd
    except ImportError:
        return None
    try:
        return zstd.decompress(data)
    except Exception:
        return None


def read_bytes(path: Path) -> bytes | None:
    """Read a whole non-credential file as bytes or return None."""
    if is_secret_path(path):
        return None
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def iter_json_lines(raw: bytes):
    """Yield dict objects from JSONL bytes, ignoring malformed lines."""
    for line in raw.decode("utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line[0] != "{":
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict):
            yield obj


def file_times(path: Path) -> tuple[datetime | None, datetime | None]:
    """Return (created, modified) local datetimes for a file."""
    try:
        st = os.stat(path)
    except OSError:
        return None, None
    born = getattr(st, "st_birthtime", None) or st.st_ctime
    return parse_ts(born), parse_ts(st.st_mtime)


def vscdb_items(db_path: Path, where: str, params: tuple = ()) -> list[tuple[str, object]]:
    """Return (key, parsed JSON value) pairs from a VS Code style state.vscdb ItemTable."""
    conn = open_sqlite(db_path)
    if conn is None:
        return []
    out: list[tuple[str, object]] = []
    try:
        rows = conn.execute(f"SELECT key, value FROM ItemTable WHERE {where}", params).fetchall()
    except Exception:
        rows = []
    finally:
        try:
            conn.close()
        except Exception:
            pass
    for row in rows:
        value = row["value"]
        if isinstance(value, (bytes, bytearray)):
            value = bytes(value).decode("utf-8", errors="replace")
        if not isinstance(value, str):
            continue
        try:
            out.append((row["key"], json.loads(value)))
        except ValueError:
            continue
    return out


def as_int(value) -> int:
    """Coerce a JSON number-ish value into a non-negative int."""
    try:
        v = int(value)
    except (TypeError, ValueError):
        return 0
    return v if v > 0 else 0


def maybe_json(value):
    """Parse a JSON string value, passing dicts and lists through unchanged."""
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, str) and value[:1] in ("{", "["):
        try:
            return json.loads(value)
        except ValueError:
            return None
    return None
