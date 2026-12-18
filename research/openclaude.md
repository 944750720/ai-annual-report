# OpenClaude（`openclaude.py`）

## 路径与格式
- `$OPENCLAUDE_CONFIG_DIR` 或 `~/.openclaude`，不读 `~/.claude`、忽略 `CLAUDE_CONFIG_DIR`；会话 `projects/<sanitized-cwd>/<sessionId>.jsonl`，子代理 `<sessionId>/subagents/agent-*.jsonl`。
- 格式与 Claude Code 相同，直接复用 `claude_code._parse_file`，harness 改为 `openclaude`。
- 去重：如果 `~/.openclaude/projects` 解析后与 claude-code 读的目录相同（软链），不检测，避免重复。老版本 OpenClaude 曾写 `~/.claude`，那部分数据会被 claude-code 计入。

## token
有，同 Claude Code（`message.usage`）。模型名可能是非 Anthropic 模型。


## 来源
https://github.com/Twigpine/openclaude/blob/main/src/utils/envUtils.ts ，https://github.com/Twigpine/openclaude/blob/main/src/utils/sessionStorage.ts
