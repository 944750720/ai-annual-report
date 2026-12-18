# Orca 支持的 agent harness 清单

来源：
- `orca agent-context --json` 列出的 agent：claude、codex、copilot、cursor、antigravity、dsh、muse、zcode、opencode、opencode2、continue、devin、pi。这里没有完整枚举，只写了「a wrong id lists them all」。
- 完整 id 表取自 `/Applications/Orca.app/Contents/Resources/app.asar`，是 agent id → 遥测 key 的映射，共 47 个。展示名取自同文件的标签表。还有一张会话搜索支持表，在默认列表之外另有 codebuddy、zcode、qoder，以及 jcode。

测试机安装状态的判断方式：PATH 里的命令（`command -v`）、`/Applications` 下的 app、`~` 下的数据目录。只做了静态检查，没有运行这些命令。

| id | 展示名 | 测试机 |
|---|---|---|
| claude | Claude Code | 已装（`claude` 在 PATH；`~/.claude`） |
| claude-agent-teams | Claude agent teams（Orca 包装） | 已装（`~/.orca/claude-agent-teams-bin`） |
| codex | Codex CLI | 有数据目录 `~/.codex`，PATH 里没有 `codex` |
| cursor | Cursor CLI | 已装（`cursor-agent`/`agent`、Cursor.app、`~/.cursor`） |
| antigravity | Antigravity CLI | 已装（`agy`、Antigravity.app、`~/.gemini/antigravity`） |
| grok | Grok Build | 已装（`~/.local/bin/grok`、Grok Bot.app、`~/.grok`） |
| copilot | GitHub Copilot CLI | 有数据目录 `~/.copilot`，PATH 里没有 `copilot` |
| gemini | Gemini CLI | 没有 `gemini` 命令（`~/.gemini` 是 antigravity 在用） |
| muse | Muse Code | 疑似：有 `/Applications/Muse.app`（com.meta.endo），未确认是否就是这个 agent；PATH 里没有 `muse` |
| dsh | DeepSeek Harness | 未装 |
| zcode | zcode | 未装 |
| opencode | OpenCode | 未装 |
| opencode2 | OpenCode 2 | 未装 |
| pi | pi | 未装 |
| omp | OMP | 未装 |
| prime-agent | prime-agent | 未装 |
| codebuddy | CodeBuddy Code | 未装 |
| openclaude | openclaude | 未装 |
| autohand | autohand | 未装 |
| mimo-code | MiMo Code | 未装 |
| minimax-code | minimax-code | 未装 |
| qoder | qoder | 未装 |
| qoder-cn | qoder-cn | 未装 |
| aider | aider | 未装 |
| goose | Goose CLI | 未装 |
| amp | amp | 未装 |
| kilo | Kilo CLI | 未装 |
| kiro | kiro | 未装 |
| crush | crush | 未装 |
| aug | Auggie | 未装 |
| cline | cline | 未装 |
| codebuff | codebuff | 未装 |
| freebuff | freebuff | 未装 |
| command-code | command-code | 未装 |
| continue | continue | 未装 |
| droid | droid | 未装 |
| kimi | Kimi Code | 未装 |
| mistral-vibe | mistral-vibe | 未装 |
| qwen-code | Qwen Code | 未装 |
| rovo | rovo | 未装 |
| hermes | Hermes Agent | 未装 |
| openclaw | openclaw | 未装 |
| devin | Devin CLI | 未装 |
| ante | ante | 未装 |
| trae | trae | 未装 |
| reasonix | reasonix | 未装 |
| jcode | jcode | 未装 |

备注：
- `~/Library/Application Support/orca/acp-listing-sessions/` 下有 aug、copilot、dsh、hermes、kimi、omp、opencode、opencode2 的空目录。这只说明 Orca 支持用 ACP 列出它们的会话，不代表测试机装了这些 agent。
- Orca 的 hook 脚本只装了 antigravity、claude、codex、cursor、grok 五个（`~/.orca/agent-hooks`）。模型目录 `agent-model-catalog.db` 也只有这五个 provider。
