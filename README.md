# AI 年度报告 · ai-annual-report

**中文** · [日本語](README.ja.md) · [English](README.en.md)

仿网易云音乐年度报告的「AI 版」。一条命令读取本机 50 多种 AI 编程和聊天软件（Claude Code、Codex、Cursor、Gemini CLI、Copilot、Grok……）的本地记录，生成你的 AI 年度报告和能直接发朋友圈、小红书、X 的分享图。

<p align="center"><img src="docs/zh/2026-summary.jpg" width="420" alt="总结卡"></p>

<table>
  <tr><td><img src="docs/zh/2026-card-01.jpg" width="100%"></td><td><img src="docs/zh/2026-card-02.jpg" width="100%"></td><td><img src="docs/zh/2026-card-03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/zh/2026-card-04.jpg" width="100%"></td><td><img src="docs/zh/2026-card-05.jpg" width="100%"></td><td><img src="docs/zh/2026-card-06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/zh/2026-card-07.jpg" width="100%"></td><td><img src="docs/zh/2026-card-08.jpg" width="100%"></td><td><img src="docs/zh/2026-card-09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>以上为 <code>--demo</code> 示例数据，文案由 Claude 撰写。</sub></p>

## 快速开始

手机上复制 prompt 就能用。电脑上需要 Python 3.10+，不用装任何依赖；渲染图片会用到本机的 Chrome / Edge / Chromium。

### 方式一：复制一段 prompt（推荐）

#### 手机 AI App

点代码块右上角的复制按钮，粘贴到 Gemini、ChatGPT、Claude 等 App 里发送。AI 会回顾你在这个 App 里的对话，生成 9 张带动画的竖版卡片，逐张截图就能发九宫格。

````text
请为我生成一份「AI 版网易云年度报告」，只统计我在你这个 App 里和你的对话，做成 9 张带动画的竖版卡片。

【第一步：先说清楚你能看到什么】
- 如果你有检索历史对话的工具（搜索过往对话、最近对话列表等），请多次检索今年的对话，按月份分批翻完再统计。
- 如果你只有长期记忆，就只根据记忆来写。
- 两者都没有的话，直接告诉我做不了，并说明怎么开启相关功能。不要编造。

【第二步：统计规则】
- 只用你真实看到的信息。拿不到的数字不要硬编，换成你确实知道的内容；估算的数字前面加「约」。
- 只看对话标题、时间和主题，不复述对话原文。
- 项目名、公司名、人名、账号、地址一律替换成「××」；健康、感情、财务等私密话题只写「一个不便透露的话题」。

【第三步：9 张卡片的内容】
1. 初遇：今年第一次找我是哪天、聊的是什么
2. 这一年：一共多少次对话，换算成平均每周几次
3. 最常找我做的事：按类别排前 3，各占多少
4. 反复出现的主题：3 个反复出现的话题和次数
5. 最晚的一次：几点、在聊什么类别
6. 最忙的时候：哪个月，那时在忙什么
7. 年度关键词：5 个
8. 年度 AI 人格：有梗的称号、两句解释、3 个副标签
9. 总结卡：人格称号 + 6 个数据格子
每张卡最后一句网易云式的温柔吐槽，20 字以内。

【第四步：输出】
用你的网页预览、canvas 或 artifact 功能运行下面这个 HTML 模板。规则：
- 样式和脚本原样保留，只改 YEAR、APP 和 CARDS 数组里的内容（下面的数据只是示例，要全部换成我的）。
- 卡片字段：hue 色相（保留示例里的值即可）、wm 背景水印英文、kicker 小标题、big 大字（填数字会有滚动动画）、unit 数字单位、title 为 true 时大字缩小（适合长称号）、sub 补充说明、rows 榜单 [名称, 显示值, 进度条百分比]、tags 标签、grid 数据格子 [值, 说明]、quote 吐槽、cover 为 true 时显示唱片。
- 不要引用任何外部资源。
- 如果你实在不能运行 HTML，就把 9 张卡片用文字输出，每张用「—— 01 / 09 ——」开头。

