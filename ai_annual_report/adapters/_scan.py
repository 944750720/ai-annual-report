"""Bounded, read-only directory walk used to find per-project harness files."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

from ..util import HOME, is_secret_path

PROJECT_ROOTS = [
    "Code",
    "code",
    "Projects",
    "projects",
    "src",
    "dev",
    "Dev",
    "work",
    "Work",
    "workspace",
    "Workspace",
    "repos",
    "Repos",
    "git",
    "GitHub",
    "github",
    "Developer",
    "Sites",
    "Documents/GitHub",
    "Documents/Code",
    "Documents/Projects",
    "Desktop",
]

_SKIP_DIRS = {
    "node_modules",
    "Library",
    "Applications",
    "venv",
    "env",
    "site-packages",
    "dist",
    "build",
    "target",
    "vendor",
    "Pictures",
    "Movies",
    "Music",
}


def _key(path) -> tuple:
    st = os.stat(path)
    return (st.st_dev, st.st_ino)


def project_roots() -> list[Path]:
    """Return the existing common project parent directories under the home folder."""
    seen: set[tuple] = set()
    out: list[Path] = []
    for rel in PROJECT_ROOTS:
        p = HOME / rel
        try:
            if not p.is_dir():
                continue
            key = _key(p)
        except OSError:
            continue
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def find_named(name: str, max_depth: int = 3, is_dir: bool = False) -> Iterator[Path]:
    """Yield paths called name inside the common project roots (and the home folder itself), up to max_depth levels deep."""
    seen: set[tuple] = set()

    def visit(root: Path, depth: int) -> Iterator[Path]:
        try:
            entries = list(os.scandir(root))
        except OSError:
            return
        for e in entries:
            try:
                if e.name == name:
                    ok = e.is_dir(follow_symlinks=False) if is_dir else e.is_file(follow_symlinks=False)
                    if ok and not is_secret_path(e.path):
                        real = _key(e.path)
                        if real not in seen:
                            seen.add(real)
                            yield Path(e.path)
                    continue
                if depth >= max_depth:
                    continue
                if not e.is_dir(follow_symlinks=False):
                    continue
                if e.name in _SKIP_DIRS or (e.name.startswith(".") and e.name != name):
                    continue
            except OSError:
                continue
            yield from visit(Path(e.path), depth + 1)

    home_hit = HOME / name
    try:
        if (home_hit.is_dir() if is_dir else home_hit.is_file()) and not is_secret_path(home_hit):
            seen.add(_key(home_hit))
            yield home_hit
    except OSError:
        pass
    for root in project_roots():
        yield from visit(root, 1)
