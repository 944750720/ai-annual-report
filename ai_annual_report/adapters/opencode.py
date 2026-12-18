"""OpenCode (sst/opencode, anomalyco/opencode) sessions from opencode.db and the legacy JSON storage."""

from __future__ import annotations

from collections.abc import Iterator

from ..model import Session
from ..util import HOME
from . import _opencode_like

NAME = "opencode"
LABEL = "OpenCode"
PATHS = [
    "~/.local/share/opencode/opencode.db",
    "~/.local/share/opencode/opencode-<channel>.db",
    "~/.local/share/opencode/storage/{session,message,part}",
]

DATA_DIR = HOME / ".local" / "share" / "opencode"


def detect() -> bool:
    """Return True when an OpenCode database or legacy JSON store exists."""
    return _opencode_like.has_data(DATA_DIR, "opencode")


def collect() -> Iterator[Session]:
    """Yield every OpenCode session."""
    if not DATA_DIR.is_dir():
        return
    yield from _opencode_like.collect(NAME, DATA_DIR, "opencode")
