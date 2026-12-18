"""Synthetic sample sessions for previews and README screenshots. Nothing here is real usage."""

from __future__ import annotations

import random
from datetime import datetime, timedelta

from .model import Event, Session

HARNESSES = [
    ("claude-code", 0.46, ["claude-opus-4-6", "claude-sonnet-4-6", "claude-haiku-4-5"]),
    ("codex", 0.22, ["gpt-5.2-codex", "gpt-5.1-codex-mini"]),
    ("cursor", 0.16, ["claude-sonnet-4-6", "gpt-5.2", "composer-1"]),
    ("gemini-cli", 0.09, ["gemini-3-pro", "gemini-2.5-flash"]),
    ("copilot-cli", 0.07, ["gpt-5.1", "claude-sonnet-4-6"]),
]

TITLES = [
    "修复登录页报错", "给订单接口加分页", "重构支付模块", "写用户服务的单元测试", "排查线上内存泄漏",
    "部署到 staging 环境", "把周报整理成文档", "解释一下这段正则", "优化首页加载性能", "给 README 补安装说明",
    "做一个数据看板", "调研向量数据库选型", "改 prompt 让回答更简洁", "配置 CI 流水线", "评审这个 PR",
    "迁移到新版 SDK", "写一个爬虫脚本", "设计深色模式配色", "翻译产品文档", "每天 9 点汇总告警",
]
TOOLS = ["Bash", "Edit", "Read", "Write", "Grep", "WebSearch", "TodoWrite", "Task"]


def demo_sessions(year: int, seed: int = 2026) -> list[Session]:
    """Build a believable year of fake sessions with a fixed seed."""
    rnd = random.Random(seed)
    tz = datetime.now().astimezone().tzinfo
    sessions: list[Session] = []
    start = datetime(year, 1, 6, tzinfo=tz)
    for n in range(420):
        r, acc = rnd.random(), 0.0
        for hid, w, models in HARNESSES:
            acc += w
            if r <= acc:
                break
        day = start + timedelta(days=int(rnd.betavariate(2.2, 1.6) * 340))
        hour = rnd.choices(range(24), weights=[2, 1, 1, 0.5, 0.3, 0.2, 0.3, 1, 3, 6, 8, 8, 5, 6, 8, 9, 9, 8, 6, 5, 6, 7, 6, 4])[0]
        t = day.replace(hour=hour, minute=rnd.randrange(60))
        title = rnd.choice(TITLES)
        s = Session(harness=hid, session_id=f"demo-{n}", title=title, project=f"/demo/{rnd.choice(['shop-api', 'web-app', 'data-pipeline', 'docs'])}")
        for _ in range(rnd.randint(2, 14)):
            s.events.append(Event(ts=t, role="user"))
            for _ in range(rnd.randint(2, 18)):
                t += timedelta(seconds=rnd.randint(8, 90))
                model = rnd.choice(models)
                s.events.append(Event(ts=t, role="assistant", model=model, input_tokens=rnd.randint(200, 4000), output_tokens=rnd.randint(150, 2500), cache_read_tokens=rnd.randint(20000, 120000), cache_write_tokens=rnd.randint(0, 9000)))
                if rnd.random() < 0.8:
                    tool = rnd.choice(TOOLS if "修复" not in title else ["Edit", "Bash", "Read"])
                    s.events.append(Event(ts=t, role="tool", tool=tool))
            t += timedelta(minutes=rnd.randint(1, 25))
        sessions.append(s)
    return sessions
