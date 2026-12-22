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

打开 [prompts/mobile-zh.md](prompts/mobile-zh.md)，复制里面的整段 prompt，发给 Gemini、ChatGPT、Claude 等 App。AI 会回顾你在这个 App 里的对话，生成 9 张带动画的竖版卡片，逐张截图就能发九宫格。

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
