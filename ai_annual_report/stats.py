"""Aggregate unified sessions into the anonymous report payload rendered by the page."""

from __future__ import annotations

import getpass
import hashlib
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from . import classify
from .model import Session
from .names import pretty_model
from .persona import build_persona
from .pricing import estimate, price_for

GAP = timedelta(minutes=30)
USD_CNY = 7.1


def _sensitive_terms(sessions: list[Session]) -> set[str]:
    terms: set[str] = set()
    user = getpass.getuser().lower()
    terms.add(user)
    home_parts = {p.lower() for p in Path.home().parts}
    generic_dirs = {"code", "projects", "src", "dev", "work", "repos", "users", "documents", "desktop", "downloads", "tmp", "private", "var", "library", "application support", "claude", "worktrees", ".claude"}
    for s in sessions:
        if not s.project:
            continue
        for part in re.split(r"[\\/]", s.project):
            p = part.strip().lower()
            if not p or p in generic_dirs or p in home_parts:
                continue
            terms.add(p)
            for sub in re.split(r"[-_.\s]+", p):
                if len(sub) >= 3 and sub not in classify.GENERIC_TERMS:
                    terms.add(sub)
    return terms


def _project_label(project: str) -> str:
    if not project:
        return ""
    norm = project.rstrip("/\\")
    if norm in (str(Path.home()), "/", "~") or norm.replace("/", "-") == str(Path.home()).replace("/", "-"):
        return ""
    norm = re.split(r"[\\/]\.(claude|codex|cursor|orca)[\\/]worktrees[\\/]", norm)[0]
    name = re.split(r"[\\/]", norm)[-1]
    name = re.sub(r"--claude-worktrees-.*$", "", name)
    if name.startswith("-Users-"):
        name = name.split("-")[-1]
    if re.search(r"\.(db|json|jsonl|sqlite\d?|vscdb)$", name, re.I) or re.match(r"(scratch|tmp|temp)([-_]|pad$|$)", name, re.I) or re.fullmatch(r"[0-9a-f-]{16,}", name):
        return ""
    return name


def _streak(days: set[date]) -> tuple[int, str, str]:
    best, start_best, end_best = 0, None, None
    for d in sorted(days):
        if d - timedelta(days=1) in days:
            continue
        n, cur = 1, d
        while cur + timedelta(days=1) in days:
            cur += timedelta(days=1)
            n += 1
        if n > best:
            best, start_best, end_best = n, d, cur
    fmt = lambda x: x.isoformat() if x else ""
    return best, fmt(start_best), fmt(end_best)


def _day_levels(day_user: dict[date, int], year: int) -> str:
    """One digit per day of the year, 0 for no prompts and 1-9 on a square-root scale of the busiest day."""
    top = max(day_user.values(), default=0)
    start, days = date(year, 1, 1), (date(year + 1, 1, 1) - date(year, 1, 1)).days
    counts = (day_user.get(start + timedelta(days=i), 0) for i in range(days))
    return "".join(str(max(1, round(9 * (n / top) ** 0.5))) if n else "0" for n in counts)


def _fmt_day(d: date) -> str:
    return d.isoformat()


def _fmt_time(ts: datetime) -> str:
    return f"{ts:%H:%M}"


INTERNAL_MODELS = re.compile(r"auto-review|guardian|<synthetic>|^(default|auto|unknown|none)$", re.I)

TOOL_GROUPS = [
    (r"^(bash|shell|exec_command|run_terminal|terminal|run_command|execute_command|local_shell|run_shell|powershell|command)", "shell"),
    (r"(multi_?edit|^edit|str_replace|apply_patch|edit_file|replace_in_file|search_replace|patch)", "edit"),
    (r"^(write|write_file|create_file|write_to_file|new_file)", "write"),
    (r"^(read|read_file|view|view_file|cat|open_file|notebookread)", "read"),
    (r"(grep|glob|search_files|codebase_search|file_search|find_files|list_files|list_dir|ls$|ripgrep)", "search"),
    (r"(websearch|web_search|google_search|search_web)", "web"),
    (r"(webfetch|web_fetch|fetch|browser|navigate|read_url)", "fetch"),
    (r"^(task|agent|spawn|subagent|delegate)", "agent"),
    (r"(todo|plan)", "plan"),
    (r"^mcp__", "mcp"),
]
_TOOL_RX = [(re.compile(p, re.I), label) for p, label in TOOL_GROUPS]


def tool_group(name: str) -> str:
    """Map raw tool names from every harness onto a few human categories."""
    for rx, label in _TOOL_RX:
        if rx.search(name):
            return label
    return "other"


