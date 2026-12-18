"""Unified data model shared by every harness adapter."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class Event:
    """One message or model turn inside a session.

    role is "user" for a human prompt, "assistant" for a model reply and
    "tool" for a tool invocation. Token fields are only meaningful on
    assistant events and must already be de-duplicated by the adapter.
    input_tokens excludes cached tokens.
    """

    ts: datetime
    role: str
    model: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    reasoning_tokens: int = 0
    tool: str = ""
    cost_usd: float | None = None


@dataclass(slots=True)
class Session:
    """One conversation in one harness.

    title and user_texts stay in memory for local keyword classification
    only and are never written to the report. synced marks history that a
    cloud service mirrored onto this machine, which may include other devices.
    """

    harness: str
    session_id: str
    events: list[Event] = field(default_factory=list)
    title: str = ""
    project: str = ""
    user_texts: list[str] = field(default_factory=list)
    is_subagent: bool = False
    synced: bool = False
    lines_added: int = 0
    lines_removed: int = 0
