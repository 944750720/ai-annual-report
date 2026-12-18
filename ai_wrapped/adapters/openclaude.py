"""OpenClaude (Claude Code fork): Claude Code style JSONL transcripts under ~/.openclaude/projects."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from ..model import Session
from ..util import HOME, safe_files
from . import claude_code
from ._bits import env_path, unique_dirs

NAME = "openclaude"
LABEL = "OpenClaude"
PATHS = [
    "~/.openclaude/projects/<sanitized-cwd>/<sessionId>.jsonl",
    "~/.openclaude/projects/<sanitized-cwd>/<sessionId>/subagents/agent-<id>.jsonl",
]


def _claude_roots() -> set[str]:
    keys = set()
    for r in claude_code._roots():
        try:
            keys.add(str(r.resolve()))
        except OSError:
            continue
    return keys


def _roots() -> list[Path]:
    base = env_path("OPENCLAUDE_CONFIG_DIR") or HOME / ".openclaude"
    taken = _claude_roots()
    out = []
    for r in unique_dirs([base / "projects"]):
        try:
            if str(r.resolve()) in taken:
                continue
        except OSError:
            continue
        out.append(r)
    return out


def _files() -> list[Path]:
    files: list[Path] = []
    for root in _roots():
        files.extend(safe_files(root, "**/*.jsonl"))
    return sorted(files, key=claude_code._birth)


def detect() -> bool:
    """Return True when OpenClaude keeps its own transcripts (not a link to ~/.claude, which claude-code already counts)."""
    return bool(_files())


def collect() -> Iterator[Session]:
    """Yield OpenClaude sessions using the Claude Code transcript parser."""
    seen_msg: set = set()
    seen_user: set = set()
    seen_tool: set = set()
    seen_ids: set = set()
    for path in _files():
        try:
            s = claude_code._parse_file(path, seen_msg, seen_user, seen_tool)
        except Exception:
            continue
        if s is None:
            continue
        s.harness = NAME
        if s.session_id in seen_ids:
            s.session_id = f"{s.session_id}@{path.parent.name}"
        seen_ids.add(s.session_id)
        yield s
