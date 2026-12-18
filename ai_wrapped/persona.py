"""Rule-based "AI persona" tags and the emotional NetEase-style copy for each card."""

from __future__ import annotations


def _pct(a: float, b: float) -> float:
    return a / b if b else 0.0


def _wan(n: float) -> str:
    if n >= 1e8:
        return f"{n / 1e8:.1f} 亿"
    if n >= 1e4:
        return f"{n / 1e4:.1f} 万"
    return f"{int(n)}"


PERSONAS = [
    ("night", "深夜赛博修仙者", "白天上班，夜里渡劫。你的灵感只在凌晨显灵，AI 是你唯一的守夜人。"),
    ("boss", "全自动包工头", "你动嘴，AI 跑腿。一句话下去，几十个工具调用应声而起，你只负责点头。"),
    ("multi", "多线程海王", "Claude、Codex、Cursor…你从不把鸡蛋放在一个篮子里，每个 AI 都以为自己是你的唯一。"),
    ("marathon", "马拉松选手", "一个会话能从早聊到晚，上下文塞满了又压缩，压缩完接着聊。你和 AI 都不知道什么叫收工。"),
    ("weekend", "周末加班侠", "别人的周末是躺平，你的周末是和 AI 结对编程。休息日的灵感，最不讲道理。"),
    ("bughunter", "Bug 猎人", "报错就是你的猎物，traceback 是你的地图。这一年你和 AI 一起，抓了不知道多少只虫。"),
    ("builder", "造物主", "从零到一是你的日常。新功能、新脚本、新页面，你和 AI 一起把想法捏成了现实。"),
    ("rich", "Token 富豪", "别人按条数省着用，你按亿计算往里烧。如果 token 是钱，你已经财富自由了——给 AI 公司。"),
    ("allday", "全年无休打工人", "周末？假期？不存在的。你和 AI 的连续出勤记录，比你的考勤还漂亮。"),
    ("steady", "AI 共生体", "不疯魔也不冷淡，AI 已经长进了你的工作流。离开它一天，你会觉得手里少了点什么。"),
]