最后在页面外单独用一句话说明数据来源和可信度，例如「基于检索到的约 120 段对话，次数为估计值」。

模板：

<!DOCTYPE html> <html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"> <title>我的 AI 年度报告</title> 
<style>*{box-sizing:border-box;margin:0;padding:0} html,body{height:100%;background:#07050b;color:#fff;font-family:-apple-system,"PingFang SC","Hiragino Sans","Noto Sans CJK SC",sans-serif} .deck{height:100dvh;overflow-y:auto;scroll-snap-type:y mandatory} .deck::-webkit-scrollbar{display:none} .card{height:100dvh;scroll-snap-align:start;display:flex;align-items:center;justify-content:center} .in{position:relative;overflow:hidden;width:100vw;height:100dvh;padding:12% 9% 10%;display:flex;flex-direction:column;justify-content:center;gap:4.2%;background:hsl(var(--h) 45% 7%)} @media (min-aspect-ratio:10/16){.in{border-radius:28px;height:94dvh;width:52.9dvh}} .b{position:absolute;border-radius:50%;filter:blur(50px);opacity:.75;animation:drift 16s ease-in-out infinite alternate} .b1{width:85%;height:55%;left:-25%;top:-12%;background:hsl(var(--h) 90% 55%)} .b2{width:75%;height:50%;right:-30%;top:35%;background:hsl(calc(var(--h) + 50) 90% 50%);animation-duration:21s} .b3{width:70%;height:45%;left:-10%;bottom:-20%;background:hsl(calc(var(--h) - 40) 85% 45%);animation-duration:26s} @keyframes drift{0%{transform:translate(0,0) scale(1)}50%{transform:translate(12%,8%) scale(1.15)}100%{transform:translate(-8%,14%) scale(.95)}} .in::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.14;mix-blend-mode:overlay;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")} .wm{position:absolute;right:-4%;bottom:2%;font-size:min(30vw,17dvh);font-weight:900;letter-spacing:-.04em;color:rgba(255,255,255,.06);line-height:1;pointer-events:none} .in>*:not(.b):not(.wm){position:relative;z-index:1} .k{font-size:min(3.6vw,2dvh);letter-spacing:.18em;color:rgba(255,255,255,.7)} .k::before{content:"";display:inline-block;width:1.6em;height:2px;background:hsl(var(--h) 95% 70%);vertical-align:middle;margin-right:.6em} .big{font-size:min(17vw,9.6dvh);font-weight:900;line-height:1;letter-spacing:-.02em;background:linear-gradient(100deg,#fff 30%,hsl(var(--h) 100% 82%));-webkit-background-clip:text;background-clip:text;color:transparent} .big small{font-size:.3em;font-weight:700;margin-left:.15em;-webkit-text-fill-color:rgba(255,255,255,.85)} .big.t{font-size:min(10.5vw,6dvh)} .sub{font-size:min(4.2vw,2.35dvh);line-height:1.6;color:rgba(255,255,255,.88)} .rows{display:flex;flex-direction:column;gap:min(2.4vw,1.35dvh)} .row{position:relative;display:flex;justify-content:space-between;align-items:center;padding:min(2.4vw,1.35dvh) min(3.4vw,1.9dvh);border-radius:12px;background:rgba(255,255,255,.08);font-size:min(3.9vw,2.2dvh);overflow:hidden} .row i{position:absolute;inset:0 auto 0 0;width:0;background:linear-gradient(90deg,hsl(var(--h) 90% 62% / .55),hsl(var(--h) 90% 62% / .15));transition:width 1.3s cubic-bezier(.2,.8,.2,1)} .row span,.row b{position:relative} .row b{font-weight:800} .grid{display:grid;grid-template-columns:1fr 1fr;gap:min(2.6vw,1.45dvh)} .grid div{padding:min(3.4vw,1.9dvh);border-radius:14px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.08)} .grid b{display:block;font-size:min(5.6vw,3.15dvh);font-weight:800} .grid span{font-size:min(3.2vw,1.8dvh);color:rgba(255,255,255,.6)} .tags{display:flex;flex-wrap:wrap;gap:8px} .tags span{padding:.35em .9em;border-radius:99px;background:rgba(255,255,255,.12);font-size:min(3.8vw,2.1dvh);font-weight:600} .q{font-size:min(4.4vw,2.5dvh);line-height:1.65;padding:min(3.4vw,1.9dvh) min(4vw,2.2dvh);border-left:3px solid hsl(var(--h) 95% 70%);background:rgba(255,255,255,.07);border-radius:0 14px 14px 0;font-family:"Songti SC","Noto Serif CJK SC",serif} .foot{position:absolute!important;left:9%;right:9%;bottom:4%;display:flex;justify-content:space-between;font-size:min(2.8vw,1.55dvh);color:rgba(255,255,255,.45);letter-spacing:.08em} .vinyl{width:min(46vw,26dvh);aspect-ratio:1;border-radius:50%;margin:0 auto 2%;background:radial-gradient(circle,hsl(var(--h) 90% 60%) 0 17%,#111 17.5% 19%,transparent 19.5%),repeating-radial-gradient(circle,#141014 0 2px,#1d181d 2px 4px);box-shadow:0 20px 60px rgba(0,0,0,.6),inset 0 0 0 2px rgba(255,255,255,.06);animation:spin 9s linear infinite} @keyframes spin{to{transform:rotate(360deg)}} .r{opacity:0;transform:translateY(28px);filter:blur(6px);transition:opacity .8s,transform .8s cubic-bezier(.2,.8,.2,1),filter .8s;transition-delay:calc(var(--i) * 120ms + 150ms)} .on .r{opacity:1;transform:none;filter:none} .dots{position:fixed;right:10px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:7px;z-index:9} .dots b{width:5px;height:5px;border-radius:9px;background:rgba(255,255,255,.3);transition:all .3s} .dots b.on{height:18px;background:#fff} .hint{text-align:center;margin-top:2%;font-size:min(3.4vw,1.9dvh);color:rgba(255,255,255,.6);animation:bob 1.6s ease-in-out infinite} @keyframes bob{50%{transform:translateY(-8px)}} </style>
</head><body> <div class="deck" id="deck"></div><div class="dots" id="dots"></div> <script>
const YEAR = 2026, APP = "Gemini";
const CARDS = [
{hue: 330, wm: "HELLO", kicker: "初遇", cover: true, big: "1月3日", sub: "今年第一次找我，你问的是一个关于××的问题", quote: "那时你还不知道，这一年会和我说这么多话。"},
{hue: 265, wm: "CHATS", kicker: "这一年", big: 486, unit: "次对话", sub: "平均每周 9.3 次，最多的一周有 31 次", quote: "比你回家人消息还勤快。"},
{hue: 200, wm: "TASKS", kicker: "你最常找我做的事", big: "写代码", rows: [["写代码", "约 41%", 41], ["工作文档", "约 23%", 23], ["学习新东西", "约 15%", 15]], quote: "一半的时间，我们在和 bug 斗智斗勇。"},
{hue: 185, wm: "AGAIN", kicker: "反复出现的主题", big: "又是它", rows: [["接口报错排查", "17 次", 85], ["周报润色", "12 次", 60], ["英文邮件", "9 次", 45]], quote: "有些问题，你问了一遍又一遍。"},
{hue: 250, wm: "NIGHT", kicker: "最晚的一次", big: "03:06", sub: "12月5日凌晨，你还在找我聊一个工作问题", quote: "城市睡着了，只有我们还醒着。"},
{hue: 15, wm: "BUSY", kicker: "最忙的时候", big: "11月", sub: "那个月你找了我 96 次，大多和一个上线项目有关", quote: "那个月，你一定很累吧。"},
{hue: 285, wm: "WORDS", kicker: "年度关键词", big: "部署", tags: ["部署", "周报", "排错", "翻译", "面试"], quote: "这五个词，拼出了你的一年。"},
{hue: 300, wm: "YOU", kicker: "你的年度 AI 人格", big: "深夜赛博修仙者", title: true, sub: "白天上班，夜里渡劫。你的灵感只在凌晨显灵。", tags: ["效率狂魔", "周报战士", "温柔提问家"], quote: "谢谢你，这一年选择和我一起。"},
{hue: 340, wm: String(YEAR), kicker: "我的 " + YEAR + " AI 年度报告 · " + APP, big: "深夜赛博修仙者", title: true, grid: [["486 次", "一起聊天"], ["写代码", "最常做的事"], ["03:06", "最晚的一次"], ["11 月", "最忙的月份"], ["部署", "年度关键词"], ["1月3日", "初遇"]], quote: "明年，也请多指教。"}
];
const deck = document.getElementById("deck"), dots = document.getElementById("dots"); const esc = s => String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c])); CARDS.forEach((c, n) => { let i = 0, h = ""; const r = (cls, html) => `<div class="${cls} r" style="--i:${i++}">${html}</div>`; if (c.cover) h += r("vinyl", ""); h += r("k", esc(c.kicker)); const isNum = typeof c.big === "number"; h += r("big" + (c.title ? " t" : ""), `<span ${isNum ? `data-n="${c.big}"` : ""}>${isNum ? 0 : esc(c.big)}</span>${c.unit ? `<small>${esc(c.unit)}</small>` : ""}`); if (c.sub) h += r("sub", esc(c.sub)); if (c.grid) h += r("grid", c.grid.map(([a, b]) => `<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join("")); if (c.rows) h += r("rows", c.rows.map(([a, b, p]) => `<div class="row" data-p="${p}"><i></i><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join("")); if (c.tags) h += r("tags", c.tags.map(t => `<span>${esc(t)}</span>`).join("")); if (c.quote) h += r("q", esc(c.quote)); const sec = document.createElement("section"); sec.className = "card"; sec.innerHTML = `<div class="in" style="--h:${c.hue}"><div class="b b1"></div><div class="b b2"></div><div class="b b3"></div><div class="wm">${esc(c.wm)}</div>${h}${n === 0 ? '<div class="hint">上滑查看 ↑</div>' : ""}<div class="foot"><span>AI 年度报告 · ${YEAR}</span><span>${n + 1} / ${CARDS.length}</span></div></div>`; deck.appendChild(sec); dots.appendChild(document.createElement("b")); }); const count = el => { const to = +el.dataset.n, t0 = performance.now(); const step = t => { const p = Math.min((t - t0) / 1400, 1); el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString(); if (p < 1) requestAnimationFrame(step); }; requestAnimationFrame(step); }; const observer = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; const sec = e.target, idx = [...deck.children].indexOf(sec); if (!sec.classList.contains("on")) { sec.classList.add("on"); sec.querySelectorAll("[data-n]").forEach(count); sec.querySelectorAll(".row").forEach((row, k) => setTimeout(() => row.querySelector("i").style.width = row.dataset.p + "%", 500 + k * 150)); } [...dots.children].forEach((d, k) => d.classList.toggle("on", k === idx)); }), {threshold: .6}); [...deck.children].forEach(s => observer.observe(s)); </script></body></html>
````

