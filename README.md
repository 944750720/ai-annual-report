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
用你的网页预览、canvas 或 artifact 功能，生成并运行下面这个 HTML。样式和动画都在引用的 cards.js 里，你不用写。规则：
- 只改 window.REPORT 里的内容，其余原样保留。下面的数据只是示例，要全部换成我的；app 和最后一张卡里的 App 名换成你自己的。
- window.REPORT 必须是标准 JSON：键和文字都用英文双引号，不加注释。
- 字段：wm 背景水印英文，kicker 小标题，big 大字（纯数字会有滚动动画），unit 数字单位，title 为 true 时大字缩小（适合长称号），sub 补充说明，rows 榜单 [名称, 显示值, 进度条百分比]，tags 标签，grid 数据格子 [值, 说明]，quote 吐槽，cover 为 true 时显示唱片。
- 如果你不能运行 HTML，就只用代码块输出 window.REPORT 的那段 JSON，并告诉我：复制它，粘贴到 https://944750720.github.io/ai-annual-report/ 就能看到卡片。

最后在页面外单独用一句话说明数据来源和可信度，例如「基于检索到的约 120 段对话，次数为估计值」。

<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>
<script>
window.REPORT = {"lang": "zh", "year": 2026, "app": "Gemini", "cards": [
{"wm":"HELLO","kicker":"初遇","cover":true,"big":"1月3日","sub":"今年第一次找我，你问的是一个关于××的问题","quote":"那时你还不知道，这一年会和我说这么多话。"},
{"wm":"CHATS","kicker":"这一年","big":486,"unit":"次对话","sub":"平均每周 9.3 次，最多的一周有 31 次","quote":"比你回家人消息还勤快。"},
{"wm":"TASKS","kicker":"你最常找我做的事","big":"写代码","rows":[["写代码","约 41%",41],["工作文档","约 23%",23],["学习新东西","约 15%",15]],"quote":"一半的时间，我们在和 bug 斗智斗勇。"},
{"wm":"AGAIN","kicker":"反复出现的主题","big":"又是它","rows":[["接口报错排查","17 次",85],["周报润色","12 次",60],["英文邮件","9 次",45]],"quote":"有些问题，你问了一遍又一遍。"},
{"wm":"NIGHT","kicker":"最晚的一次","big":"03:06","sub":"12月5日凌晨，你还在找我聊一个工作问题","quote":"城市睡着了，只有我们还醒着。"},
{"wm":"BUSY","kicker":"最忙的时候","big":"11月","sub":"那个月你找了我 96 次，大多和一个上线项目有关","quote":"那个月，你一定很累吧。"},
{"wm":"WORDS","kicker":"年度关键词","big":"部署","tags":["部署","周报","排错","翻译","面试"],"quote":"这五个词，拼出了你的一年。"},
{"wm":"YOU","kicker":"你的年度 AI 人格","big":"深夜赛博修仙者","title":true,"sub":"白天上班，夜里渡劫。你的灵感只在凌晨显灵。","tags":["效率狂魔","周报战士","温柔提问家"],"quote":"谢谢你，这一年选择和我一起。"},
{"wm":"2026","kicker":"我的 2026 AI 年度报告 · Gemini","big":"深夜赛博修仙者","title":true,"grid":[["486 次","一起聊天"],["写代码","最常做的事"],["03:06","最晚的一次"],["11 月","最忙的月份"],["部署","年度关键词"],["1月3日","初遇"]],"quote":"明年，也请多指教。"}
]};
</script>
<script src="https://cdn.jsdelivr.net/gh/944750720/ai-annual-report@0.2.0/docs/cards.js"></script>
<script>
if (!document.getElementById("deck")) {
  const d = JSON.stringify(window.REPORT), a = document.createElement("a"), p = document.createElement("p"), x = document.createElement("textarea");
  a.href = "https://944750720.github.io/ai-annual-report/#" + encodeURIComponent(d); a.target = "_blank"; a.textContent = "点这里看卡片";
  p.textContent = "或者复制下面的数据，粘贴到那个网页里"; x.value = d; x.style.cssText = "width:100%;height:50vh";
  document.body.append(a, p, x);
}
</script>
</body></html>
````

看不到卡片时，点页面里的「点这里看卡片」，或者把 AI 给的数据粘贴到[卡片网页](https://944750720.github.io/ai-annual-report/)。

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

- 以下说的是电脑版；手机版由你所用的 AI App 处理，适用该 App 自己的隐私政策。卡片页面会从 jsDelivr 下载模板文件，报告数据不会传给它，也不会传给卡片网页的服务器。
- 统计全程在本机完成：程序禁用了网络，页面的 CSP 也禁止任何请求。
- AI 文案只拿到汇总数字（次数、token、花费、软件和模型名、任务类别），不含会话标题、项目名和对话；不让 agent 写文案、也不加 `--ai` 时完全离线。
- 只读：不改、不删原始记录，跳过所有凭据文件。
- 不读对话正文：只用时间、模型、token、工具名和会话标题。
- 分享前自动脱敏项目名、人名、公司名等；花费按 API 列表价估算，不是真实账单。

## License

[MIT](LICENSE)
