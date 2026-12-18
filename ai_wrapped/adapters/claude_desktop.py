"""Claude desktop app chats: no readable local transcript exists, so this adapter is a documented no-op.

Ordinary claude.ai chats live on the server; the app only keeps an opaque
Chromium IndexedDB/LevelDB cache. Code-tab sessions are written by the
bundled Claude Code to ~/.claude/projects and are collected by the
claude-code adapter, so emitting them here would double count.
"""

from __future__ import annotations

from collections.abc import Iterator

from ..model import Session

NAME = "claude-desktop"
LABEL = "Claude Desktop"
PATHS = ["~/Library/Application Support/Claude (no local chat transcripts; Code tab is covered by claude-code)"]


def detect() -> bool:
    """Always False: there is no reliable local chat history to read."""
    return False


def collect() -> Iterator[Session]:
    """Yield nothing; see the module docstring for why."""
    return iter(())
