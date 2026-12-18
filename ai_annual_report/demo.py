"""Synthetic sample sessions for previews and README screenshots. Nothing here is real usage."""

from __future__ import annotations

import random
from datetime import datetime, timedelta

from .model import Event, Session

HARNESSES = [
    ("claude-code", 0.46, ["claude-opus-5-5", "claude-opus-5-5", "claude-fable-5-2", "claude-sonnet-5-5", "claude-haiku-5-5"]),
    ("codex", 0.22, ["gpt-6-codex", "gpt-6"]),
    ("cursor", 0.16, ["claude-opus-5-5", "gpt-6", "composer-2"]),
    ("gemini-cli", 0.09, ["gemini-3-pro", "gemini-3-flash"]),
    ("copilot-cli", 0.07, ["gpt-6", "claude-sonnet-5-5"]),
]

TITLES = {
    "zh": [
        "修复登录页报错", "给订单接口加分页", "重构支付模块", "写用户服务的单元测试", "排查线上内存泄漏",
        "部署到 staging 环境", "把周报整理成文档", "解释一下这段正则", "优化首页加载性能", "给 README 补安装说明",
        "做一个数据看板", "调研向量数据库选型", "改 prompt 让回答更简洁", "配置 CI 流水线", "评审这个 PR",
        "迁移到新版 SDK", "写一个爬虫脚本", "设计深色模式配色", "翻译产品文档", "每天 9 点汇总告警",
    ],
    "ja": [
        "ログイン画面のエラーを修正", "注文 API にページングを追加", "決済モジュールをリファクタ", "ユーザーサービスの単体テスト", "本番のメモリリーク調査",
        "staging 環境にデプロイ", "週報をドキュメントにまとめる", "この正規表現を解説して", "トップページの表示を高速化", "README にインストール手順を追加",
        "データダッシュボードを作る", "ベクトル DB の選定調査", "prompt を調整して回答を簡潔に", "CI パイプラインを設定", "この PR をレビュー",
        "新しい SDK に移行", "クローラースクリプトを書く", "ダークモードの配色を設計", "製品ドキュメントを翻訳", "毎朝 9 時にアラートを集計",
    ],
    "en": [
        "Fix login page error", "Add pagination to orders API", "Refactor payment module", "Write unit tests for user service", "Debug prod memory leak",
        "Deploy to staging", "Turn weekly notes into a doc", "Explain this regex", "Speed up homepage load", "Add install steps to README",
        "Build a data dashboard", "Research vector database options", "Tune the prompt for shorter answers", "Set up CI pipeline", "Review this PR",
        "Migrate to the new SDK", "Write a scraper script", "Design dark mode palette", "Translate product docs", "Summarize alerts at 9am daily",
    ],
}
TOOLS = ["Bash", "Edit", "Read", "Write", "Grep", "WebSearch", "TodoWrite", "Task"]


def demo_sessions(year: int, seed: int = 2026, lang: str = "zh") -> list[Session]:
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
        idx = rnd.randrange(len(TITLES["zh"]))
        title = TITLES.get(lang, TITLES["en"])[idx]
        s = Session(harness=hid, session_id=f"demo-{n}", title=title, project=f"/demo/{rnd.choice(['shop-api', 'web-app', 'data-pipeline', 'docs'])}")
        for _ in range(rnd.randint(2, 14)):
            s.events.append(Event(ts=t, role="user"))
            for _ in range(rnd.randint(2, 18)):
                t += timedelta(seconds=rnd.randint(8, 90))
                model = rnd.choice(models)
                s.events.append(Event(ts=t, role="assistant", model=model, input_tokens=rnd.randint(200, 4000), output_tokens=rnd.randint(150, 2500), cache_read_tokens=rnd.randint(20000, 120000), cache_write_tokens=rnd.randint(0, 9000)))
                if rnd.random() < 0.8:
                    tool = rnd.choice(TOOLS if idx != 0 else ["Edit", "Bash", "Read"])
                    s.events.append(Event(ts=t, role="tool", tool=tool))
            t += timedelta(minutes=rnd.randint(1, 25))
        sessions.append(s)
    return sessions
