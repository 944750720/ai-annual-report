"""Meta Muse Code CLI placeholder: closed source, no public local session format, so detection is disabled."""

from __future__ import annotations

from collections.abc import Iterator

from ..model import Session

NAME = "muse"
LABEL = "Muse Code"
PATHS = ["~/.config/muse/settings.json (config only; session log location undocumented)"]


def detect() -> bool:
    """Always False: the on-disk session log format is not publicly documented."""
    return False


def collect() -> Iterator[Session]:
    """Yield nothing until a documented local format exists."""
    return iter(())
