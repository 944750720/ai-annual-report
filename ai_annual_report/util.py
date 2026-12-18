"""Read-only helpers for adapters. Nothing here ever writes into a harness directory."""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import tempfile
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
APP_SUPPORT = HOME / "Library" / "Application Support"
MAX_TEXT = 600

_SECRET_NAME = re.compile(
    r"(auth|token|secret|credential|cookie|keychain|password|passwd|\.env|\.pem|\.key$|id_rsa|oauth|apikey|api_key|session_?key|login)",
    re.I,
)
_SNAPSHOT_DIR: Path | None = None


def is_secret_path(path: str | os.PathLike) -> bool:
    """Return True when a file name looks like a credential store and must not be opened."""
    return bool(_SECRET_NAME.search(Path(path).name))


def safe_files(root: Path, pattern: str) -> Iterator[Path]:
    """Yield files under root matching a glob pattern, skipping credential-looking names."""
    if not root.exists():
        return
    for p in root.glob(pattern):
        try:
            if p.is_file() and not is_secret_path(p):
                yield p
        except OSError:
            continue


def read_jsonl(path: Path) -> Iterator[dict]:
    """Yield JSON objects from a JSONL file, ignoring malformed lines."""
    if is_secret_path(path):
        return
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line or line[0] != "{":
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if isinstance(obj, dict):
                    yield obj
    except OSError:
        return


def read_json(path: Path):
    """Load one JSON file or return None."""
    if is_secret_path(path):
        return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def parse_ts(value) -> datetime | None:
    """Parse ISO strings and epoch seconds/milliseconds/microseconds into an aware local datetime."""
    if value is None or value == "":
        return None
    try:
        if isinstance(value, (int, float)):
            v = float(value)
            if v > 1e17:
                v /= 1e9
            elif v > 1e14:
                v /= 1e6
            elif v > 1e11:
                v /= 1e3
            if v < 1e9:
                return None
            return datetime.fromtimestamp(v, timezone.utc).astimezone()
        s = str(value).strip()
        if re.fullmatch(r"\d+(\.\d+)?", s):
            return parse_ts(float(s))
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        s = re.sub(r"(\.\d{6})\d+", r"\1", s)
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone()
    except (ValueError, OverflowError, OSError):
        return None


def clip(text) -> str:
    """Normalise whitespace and truncate a prompt for in-memory classification."""
    if not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", text).strip()[:MAX_TEXT]


def text_of(content) -> str:
    """Flatten the common message content shapes (string or list of typed parts) into text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                if part.get("type") in (None, "text", "input_text", "output_text"):
                    t = part.get("text")
                    if isinstance(t, str):
                        parts.append(t)
        return "\n".join(parts)
    if isinstance(content, dict):
        t = content.get("text") or content.get("content")
        return t if isinstance(t, str) else ""
    return ""


def open_sqlite(path: Path) -> sqlite3.Connection | None:
    """Open a SQLite database without touching the original.

    The database file and its -wal/-shm siblings are copied into a private
    temp dir and the copy is opened read-only, so no lock or journal file is
    ever created next to the source.
    """
    global _SNAPSHOT_DIR
    if is_secret_path(path) or not path.is_file():
        return None
    try:
        if _SNAPSHOT_DIR is None:
            _SNAPSHOT_DIR = Path(tempfile.mkdtemp(prefix="ai-annual-report-"))
        dest_dir = Path(tempfile.mkdtemp(dir=_SNAPSHOT_DIR))
        dest = dest_dir / path.name
        shutil.copy2(path, dest)
        for suffix in ("-wal", "-shm"):
            side = path.with_name(path.name + suffix)
            if side.is_file():
                shutil.copy2(side, dest_dir / side.name)
        conn = sqlite3.connect(str(dest))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only=1")
        return conn
    except (OSError, sqlite3.Error):
        return None


def cleanup_snapshots() -> None:
    """Remove every temp database copy made by open_sqlite."""
    global _SNAPSHOT_DIR
    if _SNAPSHOT_DIR is not None:
        shutil.rmtree(_SNAPSHOT_DIR, ignore_errors=True)
        _SNAPSHOT_DIR = None
