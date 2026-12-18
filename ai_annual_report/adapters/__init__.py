"""Adapter registry: every module in this package that defines NAME is one harness."""

from __future__ import annotations

import importlib
import pkgutil


def load_adapters() -> list:
    """Import every adapter module and return them sorted by NAME."""
    mods = []
    for info in pkgutil.iter_modules(__path__):
        if info.name.startswith("_"):
            continue
        mod = importlib.import_module(f"{__name__}.{info.name}")
        if hasattr(mod, "NAME") and hasattr(mod, "collect"):
            mods.append(mod)
    return sorted(mods, key=lambda m: m.NAME)
