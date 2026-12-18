"""Orca multi-agent IDE: placeholder that never double-counts the agents Orca launches.

Every conversation Orca shows (agent-session-domain.db journal) belongs to an
external harness such as Claude Code, Codex or Antigravity, which already
writes its own transcript that the matching adapter reads. Orca's own bot
and orchestration tables (orchestration.db) only carry routing records with
no model, token or prompt data, so this adapter reports no sessions.
"""

from __future__ import annotations

from collections.abc import Iterator

from ..model import Session

NAME = "orca"
LABEL = "Orca"
PATHS = [
    "~/Library/Application Support/orca/agent-session-domain.db (mirror of other harnesses, not counted)",
    "~/Library/Application Support/orca/orchestration.db (bot/worker routing, no model usage)",
]


def detect() -> bool:
    """Return False: Orca stores no first-party model transcripts to count."""
    return False


def collect() -> Iterator[Session]:
    """Yield nothing; Orca-launched agents are counted by their own adapters."""
    return iter(())
