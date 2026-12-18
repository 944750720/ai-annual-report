# AI 年度报告 · ai-annual-report

**中文** · [日本語](README.ja.md) · [English](README.en.md)

仿网易云音乐年度听歌报告的「AI 版」。一条命令读取你电脑上 50 多种 AI 编程和聊天软件的本地记录，统计这一年你怎么用 AI，生成竖屏卡片式的单文件 HTML，外加能直接发朋友圈、小红书、微博、X 的总结卡、长图和九宫格。页面和图片支持中文、日本語、English。

<p align="center">
  <img src="docs/preview-zh-summary.png" width="300" alt="总结卡预览">
  <img src="docs/preview-zh-grid.png" width="340" alt="九宫格预览">
</p>
<p align="center"><sub>预览图用的是 <code>--demo</code> 示例数据，不是真实使用记录。</sub></p>

- **它看什么**：用得最多的 AI 软件和模型、token 用量、按 API 价估算的花费、主要在干什么活、几点最活跃、最晚熬到几点、最忙的一天，还有年度 AI 人格和吐槽文案。
- **它不看什么**：对话正文。只取时间、模型、token、工具名和会话标题。
- **隐私**：全程离线，不联网，不调外部 API 或模型，只读不改原始记录，不碰任何凭据文件。

## 快速开始

需要 Python 3.10+（只用标准库，不用 `pip install`）。渲染图片时会用本机的 Chrome、Edge 或 Chromium，没有也能生成 HTML。目前以 macOS 为主。

### 方式一：不安装，直接运行（npx）

```bash
npx github:944750720/ai-annual-report
```

十几秒后会自动打开输出文件夹。只想先看看效果、不读你的任何记录：

```bash
npx github:944750720/ai-annual-report --demo
```

### 方式二：装成 Agent Skill，一句话生成

一行命令装进 Claude Code（`-a codex` 装进 Codex，去掉 `-a` 会让你选）：

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

装好后对 agent 说「帮我生成今年的 AI 年度报告」。agent 只运行 `scripts/wrapped.py` 并读 6 行摘要，不读源码，几乎不占上下文。

不用 npx 的话，克隆到 skills 目录也一样：

```bash
git clone https://github.com/944750720/ai-annual-report ~/.claude/skills/ai-annual-report
```

### 方式三：克隆后用 Python 运行

```bash
git clone https://github.com/944750720/ai-annual-report && cd ai-annual-report
python3 scripts/wrapped.py
```

## 产出

默认在 `~/AI-Wrapped/<年份>/`。下表是中文版的文件名；文件名跟随语言，日文版是 `サマリー.png`、`グリッド/`、`縦長.jpg`、`シェア用-…`、`自分用-…`，英文版是 `summary.png`、`grid/`、`long.jpg`、`share-…`、`private-…`。

| 文件 | 用途 |
|---|---|
| `总结卡.png` | 1080×1920 竖图，一张图讲完你的一年 |
| `九宫格/01.png` … `09.png` | 朋友圈九宫格，按顺序发 |
| `长图.jpg` | 750 宽，所有卡片拼成一张 |
| `分享用-ai-wrapped-<年份>.html` | 严格脱敏的单文件页面，可以直接发给别人或放到任何静态托管上 |
| `仅自己看-ai-wrapped-<年份>.html` | 含原始会话标题，可切换脱敏，别发出去 |

## 参数

`npx …`、`python3 scripts/wrapped.py` 和 `python3 -m ai_wrapped` 都接受下面的参数：