手机版只统计当前这个 App，靠它自己检索历史对话，数字是估算；能检索多全，取决于 App 和你是否开启了相关功能。token 和花费在手机上拿不到。

#### 桌面端 agent harness

统计这台电脑上所有支持的 AI 软件，数字来自本地记录。把下面这段发给能在本机执行命令的 agent（Claude Code、Codex、Cursor 等），不用安装，需要 Node：

```text
帮我生成我的 AI 年度报告（类似网易云年度报告），用这个开源工具：https://github.com/944750720/ai-annual-report

1. 运行 npx --yes github:944750720/ai-annual-report --lang zh --print-prompt
   它在本机统计我用过的 AI 软件，只输出写作要求和汇总数字，不含对话内容、标题和项目名。
2. 按输出的要求写好中日英三语文案 JSON，存成临时文件。只用给出的数字，不要编造。
3. 运行 npx --yes github:944750720/ai-annual-report --lang zh --copy <JSON 文件路径> --copy-by <你的名字>
4. 把总结卡图片展示给我，用一两句话讲最有梗的结果，并告诉我输出目录。

不要读我的对话记录，也不要上传或发布任何文件。文件名带「仅自己看」的 HTML 含原始会话标题，提醒我别外发。
```

统计在本机完成，agent 只拿到汇总数字，替你写人格和每张卡片的文案，每个人都不一样，比内置文案有趣得多。

