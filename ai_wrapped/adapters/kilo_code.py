"""Kilo Code: legacy Roo-based extension tasks plus the OpenCode-based Kilo CLI / extension database."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import HOME
from . import _cline_like, _opencode_like

NAME = "kilo-code"
LABEL = "Kilo Code"
EXT_ID = "kilocode.kilo-code"
PATHS = [
    "~/Library/Application Support/<Code|Cursor|Windsurf|Antigravity|VSCodium|...>/User/globalStorage/kilocode.kilo-code/tasks/<id>/ui_messages.json",
    "~/.kilocode/cli/global/tasks/<id>/ui_messages.json",
    "~/.local/share/kilo/kilo.db",
    "~/.local/share/kilo/storage/{session,message,part}",
]

KILO_DATA = HOME / ".local" / "share" / "kilo"
LEGACY_CLI = HOME / ".kilocode" / "cli" / "global"


def _roots() -> list[Path]:
    roots = _cline_like.host_storage_dirs(EXT_ID)
    if (LEGACY_CLI / "tasks").is_dir():
        roots.append(LEGACY_CLI)
    return roots


def detect() -> bool:
    """Return True when legacy Kilo task folders or the new Kilo database exist."""
    for root in _roots():
        for _ in _cline_like.task_dirs(root):
            return True
    return _opencode_like.has_data(KILO_DATA, "kilo")


def collect() -> Iterator[Session]:
    """Yield every Kilo Code session from both storage generations."""
    seen: set[str] = set()
    for s in _cline_like.collect_tasks(NAME, _roots(), total_input=True):
        seen.add(s.session_id)
        yield s
    if KILO_DATA.is_dir():
        for s in _opencode_like.collect(NAME, KILO_DATA, "kilo"):
            if s.session_id not in seen:
                seen.add(s.session_id)
                yield s
