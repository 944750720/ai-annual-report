# AI 年度报告 · ai-annual-report

**中文** · [日本語](README.ja.md) · [English](README.en.md)

仿网易云音乐年度报告的「AI 版」。一条命令读取本机 50 多种 AI 编程和聊天软件（Claude Code、Codex、Cursor、Gemini CLI、Copilot、Grok……）的本地记录，生成你的 AI 年度报告和能直接发朋友圈、小红书、X 的分享图。

<p align="center"><img src="docs/zh/poster-summary.jpg" width="420" alt="总结卡"></p>

<table>
  <tr><td><img src="docs/zh/poster-01.jpg" width="100%"></td><td><img src="docs/zh/poster-02.jpg" width="100%"></td><td><img src="docs/zh/poster-03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/zh/poster-04.jpg" width="100%"></td><td><img src="docs/zh/poster-05.jpg" width="100%"></td><td><img src="docs/zh/poster-06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/zh/poster-07.jpg" width="100%"></td><td><img src="docs/zh/poster-08.jpg" width="100%"></td><td><img src="docs/zh/poster-09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>以上为 <code>--demo</code> 示例数据，文案由 Claude 撰写。</sub></p>

## 快速开始

手机上复制 prompt 就能用。电脑上需要 Python 3.10+，不用装任何依赖；渲染图片会用到本机的 Chrome / Edge / Chromium。

### 方式一：复制一段 prompt（推荐）

手机、电脑都用这一句。发给 Gemini、ChatGPT、Claude 等 App，或者电脑上的 Claude Code、Codex、Cursor：

```text
打开 https://github.com/944750720/ai-annual-report ，按 README 里「给 AI 的说明」，做我的 AI 年度报告，直接给我看卡片或能点开的卡片链接。
```

- **手机 App 或网页版**：AI 检索它和你的历史对话，生成最多 9 张卡片。只统计这一个 App。对话数是它这次真正翻到的段数，不是全年总数：App 只能检索到一部分历史，能翻到多少，取决于 App 和你是否开启了相关功能。token 和花费拿不到。用链接打开时，内容都在链接里，转发链接就等于把报告发给对方。
- **电脑上的 agent**：它运行这个工具，统计本机所有支持的 AI 软件，再根据汇总数字写人格和文案，不会看到对话内容。数字来自本地记录，多出 token、花费等卡片，还会导出总结卡、九宫格和长图。需要 Node。

#### 给 AI 的说明

如果它打不开 GitHub，就把下面整段说明复制给它。

````text
做我的 AI 年度报告，按你的情况选一种：

A. 你是电脑上能跑命令的 agent：运行 npx --yes github:944750720/ai-annual-report --lang zh --print-prompt，照它的输出做完。

B. 你是手机 App 或网页版：
1. 找对话：从 1 月到今天，一个月一个月地检索今年我和你的历史对话，每个月换几个关键词多搜几次；能按时间列出对话的，就一直往前翻到年初。记下翻到的标题和日期，去掉重复的。
2. 只根据这份清单，把下面 9 行换成我的内容，吐槽是 20 字内网易云式文案。规则：
- 「翻到几段」就是清单去重后的条数，不要推算全年总数。
- 常做、话题按清单里出现的多少排序，只写名称；真的数过才在名称后加「N次」，不写百分比。
- 最忙是清单里对话最多的月份。看不到日期就删掉初遇和最忙，看不到几点几分就删掉最晚。
- 不编造，隐私写××（你自己的 App 名照写），格式照抄。
App|Gemini（换成你的名字）|2026
初遇|几月几日|聊了什么|吐槽
对话|翻到几段|从几月到几月|吐槽
常做|第一多的事|第二多的事|第三多的事|吐槽
话题|第一多的话题|第二多的话题|第三多的话题|吐槽
最晚|几点几分|在聊什么|吐槽
最忙|几月|在忙什么|吐槽
关键词|词1|词2|词3|词4|词5|吐槽
人格|搞笑称号|一句解释|标签1|标签2|标签3|吐槽
3. 直接把卡片给我看，不要让我复制粘贴：
- 能预览网页：生成并运行这个 HTML，把那 9 行放进 pre：
<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body><pre>这里放那 9 行</pre><script src="https://cdn.jsdelivr.net/gh/944750720/ai-annual-report@0.5.0/docs/cards.js"></script></body>
- 不能预览：给我一个能点开的链接，内容放在网址的 # 后面。浏览器不会把 # 后面的部分发给服务器，只在我自己的浏览器里读取并画成卡片。把那 9 行用英文分号 ; 连成一行，去掉空格和括号，接在 # 后面：
[点开看我的 AI 年度报告](https://944750720.github.io/ai-annual-report/#App|Gemini|2026;初遇|几月几日|聊了什么|吐槽;对话|翻到几段|从几月到几月|吐槽)，后面几行照样接上
````

### 方式二：装成 Agent Skill

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

适合反复用。装好后对 agent 说「生成我的 AI 年度报告」，效果和方式一在电脑上一样。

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
