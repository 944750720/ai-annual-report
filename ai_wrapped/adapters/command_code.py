"""Command Code (commandcode.ai, `cmd`): pi-style JSONL transcripts under ~/.commandcode/projects."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import HOME, safe_files
from ._pi_like import collect_files

NAME = "command-code"
LABEL = "Command Code"
PATHS = ["~/.commandcode/projects/<project-slug>/<session-id>.jsonl"]

_ROOT = HOME / ".commandcode" / "projects"


def _files() -> list[Path]:
    files = [p for p in safe_files(_ROOT, "*/*.jsonl") if p.name.count(".") == 1]
    return sorted(files, key=_mtime)


def _mtime(p: Path) -> tuple[float, str]:
    try:
        return (p.stat().st_mtime, str(p))
    except OSError:
        return (0.0, str(p))


def detect() -> bool:
    """Return True when any Command Code transcript exists."""
    return bool(_files())


def collect() -> Iterator[Session]:
    """Yield every session; usage.inputTokens includes cache reads, so it is reduced to the uncached part."""
    for s in collect_files(NAME, _files(), input_includes_cache=True):
        yield s
