"""Rule-based "AI persona" tags and the emotional NetEase-style copy for each card, in zh, ja and en."""

from __future__ import annotations

from datetime import date

LANGS = ("zh", "ja", "en")
USD_JPY = 155
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _pct(a: float, b: float) -> float:
    return a / b if b else 0.0


def big(n: float, lang: str) -> str:
    """Format a large count the way each language reads it aloud."""
    if lang == "en":
        for div, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
            if n >= div:
                return f"{n / div:.1f}{unit}"
        return f"{int(n):,}"
    yi = "亿" if lang == "zh" else "億"
    if n >= 1e8:
        return f"{n / 1e8:.1f}{yi}"
    if n >= 1e4:
        return f"{n / 1e4:.1f}万"
    return f"{int(n):,}"


def day(iso: str, lang: str) -> str:
    """Format an ISO date as month and day for the given language."""
    if not iso:
        return ""
    d = date.fromisoformat(iso)
    return f"{MONTHS_EN[d.month - 1]} {d.day}" if lang == "en" else f"{d.month}月{d.day}日"


PERSONAS = {
    "night": {
        "zh": ("深夜赛博修仙者", "白天上班，夜里渡劫。你的灵感只在凌晨显灵，AI 是你唯一的守夜人。"),
        "ja": ("深夜のサイバー修行者", "昼は仕事、夜は修行。ひらめきは決まって午前零時を過ぎてから。AI だけが夜通し付き合ってくれる。"),
        "en": ("Midnight Cyber Monk", "Office by day, enlightenment by night. Your best ideas show up after midnight, and AI is the only one still awake."),
    },
    "boss": {
        "zh": ("全自动包工头", "你动嘴，AI 跑腿。一句话下去，几十个工具调用应声而起，你只负责点头。"),
        "ja": ("全自動の現場監督", "口を出すのはあなた、手を動かすのは AI。ひと言で何十ものツールが動き出し、あなたはうなずくだけ。"),
        "en": ("Fully Automated Foreman", "You talk, AI runs. One sentence and dozens of tool calls spring to life. Your job is to nod."),
    },
    "multi": {
        "zh": ("多线程海王", "Claude、Codex、Cursor…你从不把鸡蛋放在一个篮子里，每个 AI 都以为自己是你的唯一。"),
        "ja": ("マルチスレッドな浮気性", "Claude、Codex、Cursor…卵はひとつのカゴに盛らない主義。どの AI も自分が本命だと思っている。"),
        "en": ("Multithreaded Heartbreaker", "Claude, Codex, Cursor… you never put all your eggs in one basket, and every AI thinks it's the only one."),
    },
    "marathon": {
        "zh": ("马拉松选手", "一个会话能从早聊到晚，上下文塞满了又压缩，压缩完接着聊。你和 AI 都不知道什么叫收工。"),
        "ja": ("マラソンランナー", "ひとつの会話が朝から晩まで。コンテキストが溢れたら圧縮して、また続ける。あなたも AI も終業を知らない。"),
        "en": ("Marathon Runner", "One session from sunrise to sunset. Context fills up, gets compacted, and you keep going. Neither of you knows how to clock out."),
    },
    "weekend": {
        "zh": ("周末加班侠", "别人的周末是躺平，你的周末是和 AI 结对编程。休息日的灵感，最不讲道理。"),
        "ja": ("週末出勤ヒーロー", "みんなの週末はゴロゴロ、あなたの週末は AI とペアプロ。休日のひらめきほど容赦ないものはない。"),
        "en": ("Weekend Warrior", "Other people rest on weekends. You pair-program with AI. Days off are when the ideas refuse to wait."),
    },
    "bughunter": {
        "zh": ("Bug 猎人", "报错就是你的猎物，traceback 是你的地图。这一年你和 AI 一起，抓了不知道多少只虫。"),
        "ja": ("バグハンター", "エラーが獲物、traceback が地図。この一年、AI と一緒に数え切れないほどの虫を捕まえた。"),
        "en": ("Bug Hunter", "Errors are your prey and tracebacks your map. This year you and AI caught more bugs than anyone can count."),
    },
    "builder": {
        "zh": ("造物主", "从零到一是你的日常。新功能、新脚本、新页面，你和 AI 一起把想法捏成了现实。"),
        "ja": ("創造主", "ゼロからイチが日常。新機能、新スクリプト、新ページ。AI と一緒にアイデアを形にしてきた。"),
        "en": ("The Maker", "Zero to one is your daily routine. Features, scripts, pages: you and AI turned ideas into things."),
    },
    "rich": {
        "zh": ("Token 富豪", "别人按条数省着用，你按亿计算往里烧。如果 token 是钱，你已经财富自由了——给 AI 公司。"),
        "ja": ("トークン長者", "みんなが一通ずつ節約する中、あなたは億単位で燃やしている。トークンがお金なら、もう富豪だ——AI 会社にとって。"),
        "en": ("Token Tycoon", "Others ration their messages. You burn tokens by the billion. If tokens were money, you'd have made someone rich: the AI company."),
    },
    "allday": {
        "zh": ("全年无休打工人", "周末？假期？不存在的。你和 AI 的连续出勤记录，比你的考勤还漂亮。"),
        "ja": ("年中無休の働き者", "週末？休暇？知らない言葉だ。AI との連続出勤記録は、勤怠表よりもきれい。"),
        "en": ("Never Off the Clock", "Weekends? Holidays? Never heard of them. Your AI attendance streak beats your actual timesheet."),
    },
    "steady": {
        "zh": ("AI 共生体", "不疯魔也不冷淡，AI 已经长进了你的工作流。离开它一天，你会觉得手里少了点什么。"),
        "ja": ("AI 共生体", "熱狂でも冷淡でもなく、AI はすっかり仕事の一部になった。一日離れると、何かが足りない気がする。"),
        "en": ("AI Symbiote", "Not obsessed, not indifferent. AI has grown into your workflow. A day without it feels like something's missing."),
    },
}