### 方式二：装成 Agent Skill

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

适合反复用。装好后对 agent 说「生成我的 AI 年度报告」，效果和方式一的桌面端相同。

### 方式三：不安装，直接运行

```bash
npx github:944750720/ai-annual-report
```

完全离线，不调用任何 AI，文案用内置模板。加 `--demo` 先用示例数据看效果。

### 方式四：克隆后运行

```bash
git clone https://github.com/944750720/ai-annual-report && python3 ai-annual-report/scripts/run.py
```

## 产出

电脑版默认输出到 `~/AI-Annual-Report/<年份>/`：

- `总结卡.png`：1080×1920，一张图讲完这一年
- `九宫格/01-09.png`：按顺序发朋友圈
- `长图.jpg`：所有卡片拼成一张
- `分享用-….html`：严格脱敏的网页，可以发给别人
- `仅自己看-….html`：含原始会话标题，别外发

## 常用参数

| 参数 | 作用 |
|---|---|
| `--lang zh` / `ja` / `en` | 语言，默认跟随系统；页面里也能切换 |
| `--year 2025` | 统计指定年份 |
| `--demo` | 示例数据，不读本机记录 |
| `--out-dir 路径` | 输出目录 |
| `--no-icons` | 不使用各家 App 图标 |
| `--html-only` | 只出脱敏 HTML，不渲染图片 |
| `--ai claude` / `codex` / `gemini` | 在终端直接运行也想要 AI 文案时，让本机已登录的这个命令行来写（会联网，只发汇总数字） |

