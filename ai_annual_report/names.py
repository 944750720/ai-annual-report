"""Human-friendly model names."""

from __future__ import annotations

import re

_FAMILIES = [
    (r"claude-(?:3-5-|3-7-)?(opus|sonnet|haiku|fable|mythos)-?(\d)(?:[-.](\d))?", "claude"),
]


def pretty_model(raw: str) -> str:
    """Collapse dated or provider-prefixed model ids into a short display name."""
    m = (raw or "").strip()
    if not m:
        return "未知模型"
    low = m.lower().split("/")[-1]
    low = re.sub(r"^(us|eu|global|apac)\.anthropic\.", "", low)
    low = re.sub(r"^anthropic\.", "", low)
    low = re.sub(r"\[.*?\]$", "", low)
    c = re.match(r"claude-(opus|sonnet|haiku|fable|mythos)-(\d+)(?:-(\d{1,2}))?(?:-\d{8})?", low)
    if c:
        ver = c.group(2) + (f".{c.group(3)}" if c.group(3) else "")
        return f"Claude {c.group(1).capitalize()} {ver}"
    c = re.match(r"claude-(\d)(?:-(\d))?-(opus|sonnet|haiku)", low)
    if c:
        ver = c.group(1) + (f".{c.group(2)}" if c.group(2) else "")
        return f"Claude {c.group(3).capitalize()} {ver}"
    c = re.match(r"(opus|sonnet|haiku|fable)[-\s]?(\d(?:[.-]\d)?)?", low)
    if c:
        ver = (c.group(2) or "").replace("-", ".")
        return f"Claude {c.group(1).capitalize()} {ver}".strip()
    if low.startswith("gpt-"):
        parts = low.split("-")
        out = "GPT-" + parts[1]
        rest = [p for p in parts[2:] if not re.fullmatch(r"\d{4,}", p)]
        if rest:
            out += " " + " ".join(p.capitalize() if p != "codex" else "Codex" for p in rest)
        return out
    if low.startswith("gemini"):
        return "Gemini " + " ".join(p.capitalize() for p in low.split("-")[1:] if not p.startswith("preview") and not re.fullmatch(r"\d{2,}", p))
    if low.startswith("grok"):
        return "Grok " + " ".join(p.capitalize() for p in low.split("-")[1:])
    if low.startswith("deepseek"):
        return "DeepSeek " + " ".join(p.capitalize() for p in low.split("-")[1:])
    return m[:32]