TASK_LINES = {
    "code": {"zh": "改文件、跑命令、再改文件——这一年 AI 替你敲下的代码，比你自己敲的还多。", "ja": "ファイルを直し、コマンドを走らせ、また直す。この一年、AI が書いたコードはあなたが書いた量より多い。", "en": "Edit, run, edit again. This year AI typed more of your code than you did."},
    "bugfix": {"zh": "报错一来，你第一反应不是 Google，而是把 traceback 丢给 AI。", "ja": "エラーが出たら、まず Google じゃなく AI に traceback を投げる。", "en": "When something breaks, you don't Google it. You paste the traceback to AI."},
    "feature": {"zh": "想法到代码之间，只隔着一句「帮我写一个」。", "ja": "アイデアとコードの間にあるのは「これ作って」のひと言だけ。", "en": "Between an idea and the code there's only one sentence: \"build me this.\""},
    "refactor": {"zh": "你对代码有洁癖，AI 是你最勤快的保洁阿姨。", "ja": "コードにうるさいあなたにとって、AI は一番働き者のお掃除係。", "en": "You're a neat freak about code, and AI is your most diligent cleaner."},
    "review": {"zh": "你让 AI 当了一整年的 code reviewer，它从不嫌你的 PR 大。", "ja": "一年中 AI にコードレビューを任せた。PR が大きくても文句ひとつ言わない。", "en": "AI was your code reviewer all year and never once complained your PR was too big."},
    "test": {"zh": "你和 AI 一起写的测试，比你自己愿意写的多得多。", "ja": "AI と書いたテストは、自分から書く気になった量よりずっと多い。", "en": "You wrote far more tests with AI than you'd ever write on your own."},
    "devops": {"zh": "线上一有风吹草动，你就拉着 AI 一起值班。", "ja": "本番で何か起きれば、AI を連れて当番に入る。", "en": "At the first sign of trouble in prod, you pull AI onto the on-call shift."},
    "data": {"zh": "数字会说话，而 AI 是你的翻译官。", "ja": "数字は語る。AI はその通訳だ。", "en": "Numbers talk, and AI is your interpreter."},
    "docs": {"zh": "文档、总结、周报——AI 替你写下了这一年。", "ja": "ドキュメント、まとめ、週報。この一年を書き留めたのは AI だった。", "en": "Docs, summaries, weekly reports: AI wrote down your year."},
    "learn": {"zh": "「这是什么意思」「能不能」「有没有」——你问了无数个问题，AI 是你最有耐心的老师。", "ja": "「これどういう意味？」「できる？」数え切れない質問に、AI は一番辛抱強い先生だった。", "en": "\"What does this mean?\" \"Can it…?\" Countless questions, and AI was your most patient teacher."},
    "git": {"zh": "commit、rebase、解冲突，Git 的苦活累活全交给了 AI。", "ja": "commit、rebase、コンフリクト解消。Git の面倒ごとは全部 AI 任せ。", "en": "Commits, rebases, merge conflicts: all the Git grunt work went to AI."},
    "ui": {"zh": "像素级的执着，你和 AI 一起调了无数遍样式。", "ja": "ピクセル単位のこだわりで、AI と何度もスタイルを調整した。", "en": "Pixel-perfect obsession: you and AI tweaked styles more times than you can count."},
    "writing": {"zh": "你的文字，有一半经过了 AI 的手。", "ja": "あなたの文章の半分は、AI の手を通っている。", "en": "Half of your writing passed through AI's hands."},
    "research": {"zh": "你把 AI 当成了随身研究员，什么都要先查个明白。", "ja": "AI を専属リサーチャーにして、何でもまず調べ尽くす。", "en": "AI became your personal researcher. Nothing gets decided before it's looked up."},
    "config": {"zh": "配环境这种脏活，你终于不用一个人扛了。", "ja": "環境構築という汚れ仕事を、もう一人で抱えなくていい。", "en": "Setting up environments is dirty work, and you no longer do it alone."},
    "pm": {"zh": "工单、进展、标完成——你把项目管理的苦活交给了 AI，自己只看结果。", "ja": "チケット、進捗、完了チェック。プロジェクト管理の雑務は AI に任せて、結果だけ見る。", "en": "Tickets, status updates, marking things done: AI handles the project busywork, you look at results."},
    "agent": {"zh": "你不只是用 AI，你还在调教 AI。prompt 改了一版又一版，A/B 跑了一轮又一轮。", "ja": "AI を使うだけじゃなく、AI を育てている。プロンプトを何版も直し、A/B を何周も回した。", "en": "You don't just use AI, you train it. Prompt after prompt, A/B test after A/B test."},
    "auto": {"zh": "你最常做的事，是让 AI 自己去干活——定时任务和别的 agent 替你开了最多的会话。", "ja": "一番多いのは、AI に勝手に働いてもらうこと。定期タスクや他のエージェントが一番多くの会話を開いた。", "en": "Your favorite move: letting AI work on its own. Scheduled jobs and other agents opened the most sessions."},
    "other": {"zh": "你找 AI 做的事五花八门，很难用一个词概括。", "ja": "AI に頼むことは多種多様で、ひと言ではまとめられない。", "en": "You ask AI for so many different things that no single word sums it up."},
}


