"""DeepSeek Harness (dsh) placeholder: ~/.dsh sessions are already parsed by the deepseek adapter, so this one never detects to avoid double counting."""

from __future__ import annotations

from collections.abc import Iterator

from ..model import Session

NAME = "dsh"
LABEL = "DeepSeek Harness (via deepseek adapter)"
PATHS = ["~/.dsh/sessions/--<cwd>--/<sessionId>/session[.vN].jsonl[.zstd] (read by adapters/deepseek.py)"]


def detect() -> bool:
    """Always False: the deepseek adapter owns ~/.dsh and counting it here would duplicate sessions."""
    return False


def collect() -> Iterator[Session]:
    """Yield nothing; see the deepseek adapter."""
    return iter(())
