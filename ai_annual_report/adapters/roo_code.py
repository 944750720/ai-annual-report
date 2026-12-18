"""Roo Code tasks from VS Code-family globalStorage (Cline-format ui_messages.json)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from . import _cline_like

NAME = "roo-code"
LABEL = "Roo Code"
EXT_ID = "rooveterinaryinc.roo-cline"
PATHS = [
    "~/Library/Application Support/<Code|Cursor|Windsurf|Antigravity|VSCodium|...>/User/globalStorage/rooveterinaryinc.roo-cline/tasks/<id>/ui_messages.json",
]


def _roots() -> list[Path]:
    return _cline_like.host_storage_dirs(EXT_ID)


def detect() -> bool:
    """Return True when any Roo Code task folder exists."""
    for root in _roots():
        for _ in _cline_like.task_dirs(root):
            return True
    return False


def collect() -> Iterator[Session]:
    """Yield every Roo Code task."""
    yield from _cline_like.collect_tasks(NAME, _roots(), total_input=True)