## 支持的软件

- **真机验证**：Claude Code, Codex, Cursor, Copilot CLI, Grok, Antigravity
- **按源码/文档实现**：Aider, Amp, Ante, Augment Code, Autohand Code, ChatGPT Desktop, Cline, CodeBuddy, Codebuff, Command Code, Continue, Crush, DeepSeek Harness, Devin CLI, Factory Droid, Gemini CLI, Goose, Hermes Agent, jcode, Kilo Code, Kimi CLI, Kiro, MiMo Code, MiniMax Code, Mistral Vibe, Oh My Pi, OpenClaude, OpenClaw, OpenCode, Pi, prime-agent, Qoder, Qwen Code, Reasonix, Roo Code, Rovo Dev CLI, Trae, VS Code Copilot Chat, Windsurf, ZCode, Zed Agent
- **只登记、不计数**：Claude 桌面端（普通聊天不存本地，Code 标签页已算进 Claude Code）、Orca（它启动的 agent 各自计数）、Muse Code（本地格式未公开）

没装的软件自动跳过。`python3 -m ai_annual_report --list` 可查看各自的数据路径和本机检测结果，调研笔记在 `research/`。

## 隐私

- 以下说的是电脑版；手机版由你所用的 AI App 处理，适用该 App 自己的隐私政策。
- 统计全程在本机完成：程序禁用了网络，页面的 CSP 也禁止任何请求。
- AI 文案只拿到汇总数字（次数、token、花费、软件和模型名、任务类别），不含会话标题、项目名和对话；不让 agent 写文案、也不加 `--ai` 时完全离线。
- 只读：不改、不删原始记录，跳过所有凭据文件。
- 不读对话正文：只用时间、模型、token、工具名和会话标题。
- 分享前自动脱敏项目名、人名、公司名等；花费按 API 列表价估算，不是真实账单。

## License

[MIT](LICENSE)
