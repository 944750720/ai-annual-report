"""Optional AI-written copy: hand only aggregate numbers to a locally installed AI CLI and merge its JSON back."""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path

from .persona import LANGS

KEYS = ("title", "desc", "harness", "model", "cost", "task", "hour", "night", "busy", "month", "habit", "tokens", "days")
BACKENDS = {
    "claude": ("Claude", lambda: ["claude", "-p", "--tools", "", "--no-session-persistence", "--strict-mcp-config"]),
    "codex": ("Codex", lambda: ["codex", "exec", "--skip-git-repo-check", "-"]),
    "gemini": ("Gemini", lambda: ["gemini", "-p", ""]),
}


def facts(r: dict) -> dict:
    """Collect the aggregate numbers and short labels the writer may see; no titles, projects or keywords."""
    t = r["totals"]
    ln = r.get("latest_night") or {}
    b = r.get("busiest_day") or {}
    p = r["persona"]
    return {
        "year": r["year"],
        "persona_rule_based": p["i18n"]["en"]["title"],
        "persona_tags": p["i18n"]["en"]["tags"],
        "sessions": t["sessions"],
        "user_prompts": t["user_messages"],
        "ai_replies": t["model_calls"],
        "tool_calls": t["tool_calls"],
        "subagents": t["subagents"],
        "tokens": t["tokens"],
        "estimated_api_cost_usd": t["cost_usd"],
        "active_days": t["active_days"],
        "longest_streak_days": t["streak"],
        "nights_after_midnight": t["night_days"],
        "weekend_sessions": t["weekend_sessions"],
        "tools": [{"name": h["name"], "messages": h["messages"]} for h in r["harnesses"][:6]],
        "models": [{"name": m["name"], "calls": m["calls"]} for m in r["models"][:5]],
        "task_categories": [{"category": k["key"], "replies": k.get("calls")} for k in r["tasks"][:5]],
        "peak_hour": r["peak_hour"],
        "peak_month": r["peak_month"],
        "busiest_day_sessions": b.get("sessions"),
        "longest_session_hours": (r.get("longest_session") or {}).get("hours"),
        "latest_night_time": ln.get("time"),
    }


PROMPT = """You write the copy for a playful "AI year in review" report, in the voice of NetEase Cloud Music's annual report: warm, witty, a little teasing, specific to the numbers.
Here are the user's aggregate stats (JSON):
{facts}

Return ONLY a JSON object, no markdown, shaped as {{"zh": {{...}}, "ja": {{...}}, "en": {{...}}}}. Each language object has these string keys:
- title: a fresh persona name for this user (zh up to 8 characters, ja up to 12, en up to 4 words)
- desc: 1-2 sentences explaining the persona
- harness, model, cost, task, hour, night, busy, month, habit, tokens, days: one short line (zh/ja up to 40 characters, en up to 25 words) for the card about the top tools, top model, estimated cost, task mix, peak hour, late nights, busiest day, peak month, working habit, token volume, active days.
Use the real numbers. Write natively in each language, not translations. Do not invent project names, people, or facts not in the stats."""


NEXT = """

--- Next steps, if you are an agent that can run commands on this computer ---
1. Save that JSON to a new temporary file instead of printing it.
2. Run: {cmd} --copy <path to the JSON file> --copy-by <your name, e.g. Claude or Codex>
3. Show the user the summary card image it lists, tell them the funniest result in a sentence or two, and give the output folder. Reply in the user's language.
Do not read the user's conversation logs, and do not upload or publish any file. The HTML whose name starts with 仅自己看 / 自分用 / private contains raw session titles: remind the user not to share it."""


def _pick(want: str) -> str | None:
    return want if want in BACKENDS and shutil.which(want) else None


def _parse(out: str) -> dict | None:
    m = re.search(r"\{.*\}", out, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    clean = {}
    for lang in LANGS:
        part = data.get(lang)
        if not isinstance(part, dict):
            return None
        clean[lang] = {k: str(part[k]).strip()[:160] for k in KEYS if isinstance(part.get(k), str) and part[k].strip()}
        if "title" not in clean[lang] or "desc" not in clean[lang]:
            return None
    return clean


def write_copy(r: dict, want: str, timeout: int = 180) -> str | None:
    """Ask a local AI CLI for copy and merge it into r["persona"]; return the backend label, or None to keep the template copy."""
    name = _pick(want)
    if not name:
        return None
    label, argv = BACKENDS[name]
    prompt = prompt_for(r)
    cmd = argv()
    if name == "gemini":
        cmd[-1] = prompt
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    try:
        res = subprocess.run(cmd, input=None if name == "gemini" else prompt, capture_output=True, text=True, timeout=timeout, env=env, cwd=os.path.expanduser("~"))
    except (OSError, subprocess.TimeoutExpired):
        return None
    data = _parse(res.stdout or "")
    return apply_copy(r, data, label) if data else None


def prompt_for(r: dict) -> str:
    """Return the full writer prompt with this report's aggregate facts filled in."""
    return PROMPT.format(facts=json.dumps(facts(r), ensure_ascii=False))


def next_steps(argv: list[str]) -> str:
    """Tell the calling agent how to turn its JSON into the report, reusing the options it was started with."""
    base = os.environ.get("AI_ANNUAL_REPORT_CMD") or shlex.join(["python3", str(Path(__file__).resolve().parent.parent / "scripts" / "run.py")])
    rest = [a for a in argv if a not in ("--print-prompt", "--brief", "--share")]
    return NEXT.format(cmd=" ".join([base, shlex.join(rest)]).strip())


def load_copy(r: dict, text: str, label: str) -> str | None:
    """Merge copy that an agent wrote from prompt_for(); return the label, or None if the JSON is unusable."""
    data = _parse(text)
    return apply_copy(r, data, label) if data else None


def apply_copy(r: dict, data: dict, label: str) -> str:
    """Overwrite persona title, description and per-card lines with the AI-written copy."""
    p = r["persona"]
    for lang in LANGS:
        d = data[lang]
        loc = p["i18n"][lang]
        loc["title"] = d.pop("title")
        loc["desc"] = d.pop("desc")
        loc["copy"] = {**loc.get("copy", {}), **d}
    p.update({k: p["i18n"]["zh"][k] for k in ("title", "desc")})
    p["copy"] = p["i18n"]["zh"]["copy"]
    r["ai_by"] = label
    return label