| 参数 | 作用 |
|---|---|
| `--lang zh` / `ja` / `en` | 页面和分享图的语言，默认跟随系统语言；页面右下角也能随时切换 |
| `--year 2025` | 统计指定年份，默认今年 |
| `--demo` | 用内置示例数据，不读本机任何记录 |
| `--out-dir 路径` | 输出目录，默认 `~/AI-Wrapped/<年份>` |
| `--no-icons` | 不在页面里放 AI 软件图标（图标是各家商标） |
| `--include-cloud` | 把云端同步回本机的更早历史也算进来（默认只算本机开始有记录之后的部分） |
| `--only claude-code,codex` / `--skip cursor` | 只跑或跳过指定软件 |
| `--html-only` | 只出严格脱敏的 HTML，不渲染图片（`scripts/wrapped.py` 专用） |
| `--verbose` | 打印逐个软件的扫描日志（`scripts/wrapped.py` 专用） |
| `--no-open` | 生成后不自动打开文件夹（npx 专用） |
| `--list` | 列出支持的软件、数据路径和本机检测结果（配合 `python3 -m ai_wrapped`） |

## 页面怎么用

- 上下滑动（手机）或滚轮、方向键、空格（电脑）翻页，共约 17 张卡片：开场、第一次对话、会话总量、token 总量、最常用软件、本命模型、估算花费、任务类型、反复在做的事、活跃时段、最晚的深夜、最忙的一天、月度趋势、相处习惯、年度关键词、年度 AI 人格、总结分享卡。
- 整套配色和背景纹样跟着「你今年用得最多的 AI」走：Claude 系是暖陶土色 + 光芒纹，Codex 是墨绿 + 同心环，Cursor 是银灰 + 透视网格，Gemini / Antigravity 是蓝紫 + 星光，Grok 是黑白紫 + 斜线，Copilot 是紫青 + 波纹，其他软件用默认的网易云红。背景是缓慢流动的渐变光斑加颗粒质感，封面是印着年度 AI 名字的唱片。
- **AI 图标**：直接从本机已安装的 App（`/Applications/*.app` 里的 `.icns`）取图标，用标准库离线解析，不联网下载。年度 AI 的图标会出现在唱片中心、每张卡片的背景（放大、倾斜、半透明）、软件排行和总结卡上；排行里其他装了 App 的软件也带小图标。没装对应 App 的（比如纯命令行工具）就只用配色和纹样。图标是各家公司的商标，不想带图标时加 `--no-icons`。
- 右下角 **语言按钮**（中 / 日 / EN）：随时切换页面语言，导出的分享图跟着当前语言。
- 右下角 **「已脱敏 / 未脱敏」** 开关：默认开启，隐藏可能是项目名、公司名、人名的关键词和项目名；关闭后才显示。
- 右下角 **「导出分享图」**：在浏览器本地用 Canvas 绘制 PNG，可选「总结卡」（1080×1920）、「当前这页」（1080×1920）、「长图」（750 宽，全部卡片拼接）。手机上长按预览图即可保存。导出时跟随当前脱敏开关。
- 网址后加 `#5` 可直接打开第 5 张卡片。
- 分享图的渲染：`--share` 用本机浏览器以无头模式打开「分享用」页面，页面用 Canvas 画好图后交回 PNG 数据。浏览器以临时配置目录启动，关掉了后台联网、同步和扩展，页面自身的内容安全策略也禁止一切网络请求。

## 支持的 harness

清单来源：Orca 支持的全部 agent harness（从 Orca.app 内置清单提取，共 47 个，见 `research/orca-harnesses.md`），加上主流 AI 编程/聊天软件。每个 harness 一个 adapter（`ai_wrapped/adapters/<name>.py`），本机没装的自动跳过。各自的调研笔记（路径、格式、token 可得性、信息来源）在 `research/<name>.md`。

运行 `python3 -m ai_wrapped --list` 可看到最新清单和本机检测结果。

共 51 个 adapter：

