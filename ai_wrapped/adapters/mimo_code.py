"""Xiaomi MiMo Code (OpenCode fork): OpenCode-style SQLite mimocode.db under ~/.local/share/mimocode."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import APP_SUPPORT, HOME
from . import _opencode_like
from ._bits import env_path, unique_dirs

NAME = "mimo-code"
LABEL = "MiMo Code"
PATHS = ["~/.local/share/mimocode/mimocode[-<channel>].db", "~/Library/Application Support/mimocode/", "$MIMOCODE_HOME/data"]
_APP = "mimocode"


def _dirs() -> list[Path]:
    home = env_path("MIMOCODE_HOME")
    db = env_path("MIMOCODE_DB")
    xdg = env_path("XDG_DATA_HOME")
    return unique_dirs([
        db.parent if db else None,
        home / "data" if home else None,
        xdg / _APP if xdg else None,
        HOME / ".local" / "share" / _APP,
        APP_SUPPORT / _APP,
    ])


def detect() -> bool:
    """Return True when a MiMo Code database or legacy JSON store exists."""
    return any(_opencode_like.has_data(d, _APP) for d in _dirs())


def collect() -> Iterator[Session]:
    """Yield sessions from every MiMo Code data directory via the shared OpenCode reader."""
    seen: set[str] = set()
    for d in _dirs():
        try:
            for s in _opencode_like.collect(NAME, d, _APP):
                if s.session_id in seen:
                    continue
                seen.add(s.session_id)
                yield s
        except Exception:
            continue
