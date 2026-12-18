"""Prime Intellect prime-agent (Rust port of pi): flat pi v3 JSONL sessions under ~/.prime/agent/sessions."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import HOME, safe_files
from ._bits import env_path, unique_dirs
from ._pi_like import collect_files

NAME = "prime-agent"
LABEL = "prime-agent"
PATHS = ["~/.prime/agent/sessions/<uuidv7>.jsonl", "~/.prime/agent/session-artifacts/**/*.jsonl (RLM child sessions)"]


def _roots() -> list[Path]:
    agent = env_path("PRIME_AGENT_CODING_AGENT_DIR") or HOME / ".prime" / "agent"
    sess = env_path("PRIME_AGENT_SESSION_DIR") or env_path("PRIME_AGENT_CODING_AGENT_SESSION_DIR")
    return unique_dirs([sess, agent / "sessions", agent / "session-artifacts"])


def _files() -> list[Path]:
    out: list[Path] = []
    for root in _roots():
        out.extend(safe_files(root, "**/*.jsonl"))
    return sorted(out, key=lambda p: (p.name, str(p)))


def detect() -> bool:
    """Return True when any prime-agent session file exists."""
    return bool(_files())


def collect() -> Iterator[Session]:
    """Yield every prime-agent session; files under session-artifacts are subagent runs."""
    for s in collect_files(NAME, _files()):
        yield s