| Harness | id | 数据路径（macOS） | 依据 |
|---|---|---|---|
| Aider | `aider` | `<project>/.aider.chat.history.md (scanned under ~/Code, ~/Projects, ~/src, ~/dev, ~/work, ... depth <= 3)` | 源码/文档 |
| Amp | `amp` | `~/.local/share/amp/threads/T-*.json` | 源码/文档 |
| Ante | `ante` | `~/.ante/sessions/<session-id>/events.jsonl` | 源码/文档 |
| Antigravity | `antigravity` | `~/.gemini/antigravity/brain/<id>/.system_generated/logs/transcript_full.jsonl`<br>`~/.gemini/antigravity/conversations/<id>.db`<br>`~/.gemini/antigravity/conversation_summaries.db` | 真机验证 |
| Augment Code (Auggie) | `augment` | `~/.augment/sessions-v2/--<cwd>--/<timestamp>_<uuid>.jsonl (Auggie 1.x)`<br>`~/.augment/sessions/<conversationId>.json (Auggie 0.x)` | 源码/文档 |
| Autohand Code | `autohand` | `~/.autohand/sessions/<uuid>-<ms>/{metadata.json,conversation.jsonl}` | 源码/文档 |
| ChatGPT Desktop | `chatgpt-desktop` | `~/Library/Application Support/com.openai.chat/conversations-v2-*/*.json`<br>`~/Library/Application Support/com.openai.chat/conversations-v3-*/*.data (encrypted, not readable)` | 源码/文档 |
| Claude Code | `claude-code` | `~/.claude/projects`<br>`~/.config/claude/projects`<br>`$CLAUDE_CONFIG_DIR/projects` | 真机验证 |
| Claude Desktop | `claude-desktop` | `~/Library/Application Support/Claude (no local chat transcripts; Code tab is covered by claude-code)` | 占位（本地无可读聊天记录） |
| Cline | `cline` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/saoudrizwan.claude-dev/tasks/<id>/ui_messages.json`<br>`~/.cline/data/tasks/<id>/ui_messages.json`<br>`~/.cline/data/sessions/<id>/<id>.messages.json` | 源码/文档 |
| CodeBuddy | `codebuddy` | `~/.codebuddy/projects/<project>/<session>.jsonl`<br>`~/Library/Application Support/CodeBuddyExtension/Data/**/history/<ws>/<conversation>/index.json` | 源码/文档 |
| Codebuff / Freebuff | `codebuff` | `~/.config/manicode/projects/<project-name>/chats/<chatId>/{chat-messages.json,run-state.json,chat-meta.json}` | 源码/文档 |
| Codex | `codex` | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`<br>`~/.codex/archived_sessions/rollout-*.jsonl`<br>`~/.codex/state_*.sqlite` | 真机验证 |
| Command Code | `command-code` | `~/.commandcode/projects/<project-slug>/<session-id>.jsonl` | 源码/文档 |
| Continue | `continue` | `~/.continue/sessions/sessions.json`<br>`~/.continue/sessions/<sessionId>.json` | 源码/文档 |
| Copilot CLI | `copilot-cli` | `~/.copilot/session-state/<id>/events.jsonl`<br>`~/.copilot/session-state/<id>.jsonl`<br>`~/.copilot/session-store.db` | 真机验证 |
| Crush | `crush` | `~/.local/share/crush/projects.json -> <data_dir>/crush.db`<br>`<project>/.crush/crush.db (scanned under ~/Code, ~/Projects, ... depth <= 3)` | 源码/文档 |
| Cursor | `cursor` | `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb`<br>`~/Library/Application Support/Cursor/User/workspaceStorage/*/state.vscdb`<br>`~/.cursor/chats/*/*/store.db` | 真机验证 |
| DeepSeek Harness | `deepseek` | `~/.dsh/sessions/--<cwd>--/<session-id>/session[.vN].jsonl[.zstd]`<br>`~/.deepseek/sessions/*.json`<br>`~/.codewhale/sessions/*.json` | 源码/文档 |
| Devin CLI | `devin` | `~/.local/share/devin/cli/sessions.db (sessions, message_nodes)`<br>`~/.local/share/devin/cli/sessions/<id>/{meta.json,log.jsonl} (DEVIN_SESSION_STORE=files)`<br>`~/.local/share/cognition/cli (pre-2026.3 location)` | 源码/文档 |
| DeepSeek Harness (via deepseek adapter) | `dsh` | `~/.dsh/sessions/--<cwd>--/<sessionId>/session[.vN].jsonl[.zstd] (read by adapters/deepseek.py)` | 占位（与 DeepSeek Harness adapter 同一目录，避免重复） |
| Factory Droid | `factory-droid` | `~/.factory/sessions/<project>/<uuid>.jsonl`<br>`~/.factory/sessions/<project>/<uuid>.settings.json` | 源码/文档 |
| Gemini CLI | `gemini-cli` | `~/.gemini/tmp/<project>/chats/session-*.json[l]`<br>`~/.gemini/tmp/<project>/logs.json` | 源码/文档 |
| Goose | `goose` | `~/.local/share/goose/sessions/sessions.db`<br>`~/Library/Application Support/goose/sessions/sessions.db`<br>`~/.local/share/goose/sessions/*.jsonl` | 源码/文档 |
| Grok | `grok` | `~/.grok/sessions/<urlencoded-cwd>/<session-id>/{summary.json,updates.jsonl,signals.json}`<br>`~/Library/Application Support/Grok Bot/sand-client-persistence/*.blob (transcript.replicas.*)` | 真机验证 |
| Hermes Agent | `hermes` | `~/.hermes/state.db`<br>`~/.hermes/profiles/<name>/state.db` | 源码/文档 |
| jcode | `jcode` | `~/.jcode/sessions/session_*.json`<br>`~/.jcode/sessions/session_*.journal.jsonl` | 源码/文档 |
| Kilo Code | `kilo-code` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/kilocode.kilo-code/tasks/<id>/ui_messages.json`<br>`~/.kilocode/cli/global/tasks/<id>/ui_messages.json`<br>`~/.local/share/kilo/kilo.db` | 源码/文档 |
| Kimi CLI | `kimi-cli` | `~/.kimi/sessions/<md5(workdir)>/<session>/wire.jsonl`<br>`~/.kimi-code/sessions/**/agents/<agent>/wire.jsonl`<br>`~/Library/Application Support/kimi-desktop/daimon-share/daimon/runtime/kimi-code/home/sessions` | 源码/文档 |
| Kiro | `kiro` | `~/Library/Application Support/Kiro/User/globalStorage/kiro.kiroagent/`<br>`~/.kiro/sessions/`<br>`~/Library/Application Support/kiro-cli/data.sqlite3` | 源码/文档 |
| MiMo Code | `mimo-code` | `~/.local/share/mimocode/mimocode[-<channel>].db`<br>`~/Library/Application Support/mimocode/`<br>`$MIMOCODE_HOME/data` | 源码/文档 |
| MiniMax Code | `minimax-code` | `~/.minimax/v2/sqlite/runtime-state.sqlite`<br>`~/.minimax-<profile>/v2/sqlite/runtime-state.sqlite` | 源码/文档 |
| Mistral Vibe | `mistral-vibe` | `~/.vibe/logs/session/session_<YYYYMMDD_HHMMSS>_<id8>/{meta.json,messages.jsonl}` | 源码/文档 |
| Muse Code | `muse` | `~/.config/muse/settings.json (config only; session log location undocumented)` | 占位（未找到公开的本地存储格式） |
| Oh My Pi | `omp` | `~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>.jsonl[.gz]`<br>`~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>/<agentId>.jsonl (subagents)`<br>`~/.omp/profiles/<name>/agent/sessions` | 源码/文档 |
| OpenClaude | `openclaude` | `~/.openclaude/projects/<sanitized-cwd>/<sessionId>.jsonl`<br>`~/.openclaude/projects/<sanitized-cwd>/<sessionId>/subagents/agent-<id>.jsonl` | 源码/文档 |
| OpenClaw | `openclaw` | `~/.openclaw/agents/<agentId>/agent/openclaw-agent.sqlite (transcript_events)`<br>`~/.openclaw/agents/<agentId>/sessions/<sessionId>.jsonl (legacy)`<br>`~/.openclaw-<profile>, ~/.clawdbot, ~/.moltbot` | 源码/文档 |
| OpenCode | `opencode` | `~/.local/share/opencode/opencode.db`<br>`~/.local/share/opencode/opencode-<channel>.db`<br>`~/.local/share/opencode/storage/{session,message,part}` | 源码/文档 |
| Orca | `orca` | `~/Library/Application Support/orca/agent-session-domain.db (mirror of other harnesses, not counted)`<br>`~/Library/Application Support/orca/orchestration.db (bot/worker routing, no model usage)` | 占位（不产生独立会话，由各 harness 自身统计） |
| Pi | `pi-agent` | `~/.pi/agent/sessions/--<cwd>--/<timestamp>_<uuid>.jsonl` | 源码/文档 |
| prime-agent | `prime-agent` | `~/.prime/agent/sessions/<uuidv7>.jsonl`<br>`~/.prime/agent/session-artifacts/**/*.jsonl (RLM child sessions)` | 源码/文档 |
| Qoder | `qoder` | `~/.qoder/projects/<project>/<session>.jsonl`<br>`~/.qoder-cn/projects/<project>/<session>.jsonl`<br>`~/Library/Application Support/Qoder/SharedClientCache/cli/projects/<project>/<session>.jsonl` | 源码/文档 |
| Qwen Code | `qwen-code` | `~/.qwen/projects/*/chats/*.jsonl`<br>`~/.qwen/tmp/*/chats/*.json` | 源码/文档 |
| Reasonix | `reasonix` | `~/.reasonix/sessions/<YYYYMMDD-HHMMSS.ns>-<model>.jsonl (+ .jsonl.meta)`<br>`~/.reasonix/projects/<slug>/sessions/*.jsonl`<br>`~/.reasonix/stats/YYYY-MM-DD.jsonl (per-request tokens)` | 源码/文档 |
| Roo Code | `roo-code` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/rooveterinaryinc.roo-cline/tasks/<id>/ui_messages.json` | 源码/文档 |
| Rovo Dev CLI | `rovo-dev` | `~/.rovodev/sessions/<session-id>/{session_context.json,metadata.json}` | 源码/文档 |
| Trae | `trae` | `~/Library/Application Support/Trae/User/{globalStorage,workspaceStorage/*}/state.vscdb`<br>`~/Library/Application Support/Trae CN/User/{globalStorage,workspaceStorage/*}/state.vscdb`<br>`~/.trae/cli/sessions/YYYY/MM/DD/rollout-*.jsonl` | 源码/文档 |
| VS Code Copilot Chat | `vscode-copilot` | `~/Library/Application Support/Code/User/workspaceStorage/*/chatSessions/*.json(l)`<br>`~/Library/Application Support/Code/User/globalStorage/emptyWindowChatSessions/*.json(l)`<br>`(also Code - Insiders, VSCodium, and ~/.config/<variant> on Linux)` | 源码/文档 |
| Windsurf | `windsurf` | `~/.codeium/windsurf/cascade/<cascade-id>.pb`<br>`~/Library/Application Support/Windsurf/User/{globalStorage,workspaceStorage/*}/state.vscdb` | 源码/文档 |
| ZCode | `zcode` | `~/.zcode/cli/db/db.sqlite (session, model_usage, tool_usage)` | 源码/文档 |
| Zed Agent | `zed` | `~/Library/Application Support/Zed/threads/threads.db`<br>`~/.local/share/zed/threads/threads.db` | 源码/文档 |

说明：

- 「依据」列：**真机验证** = 用真实数据跑通过；**源码/文档** = 按官方源码或文档实现，没有真机样本；**占位** = 没找到公开的本地存储格式，adapter 只登记名字，`detect()` 恒为 False。
- Claude 桌面端的普通聊天只存在服务端，本地没有可读记录；桌面端 Code 标签页的会话就写在 `~/.claude/projects`，已由 Claude Code 统计，不重复计算。
- Orca 自身不产生独立会话：它启动的 Claude、Codex、Cursor 等 agent 会写各自的记录，由对应 adapter 统计。
- Cursor 按其数据目录命名；Grok 指 Grok CLI 与 Grok Bot 桌面端。

## 隐私保证

1. **不联网**：程序启动时把 Python 的 socket 连接函数替换成直接报错，任何代码都发不出网络请求。代码只用标准库，没有第三方依赖。
2. **页面也不联网**：HTML 里的样式、脚本、数据全部内联，没有 CDN、外部字体或图片；页面头部的 Content-Security-Policy 禁止一切网络请求（`connect-src 'none'` 等）。分享图在浏览器本地用 Canvas 画。
3. **只读**：adapter 只读文件。SQLite 数据库一律先复制到系统临时目录再以只读方式打开，原库旁边不会产生锁文件或日志文件；临时副本在运行结束后删除。
4. **不读凭据**：遍历文件时跳过名字里带 auth、token、secret、credential、cookie、key、password、oauth、`.env` 等的文件；读 Cursor 等应用的数据库时只查询会话相关的 key，从不查询登录凭据。
5. **不读对话正文**：统计只用每条记录的时间、角色、模型、token 用量和工具名，以及会话标题/摘要。没有标题的会话才退而取首条提问截断成标题。正文不进入统计，也不写进页面；页面里只有汇总数字和短标签（软件名、模型名、任务类别、标题关键词）。
6. **分享前脱敏**：项目名、可能是专有名词的关键词默认隐藏；需要把 HTML 文件本身发出去时，用 `--strict` 生成，这些标签根本不会写进文件。

## 估价口径

- 价格表在 `data/pricing.json`，单位是美元 / 百万 token，按模型 id 正则匹配，可自行修改。
- 估算公式：非缓存输入 × 输入价 + （输出 + 推理）× 输出价 + 缓存读取 × 缓存读价 + 缓存写入 × 缓存写价。没写缓存价的模型按输入价的 0.1 倍（读）和 1.25 倍（写）估算。
- 源数据自带美元花费的（如 OpenCode、Cline、Pi）优先用源数据。
- 没有公开价格的模型按 0 计，页面会注明数量；本地拿不到 token 的软件（如 Cursor 新版、Grok Bot 桌面端）花费也为 0。
- 这是 **按 API 列表价的估算**，不是真实账单。用订阅（Claude Max、ChatGPT Pro、Cursor Pro 等）的用户实际支出通常远低于此。人民币按固定汇率 7.1 换算。

## 统计口径

- **会话**：每个 harness 的一个对话；子代理（subagent / sidechain）单独计为会话，但不参与任务分类、关键词和「最长会话」。
- **提问**：真人发出的消息，排除工具结果、系统注入、命令回显和其他 agent 代发的消息。
- **AI 回复轮次**：一次模型调用算一轮（同一次调用拆成多行写的只算一次）。
- **token**：输入 + 输出 + 推理 + 缓存读 + 缓存写。缓存读通常占大头，这是 agent 反复读上下文的正常现象。
- **一起度过的时间**：同一会话里相邻事件间隔不超过 30 分钟的部分累加。
- **任务类型**：看会话标题/摘要加上 AI 在会话里调用的工具类型（工具名属于元数据，不是对话内容），用内置规则归类，不调用模型。AI 改过 3 个以上文件的会话算「写代码」（标题明确是修 Bug、写测试、代码审查等的保留细分类）；标题没信息时，联网搜索多的算「调研搜索」，只跑命令的算「部署运维」。「万能问答」「侧边对话」这类长期开着、什么都往里扔的窗口，标题不参与分类，只看工具。没有真人提问的会话（定时任务、其他 agent 发起）归为「自动化任务」。排名按 AI 回复轮次，而不是会话个数，避免一句话的小问题和一下午的大活算成一样。
- **年度关键词**：从会话标题里统计高频词。
- **具体任务（「反复在做的事」卡片和深夜卡）**：直接展示会话标题，脱敏开关打开时（默认）按以下规则处理：项目名、你的用户名、非通用英文词（通常是人名、公司名、内部系统名）、4 位以上的编号、链接、邮箱、@某人、反引号里的内容一律替换成「××」；涉及离职、薪资、健康、证件账号、成人内容等隐私话题的标题整句不显示，改为「一个不便透露的话题」；「万能问答」「侧边对话」这类只是窗口名的标题不算任务。关掉脱敏开关显示原标题；`--strict` 下原标题不写入页面。中文人名无法可靠识别，分享前请自己再看一眼。
- **深夜**：0 点到 5 点之间的真人提问。定时任务、其他 agent 发起的会话不算，避免把「凌晨自动跑的任务」当成你在熬夜。深夜卡会显示当时那个会话的标题；脱敏开着时只显示任务类别，`--strict` 下标题不写入页面。
- **活跃天数 / 连续天数 / 第一次对话**：只算有真人提问的日子。
- **本机口径**：有些软件会把云端的全部历史同步到本机（目前是 Grok Bot 桌面端，可能包含手机等其他设备上的对话）。默认只统计这台电脑开始有本地记录之后的部分，更早的云端历史不计入，页面上会注明；加 `--include-cloud` 可以全部算上。
- **年度人格**：按深夜占比、工具调用密度、使用的软件数、最长会话时长、周末占比、连续天数、token 量、主要任务类型等打分，取最高的一个，另外最多附 3 个副标签。

## 已知限制

- 依赖各软件的本地记录。软件自己清理过的历史（如 Codex 删除或压缩的旧会话、Grok CLI 30 天自动清理）统计不到。
- Codex 的部分旧会话被压缩成 `.jsonl.zst`，Python 3.14 以下没有标准库 zstd，这些文件会跳过（3.14 起自动读取）。
- Cursor 新版本地不写 token，Grok Bot 桌面端本地没有模型和 token 信息，这两者只统计会话、消息和时间。
- 没有真机样本的 adapter 只按源码或文档实现，格式变化后可能读不到；运行时会显示每个 harness 读到多少会话，异常会提示但不会中断。
- 关键词与任务分类是对标题的规则匹配，标题太短或太随意时会归到「其他」；标题脱敏靠规则，中文人名可能漏掉。

## 目录结构

```
ai_wrapped/
  __main__.py      命令行入口（python3 -m ai_wrapped）
  export.py        用本机浏览器离线渲染分享图
  demo.py          示例数据
  runner.py        子进程里跑单个 adapter，并禁用网络
  adapters/        每个 harness 一个模块（下划线开头的是共用的解析代码）
  model.py         统一数据结构 Session / Event
  util.py          只读工具：跳过凭据、SQLite 只读快照、时间解析
  stats.py         汇总统计
  classify.py      本地任务分类与关键词
  persona.py       年度人格与吐槽文案
  pricing.py       估价
  icons.py         从本机 App 包里离线提取图标
  render.py        生成单文件 HTML
  template.html    页面模板（样式和脚本全部内联）
scripts/wrapped.py agent 入口：一键生成分享素材，精简输出
bin/cli.js         npx 入口：找到本机 Python 后调用 scripts/wrapped.py
data/pricing.json  模型价格表
research/          每个 harness 的调研笔记
docs/              README 用的预览图（示例数据，中日英各一套）
SKILL.md           Agent Skill 入口
```