def _copy(r: dict, lang: str, real_tasks: list) -> dict:
    t = r["totals"]
    c: dict[str, str] = {}
    hz = r["harnesses"]
    if hz:
        top = hz[0]
        share = _pct(top["messages"], max(sum(h["messages"] for h in hz), 1))
        n = top["name"]
        if len(hz) == 1:
            c["harness"] = {"zh": f"一整年只认 {n} 一个，你是 AI 界的专一模范。", "ja": f"一年中 {n} ひと筋。AI 界の一途な模範生。", "en": f"A whole year with {n} and nobody else. A model of loyalty."}[lang]
        elif share > 0.8:
            c["harness"] = {"zh": f"{n} 拿走了你 {share:.0%} 的心，其他 AI 只能当备胎。", "ja": f"{n} があなたの心の {share:.0%} を独占。他の AI は二番手止まり。", "en": f"{n} took {share:.0%} of your heart. Every other AI is a backup."}[lang]
        else:
            c["harness"] = {"zh": f"你在 {len(hz)} 个 AI 之间反复横跳，{n} 只是暂时领先。", "ja": f"{len(hz)} つの AI を行ったり来たり。{n} は今のところリードしているだけ。", "en": f"You bounced between {len(hz)} AIs. {n} is only ahead for now."}[lang]
    ms = r["models"]
    if ms:
        m, k = ms[0]["name"], big(ms[0]["calls"], lang)
        c["model"] = {"zh": f"你和 {m} 一共说了 {k} 轮话，它大概比你同事更懂你。", "ja": f"{m} とは {k} 往復も話した。たぶん同僚よりあなたを分かっている。", "en": f"You and {m} went back and forth {k} times. It probably knows you better than your coworkers."}[lang]
    usd = t["cost_usd"]
    if lang == "zh":
        cups = t["cost_cny"] / 9.9
        if usd <= 0:
            c["cost"] = "按 API 价格估不出钱——要么白嫖有方，要么数据藏得太深。"
        elif cups >= 5000:
            c["cost"] = f"够买 {cups:,.0f} 杯咖啡，或者一辆小车。还好大部分是订阅价，不然钱包已经报警。"
        elif cups >= 300:
            c["cost"] = f"相当于 {cups:,.0f} 杯 9.9 的咖啡。订阅费，是你今年最值的一笔投资。"
        else:
            c["cost"] = f"约等于 {max(cups, 1):,.0f} 杯咖啡钱。精打细算，你是 AI 圈的勤俭持家型选手。"
    elif lang == "ja":
        cups = usd * USD_JPY / 500
        c["cost"] = "API 価格では見積もれなかった。タダ乗りの達人か、データが深く隠れているか。" if usd <= 0 else f"500 円のコーヒー {max(cups, 1):,.0f} 杯分。サブスク代は、今年いちばん元が取れた投資だ。"
    else:
        cups = usd / 5
        c["cost"] = "Couldn't put a price on it. Either you're a free-tier master or the data is hiding." if usd <= 0 else f"That's {max(cups, 1):,.0f} five-dollar lattes. Your subscription was the best deal you made all year."
    if r["tasks"]:
        key = real_tasks[0]["key"]
        c["task"] = TASK_LINES.get(key, TASK_LINES["other"])[lang]
    ph = r["peak_hour"]
    if lang == "zh":
        c["hour"] = (f"凌晨 {ph} 点是你最活跃的时刻。别人在做梦，你在和 AI 改 bug。" if ph < 5 else f"早上 {ph} 点就开工，你比闹钟还准时。" if ph < 9 else f"上午 {ph} 点，咖啡刚下肚，你和 AI 状态最好。" if ph < 12 else f"{ph} 点最活跃——连午饭时间都在和 AI 说话。" if ph < 14 else f"下午 {ph - 12} 点是你的黄金时段，标准打工人作息。" if ph < 19 else f"晚上 {ph - 12} 点最忙，下班才是你和 AI 真正的约会时间。")
    elif lang == "ja":
        c["hour"] = (f"深夜 {ph} 時が一番アクティブ。みんなが夢を見ている間、あなたは AI とバグを直している。" if ph < 5 else f"朝 {ph} 時から始動。目覚ましより正確だ。" if ph < 9 else f"午前 {ph} 時、コーヒーを一杯飲んだら AI との絶好調タイム。" if ph < 12 else f"{ph} 時が一番アクティブ。昼休みも AI と話している。" if ph < 14 else f"午後 {ph} 時がゴールデンタイム。模範的な会社員リズム。" if ph < 19 else f"夜 {ph} 時が一番忙しい。退勤後こそ AI との本当のデート時間。")
    else:
        c["hour"] = (f"{ph} a.m. is your peak. Everyone else is dreaming; you're fixing bugs with AI." if ph < 5 else f"Starting at {ph} a.m. You're more punctual than your alarm." if ph < 9 else f"{ph} a.m., first coffee down, you and AI at your sharpest." if ph < 12 else f"Peak at {ph}:00. Even lunch is spent talking to AI." if ph < 14 else f"{ph - 12} p.m. is your golden hour. Textbook office rhythm." if ph < 19 else f"{ph - 12} p.m. is your busiest. After work is when you and AI really meet.")
    nd = t["night_days"]
    if r.get("latest_night"):
        c["night"] = {"zh": f"这一年有 {nd} 个夜晚，你和 AI 一起熬过了零点。", "ja": f"この一年、{nd} 回も AI と一緒に午前零時を越えた。", "en": f"On {nd} nights this year, you and AI stayed up past midnight."}[lang]
    else:
        c["night"] = {"zh": "今年你从没在凌晨找过 AI。作息健康，值得表扬。", "ja": "今年は一度も深夜に AI を呼ばなかった。健康的な生活、えらい。", "en": "Not once did you call on AI after midnight. Healthy habits, well done."}[lang]
    b = r.get("busiest_day")
    if b:
        c["busy"] = {"zh": f"那天你一共开了 {b['sessions']} 个会话。那天，到底发生了什么？", "ja": f"その日は {b['sessions']} 個の会話を開いた。いったい何があったのか。", "en": f"You opened {b['sessions']} sessions that day. What on earth happened?"}[lang]
    pm = r["peak_month"]
    c["month"] = {"zh": f"{pm} 月是你的 AI 巅峰月。那个月，你大概在赶一个很重要的东西。", "ja": f"{pm} 月が AI のピーク。きっと何か大事なものに追われていた。", "en": f"{MONTHS_EN[pm - 1]} was your AI peak. You were probably racing to ship something big."}[lang]
    lsn = r.get("longest_session") or {}
    if lsn.get("hours", 0) >= 3:
        h = lsn["hours"]
        c["habit"] = {"zh": f"你最长的一次对话持续了 {h} 小时。AI 不会累，但你应该会。", "ja": f"一番長い会話は {h} 時間続いた。AI は疲れないけど、あなたは疲れるはず。", "en": f"Your longest session lasted {h} hours. AI doesn't get tired, but you should."}[lang]
    elif t["subagents"]:
        c["habit"] = {"zh": f"你派出过 {t['subagents']} 个子代理替你跑腿，自己只负责发号施令。", "ja": f"{t['subagents']} 体のサブエージェントを走らせ、自分は指示を出すだけ。", "en": f"You sent out {t['subagents']} subagents to run errands while you gave the orders."}[lang]
    else:
        c["habit"] = {"zh": "你和 AI 之间，不需要客套。", "ja": "あなたと AI の間に、遠慮はいらない。", "en": "You and AI are past the small talk."}[lang]
    books = t["tokens"] / 1_000_000
    c["tokens"] = {
        "zh": f"相当于把《红楼梦》来回读了 {books:,.0f} 遍。" if books >= 1 else f"相当于读了 {books * 100:.0f}% 本《红楼梦》。",
        "ja": f"『源氏物語』を {books:,.0f} 回読み返したくらいの量。" if books >= 1 else f"『源氏物語』の {books * 100:.0f}% くらいの量。",
        "en": f"That's like reading the entire Harry Potter series {books / 1.4:,.0f} times." if books >= 1.4 else f"That's {books / 1.4 * 100:.0f}% of the whole Harry Potter series.",
    }[lang]
    sc = r.get("scope") or {}
    local = sc.get("cloud_trimmed_days") and not sc.get("include_cloud")
    since = day(sc.get("local_start", ""), lang)
    a, s = t["active_days"], t["streak"]
    c["days"] = {
        "zh": (f"从 {since} 到现在" if local else "这一年") + f"，你有 {a} 天在和 AI 说话，最长连续 {s} 天没断过。",
        "ja": (f"{since}から今日まで" if local else "この一年") + f"、AI と話した日は {a} 日。最長 {s} 日連続で途切れなかった。",
        "en": (f"Since {since}" if local else "This year") + f", you talked to AI on {a} days, with a streak of {s} days in a row.",
    }[lang]
    return c


def build_persona(r: dict) -> dict:
    """Score persona archetypes from aggregate behaviour and write the per-card copy in every language."""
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
    ranked = sorted(PERSONAS, key=lambda k: -score[k])
    main = ranked[0]
    tag_keys = [k for k in ranked[1:4] if score[k] > 0.4]
    out = {"key": main, "i18n": {}}
    for lang in LANGS:
        title, desc = PERSONAS[main][lang]
        out["i18n"][lang] = {
            "title": title,
            "desc": desc,
            "tags": [PERSONAS[k][lang][0] for k in tag_keys],
            "copy": _copy(r, lang, real_tasks),
        }
    out.update(out["i18n"]["zh"])
    return out