def build_persona(r: dict) -> dict:
    """Score persona archetypes from aggregate behaviour and write the per-card copy."""
    t = r["totals"]
    user = max(t["user_messages"], 1)
    night_ratio = _pct(t["night_messages"], user) + _pct(sum(r["hours"][22:24]), user) * 0.5
    tool_ratio = _pct(t["tool_calls"], user)
    real_tasks = [k for k in r["tasks"] if k["key"] not in ("auto", "other")] or r["tasks"]
    top_task = real_tasks[0]["key"] if real_tasks else "other"
    score = {
        "night": night_ratio * 4,
        "boss": min(tool_ratio / 12, 2.0),
        "multi": max(0, t["harnesses"] - 2) * 0.45,
        "marathon": min((r.get("longest_session") or {}).get("hours", 0) / 6, 1.8),
        "weekend": _pct(t["weekend_sessions"], max(t["main_sessions"], 1)) * 3.5,
        "bughunter": 1.0 if top_task == "bugfix" else 0,
        "builder": 0.9 if top_task == "feature" else 0,
        "rich": 1.6 if t["tokens"] > 2e9 else (1.0 if t["tokens"] > 5e8 else 0),
        "allday": 1.3 if t["streak"] >= 30 else (0.8 if t["streak"] >= 14 else 0),
        "steady": 0.5,
    }
    ranked = sorted(PERSONAS, key=lambda p: -score[p[0]])
    main = ranked[0]
    tags = [p[1] for p in ranked[1:4] if score[p[0]] > 0.4]

    copy: dict[str, str] = {}
    hz = r["harnesses"]
    if hz:
        top = hz[0]
        share = _pct(top["messages"], max(sum(h["messages"] for h in hz), 1))
        if len(hz) == 1:
            copy["harness"] = f"一整年只认 {top['name']} 一个，你是 AI 界的专一模范。"
        elif share > 0.8:
            copy["harness"] = f"{top['name']} 拿走了你 {share:.0%} 的心，其他 AI 只能当备胎。"
        else:
            copy["harness"] = f"你在 {len(hz)} 个 AI 之间反复横跳，{top['name']} 只是暂时领先。"
    ms = r["models"]
    if ms:
        copy["model"] = f"你和 {ms[0]['name']} 一共说了 {_wan(ms[0]['calls'])} 轮话，它大概比你同事更懂你。"
    cny = t["cost_cny"]
    coffee = cny / 9.9
    if cny >= 50000:
        copy["cost"] = f"够买 {coffee:,.0f} 杯咖啡，或者一辆小车。还好大部分是订阅价，不然钱包已经报警。"
    elif cny >= 3000:
        copy["cost"] = f"相当于 {coffee:,.0f} 杯 9.9 的咖啡。订阅费，是你今年最值的一笔投资。"
    elif cny > 0:
        copy["cost"] = f"约等于 {max(coffee, 1):,.0f} 杯咖啡钱。精打细算，你是 AI 圈的勤俭持家型选手。"
    else:
        copy["cost"] = "按 API 价格估不出钱——要么白嫖有方，要么数据藏得太深。"
    if r["tasks"]:
        tk = real_tasks[0]
        lines = {
            "code": "改文件、跑命令、再改文件——这一年 AI 替你敲下的代码，比你自己敲的还多。",
            "bugfix": "报错一来，你第一反应不是 Google，而是把 traceback 丢给 AI。",
            "feature": "想法到代码之间，只隔着一句「帮我写一个」。",
            "refactor": "你对代码有洁癖，AI 是你最勤快的保洁阿姨。",
            "review": "你让 AI 当了一整年的 code reviewer，它从不嫌你的 PR 大。",
            "test": "你和 AI 一起写的测试，比你自己愿意写的多得多。",
            "devops": "线上一有风吹草动，你就拉着 AI 一起值班。",
            "data": "数字会说话，而 AI 是你的翻译官。",
            "docs": "文档、总结、周报——AI 替你写下了这一年。",
            "learn": "「这是什么意思」「能不能」「有没有」——你问了无数个问题，AI 是你最有耐心的老师。",
            "git": "commit、rebase、解冲突，Git 的苦活累活全交给了 AI。",
            "ui": "像素级的执着，你和 AI 一起调了无数遍样式。",
            "writing": "你的文字，有一半经过了 AI 的手。",
            "research": "你把 AI 当成了随身研究员，什么都要先查个明白。",
            "config": "配环境这种脏活，你终于不用一个人扛了。",
            "other": "你找 AI 做的事五花八门，很难用一个词概括。",
            "pm": "工单、进展、标完成——你把项目管理的苦活交给了 AI，自己只看结果。",
            "agent": "你不只是用 AI，你还在调教 AI。prompt 改了一版又一版，A/B 跑了一轮又一轮。",
            "auto": "你最常做的事，是让 AI 自己去干活——定时任务和别的 agent 替你开了最多的会话。",
        }
        copy["task"] = lines.get(tk["key"], lines["other"])
    ph = r["peak_hour"]
    if ph < 5:
        copy["hour"] = f"凌晨 {ph} 点是你最活跃的时刻。别人在做梦，你在和 AI 改 bug。"
    elif ph < 9:
        copy["hour"] = f"早上 {ph} 点就开工，你比闹钟还准时。"
    elif ph < 12:
        copy["hour"] = f"上午 {ph} 点，咖啡刚下肚，你和 AI 状态最好。"
    elif ph < 14:
        copy["hour"] = f"{ph} 点最活跃——连午饭时间都在和 AI 说话。"
    elif ph < 19:
        copy["hour"] = f"下午 {ph - 12} 点是你的黄金时段，标准打工人作息。"
    else:
        copy["hour"] = f"晚上 {ph - 12} 点最忙，下班才是你和 AI 真正的约会时间。"
    n = r.get("latest_night")
    if n:
        copy["night"] = f"这一年有 {t['night_days']} 个夜晚，你和 AI 一起熬过了零点。"
    else:
        copy["night"] = "今年你从没在凌晨找过 AI。作息健康，值得表扬。"
    b = r.get("busiest_day")
    if b:
        copy["busy"] = f"那天你一共开了 {b['sessions']} 个会话。那天，到底发生了什么？"
    pm = r["peak_month"]
    copy["month"] = f"{pm} 月是你的 AI 巅峰月。那个月，你大概在赶一个很重要的东西。"
    lsn = r.get("longest_session") or {}
    if lsn.get("hours", 0) >= 3:
        copy["habit"] = f"你最长的一次对话持续了 {lsn['hours']} 小时。AI 不会累，但你应该会。"
    elif t["subagents"]:
        copy["habit"] = f"你派出过 {t['subagents']} 个子代理替你跑腿，自己只负责发号施令。"
    else:
        copy["habit"] = "你和 AI 之间，不需要客套。"
    books = t["tokens"] / 1_000_000
    if books >= 1:
        copy["tokens"] = f"相当于把《红楼梦》来回读了 {books:,.0f} 遍。"
    else:
        copy["tokens"] = f"相当于读了 {books * 100:.0f}% 本《红楼梦》。"
    sc = r.get("scope") or {}
    since = f"从 {sc['local_start']} 到现在" if sc.get("cloud_trimmed_days") and not sc.get("include_cloud") else "这一年"
    copy["days"] = f"{since}，你有 {t['active_days']} 天在和 AI 说话，最长连续 {t['streak']} 天没断过。"

    return {
        "key": main[0],
        "title": main[1],
        "desc": main[2],
        "tags": tags,
        "copy": copy,
    }