def build_report(sessions: list[Session], year: int, harness_labels: dict[str, str], detected: list[str], include_cloud: bool = False) -> dict:
    """Compute every number shown in the report for the given calendar year.

    Unless include_cloud is set, history that a cloud service mirrored onto
    this machine is only counted from the day this machine's own records begin.
    """
    seen: set[tuple[str, str]] = set()
    picked: list[Session] = []
    local_firsts = [min(e.ts for e in s.events if e.ts.year == year) for s in sessions if not s.synced and any(e.ts.year == year for e in s.events)]
    local_start = min(local_firsts).replace(hour=0, minute=0, second=0, microsecond=0) if local_firsts else None
    cloud_trimmed_days: set = set()
    for s in sessions:
        key = (s.harness, s.session_id)
        if key in seen:
            continue
        seen.add(key)
        evs = sorted((e for e in s.events if e.ts.year == year), key=lambda e: e.ts)
        if s.synced and local_start is not None and not include_cloud:
            cloud_trimmed_days.update(e.ts.date() for e in evs if e.ts < local_start)
            evs = [e for e in evs if e.ts >= local_start]
        if not evs:
            continue
        s.events = evs
        picked.append(s)

    sensitive = _sensitive_terms(picked)

    h_stats: dict[str, dict] = defaultdict(lambda: {"sessions": 0, "user": 0, "calls": 0, "tokens": 0, "cost": 0.0})
    m_stats: dict[str, dict] = defaultdict(lambda: {"sessions": set(), "calls": 0, "tokens": 0, "input": 0, "output": 0, "cache": 0, "cost": 0.0, "raw": Counter(), "priced": True})
    hours = [0] * 24
    weekdays = [0] * 7
    months = [{"user": 0, "tokens": 0, "sessions": 0, "cost": 0.0} for _ in range(12)]
    day_user: Counter[date] = Counter()
    day_tokens: Counter[date] = Counter()
    day_sessions: dict[date, set] = defaultdict(set)
    day_harness: dict[date, Counter] = defaultdict(Counter)
    tools: Counter[str] = Counter()
    tasks: Counter[str] = Counter()
    task_tokens: Counter[str] = Counter()
    task_calls: Counter[str] = Counter()
    projects: Counter[str] = Counter()
    title_count: Counter[str] = Counter()
    title_raw: dict[str, str] = {}
    title_cat: dict[str, str] = {}
    title_last: dict[str, datetime] = {}
    all_texts: list[str] = []
    weekend_sessions = 0
    total_in = total_out = total_cr = total_cw = total_reason = 0
    total_cost = 0.0
    total_user = total_calls = total_tools = 0
    active_seconds = 0.0
    night_days: set[date] = set()
    night_msgs = 0
    latest_night: tuple[int, datetime, str, str] | None = None
    first_event: tuple[datetime, str] | None = None
    longest: tuple[float, Session | None] = (0.0, None)
    subagents = 0
    lines_added = lines_removed = 0
    unknown_models: Counter[str] = Counter()

    for s in picked:
        label = harness_labels.get(s.harness, s.harness)
        hs = h_stats[s.harness]
        hs["sessions"] += 1
        if s.is_subagent:
            subagents += 1
        lines_added += s.lines_added
        lines_removed += s.lines_removed
        title = classify.clean_prompt(s.title)
        has_user = any(e.role == "user" for e in s.events)
        tool_kinds: Counter[str] = Counter()
        for e in s.events:
            if e.role == "tool" and e.tool:
                g = tool_group(e.tool)
                tool_kinds[{"edit": "edit", "write": "edit", "shell": "shell", "web": "web", "fetch": "web"}.get(g, "misc")] += 1
        cat = classify.classify_with_tools(title, has_user, tool_kinds)
        safe_title = classify.sanitize_title(s.title, sensitive) if s.title else ""
        if not s.is_subagent:
            tasks[cat] += 1
            if title:
                all_texts.append(title)
            if safe_title:
                title_count[safe_title] += 1
                title_raw.setdefault(safe_title, classify.clean_prompt(s.title)[:40])
                title_cat[safe_title] = cat
                title_last[safe_title] = max(title_last.get(safe_title, s.events[-1].ts), s.events[-1].ts)
            if s.project:
                projects[_project_label(s.project)] += 1
        if s.events[0].ts.weekday() >= 5:
            weekend_sessions += 1

        user_events = [e for e in s.events if e.role == "user"]
        span = 0.0
        prev = None
        for e in s.events:
            if prev is not None:
                gap = e.ts - prev
                if gap <= GAP:
                    span += gap.total_seconds()
            prev = e.ts
        active_seconds += span
        if span > longest[0] and not s.is_subagent:
            longest = (span, s)
        first_ts = s.events[0].ts
        months[first_ts.month - 1]["sessions"] += 1
        day_sessions[first_ts.date()].add((s.harness, s.session_id))
        if user_events and (first_event is None or user_events[0].ts < first_event[0]):
            first_event = (user_events[0].ts, label)

        session_tokens = 0
        for e in s.events:
            d = e.ts.date()
            if e.role == "tool":
                total_tools += 1
                if e.tool:
                    tools[tool_group(e.tool)] += 1
                continue
            if e.role == "assistant":
                total_calls += 1
                hs["calls"] += 1
                tok = e.input_tokens + e.output_tokens + e.cache_read_tokens + e.cache_write_tokens + e.reasoning_tokens
                cost = e.cost_usd if e.cost_usd is not None else estimate(e.model, e.input_tokens, e.output_tokens, e.cache_read_tokens, e.cache_write_tokens, e.reasoning_tokens)
                total_in += e.input_tokens
                total_out += e.output_tokens
                total_cr += e.cache_read_tokens
                total_cw += e.cache_write_tokens
                total_reason += e.reasoning_tokens
                total_cost += cost
                session_tokens += tok
                hs["tokens"] += tok
                hs["cost"] += cost
                months[e.ts.month - 1]["tokens"] += tok
                months[e.ts.month - 1]["cost"] += cost
                day_tokens[d] += tok
                if e.model and not INTERNAL_MODELS.search(e.model):
                    name = pretty_model(e.model)
                    ms = m_stats[name]
                    ms["sessions"].add((s.harness, s.session_id))
                    ms["calls"] += 1
                    ms["tokens"] += tok
                    ms["input"] += e.input_tokens + e.cache_read_tokens + e.cache_write_tokens
                    ms["output"] += e.output_tokens + e.reasoning_tokens
                    ms["cache"] += e.cache_read_tokens
                    ms["cost"] += cost
                    ms["raw"][e.model] += 1
                    if price_for(e.model) is None and e.cost_usd is None:
                        ms["priced"] = False
                        if tok:
                            unknown_models[e.model] += tok
        task_tokens[cat] += session_tokens
        if not s.is_subagent:
            task_calls[cat] += sum(1 for e in s.events if e.role == "assistant")

        for e in user_events:
            total_user += 1
            hs["user"] += 1
            d = e.ts.date()
            hours[e.ts.hour] += 1
            weekdays[e.ts.weekday()] += 1
            months[e.ts.month - 1]["user"] += 1
            day_user[d] += 1
            day_harness[d][label] += 1
            if e.ts.hour < 5:
                night_msgs += 1
                night_days.add(d)
                minutes = e.ts.hour * 60 + e.ts.minute
                if latest_night is None or minutes > latest_night[0]:
                    latest_night = (minutes, e.ts, label, cat, title, safe_title)

    active_days = set(day_user)
    streak, streak_from, streak_to = _streak(active_days)

    harness_rows = []
    for key, v in sorted(h_stats.items(), key=lambda kv: (-(kv[1]["user"] + kv[1]["calls"]), kv[0])):
        harness_rows.append({
            "id": key,
            "name": harness_labels.get(key, key),
            "sessions": v["sessions"],
            "messages": v["user"] + v["calls"],
            "user": v["user"],
            "tokens": v["tokens"],
            "cost": round(v["cost"], 2),
        })

    model_rows = []
    for name, v in m_stats.items():
        model_rows.append({
            "name": name,
            "sessions": len(v["sessions"]),
            "calls": v["calls"],
            "tokens": v["tokens"],
            "input": v["input"],
            "output": v["output"],
            "cost": round(v["cost"], 2),
            "priced": v["priced"],
        })
    by_usage = sorted(model_rows, key=lambda r: (-r["calls"], -r["tokens"]))
    by_cost = sorted([r for r in model_rows if r["cost"] > 0], key=lambda r: -r["cost"])

    task_rows = [
        {"key": k, "name": classify.LABELS[k], "sessions": n, "tokens": task_tokens[k], "calls": task_calls[k]}
        for k, n in sorted(tasks.items(), key=lambda kv: (-task_calls[kv[0]], -kv[1]))
    ]
    container = re.compile(r"^(万能问答|侧边对话|杂问\w*|问答|对话|聊天|新会话|新对话|你好|hello|hi|untitled|new chat|定时任务|办公|测试)$", re.I)
    candidates = [k for k in title_count if not container.match(k.strip()) and len(re.sub(r"××|\W", "", k)) >= 4]
    examples = sorted(candidates, key=lambda k: (-title_count[k], -title_last[k].timestamp()))[:5]
    task_examples = [{"safe": k, "raw": title_raw[k], "count": title_count[k], "cat": title_cat[k]} for k in examples]
    tool_rows = [{"name": k, "count": n} for k, n in tools.most_common(8)]

    busiest = None
    if day_user:
        bd = max(day_user, key=lambda d: (day_user[d], day_tokens[d]))
        busiest = {
            "date": _fmt_day(bd),
            "weekday": bd.weekday(),
            "user": day_user[bd],
            "tokens": day_tokens[bd],
            "sessions": len(day_sessions.get(bd, ())),
            "harness": day_harness[bd].most_common(1)[0][0] if day_harness[bd] else "",
        }
    token_day = None
    if day_tokens:
        td = max(day_tokens, key=lambda d: day_tokens[d])
        token_day = {"date": _fmt_day(td), "tokens": day_tokens[td]}

    night = None
    if latest_night:
        _, ts, label, cat_label, night_title, night_safe = latest_night
        night = {"date": _fmt_day(ts.date()), "time": f"{ts:%H:%M}", "harness": label, "task": cat_label, "safe": night_safe, "title": night_title[:40]}

    peak_hour = max(range(24), key=lambda h: hours[h]) if total_user else 0
    peak_month = max(range(12), key=lambda m: (months[m]["user"], months[m]["tokens"])) if picked else 0
    peak_weekday = max(range(7), key=lambda w: weekdays[w]) if total_user else 0

    keywords = classify.extract_keywords(all_texts, sensitive)
    main_sessions = max(len(picked) - subagents, 1)
    top_projects = [{"name": k, "sessions": n} for k, n in projects.most_common(5) if k]

    total_tokens = total_in + total_out + total_cr + total_cw + total_reason

    totals = {
        "sessions": len(picked),
        "main_sessions": len(picked) - subagents,
        "subagents": subagents,
        "user_messages": total_user,
        "model_calls": total_calls,
        "messages": total_user + total_calls,
        "tool_calls": total_tools,
        "tokens": total_tokens,
        "input_tokens": total_in,
        "output_tokens": total_out + total_reason,
        "cache_read_tokens": total_cr,
        "cache_write_tokens": total_cw,
        "cost_usd": round(total_cost, 2),
        "cost_cny": round(total_cost * USD_CNY),
        "active_days": len(active_days),
        "active_hours": round(active_seconds / 3600, 1),
        "harnesses": len(harness_rows),
        "models": len(model_rows),
        "projects": len(projects),
        "streak": streak,
        "streak_from": streak_from,
        "streak_to": streak_to,
        "night_days": len(night_days),
        "night_messages": night_msgs,
        "weekend_sessions": weekend_sessions,
        "lines_added": lines_added,
        "lines_removed": lines_removed,
    }

    first = None
    if first_event:
        ts, label = first_event
        first = {"date": _fmt_day(ts.date()), "time": _fmt_time(ts), "harness": label}

    longest_session = None
    if longest[1] is not None:
        ls = longest[1]
        longest_session = {
            "hours": round(longest[0] / 3600, 1),
            "date": _fmt_day(ls.events[0].ts.date()),
            "messages": sum(1 for e in ls.events if e.role in ("user", "assistant")),
            "harness": harness_labels.get(ls.harness, ls.harness),
        }

    report = {
        "year": year,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "detected": [harness_labels.get(d, d) for d in detected],
        "totals": totals,
        "harnesses": harness_rows,
        "models": by_usage[:8],
        "models_by_cost": by_cost[:6],
        "unknown_price_models": len(unknown_models),
        "tasks": task_rows,
        "task_examples": task_examples,
        "tools": tool_rows,
        "hours": hours,
        "days": _day_levels(day_user, year),
        "weekdays": weekdays,
        "peak_hour": peak_hour,
        "peak_weekday": peak_weekday,
        "months": [{"m": i + 1, **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in months[i].items()}} for i in range(12)],
        "peak_month": peak_month + 1,
        "busiest_day": busiest,
        "token_day": token_day,
        "latest_night": night,
        "first": first,
        "longest_session": longest_session,
        "keywords": keywords,
        "projects": top_projects,
        "usd_cny": USD_CNY,
        "scope": {
            "local_start": _fmt_day(local_start.date()) if local_start else "",
            "include_cloud": include_cloud,
            "cloud_trimmed_days": len(cloud_trimmed_days),
            "cloud_harnesses": sorted({harness_labels.get(x.harness, x.harness) for x in sessions if x.synced}),
        },
    }
    report["persona"] = build_persona(report)
    report["fingerprint"] = hashlib.sha1(f"{year}-{total_user}-{total_tokens}".encode()).hexdigest()[:8]
    return report
