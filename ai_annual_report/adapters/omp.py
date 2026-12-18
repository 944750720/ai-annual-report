"""Oh My Pi (omp, a pi-mono fork): pi v3 JSONL sessions under ~/.omp/agent/sessions, plus profiles and gzip archives."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import HOME, safe_files
from ._bits import unique_dirs
from ._pi_like import collect_files

NAME = "omp"
LABEL = "Oh My Pi"
PATHS = [
    "~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>.jsonl[.gz]",
    "~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>/<agentId>.jsonl (subagents)",
    "~/.omp/profiles/<name>/agent/sessions",
]


def _roots() -> list[Path]:
    base = HOME / (os.environ.get("PI_CONFIG_DIR") or ".omp")
    cands = [base / "agent" / "sessions"]
    profiles = base / "profiles"
    if profiles.is_dir():
        try:
            cands.extend(sorted(p / "agent" / "sessions" for p in profiles.iterdir()))
        except OSError:
            pass
    return unique_dirs(cands)


def _files() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(safe_files(root, "**/*.jsonl"))
        out.extend(safe_files(root, "**/*.jsonl.gz"))
    return sorted(out, key=lambda p: (p.name, str(p)))


def detect() -> bool:
    """Return True when any omp transcript exists."""
    return bool(_files())


def collect() -> Iterator[Session]:
    """Yield every omp session; subagent transcripts are flagged via forkTrigger/session_init."""
    for s in collect_files(NAME, _files()):
        yield s
