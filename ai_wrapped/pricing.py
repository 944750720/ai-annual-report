"""Token cost estimation from the bundled public price table."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

PRICING_FILE = Path(__file__).resolve().parent.parent / "data" / "pricing.json"


@lru_cache(maxsize=1)
def _table() -> list[tuple[re.Pattern, dict]]:
    data = json.loads(PRICING_FILE.read_text(encoding="utf-8"))
    return [(re.compile(m["match"], re.I), m) for m in data["models"]]


@lru_cache(maxsize=4096)
def price_for(model: str) -> dict | None:
    """Return the price row for a raw model id, or None when unknown."""
    m = (model or "").lower()
    if not m or m in {"default", "auto", "unknown", "<synthetic>"}:
        return None
    for rx, row in _table():
        if rx.search(m):
            return row
    return None


def estimate(model: str, inp: int, out: int, cache_read: int, cache_write: int, reasoning: int = 0) -> float:
    """Estimate USD cost for one model call. Unknown models cost 0."""
    row = price_for(model)
    if row is None:
        return 0.0
    pin = row["input"]
    cr = row.get("cache_read", pin * 0.1)
    cw = row.get("cache_write", pin * 1.25)
    return (inp * pin + (out + reasoning) * row["output"] + cache_read * cr + cache_write * cw) / 1_000_000
