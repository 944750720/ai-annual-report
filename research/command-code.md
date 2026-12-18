# Command Code（`command_code.py`，commandcode.ai，命令 `cmd`）

## 路径与格式
- `~/.commandcode/projects/<project-slug>/<session-id>.jsonl`；同目录 `.meta.json/.checkpoints.jsonl/.prompts.jsonl/.share.json` 等带第二个点的文件跳过；`~/.commandcode/history.jsonl` 是输入历史，不读。
- pi v3 结构，但 usage/model 在行级：`{type:message, message:{role, content, meta.messageId}, model, usage}`，content 块 `text/thinking/tool_use/tool_result`。
- fork 会复制父会话行，按 `meta.messageId` 去重。
- 测试机：`~/.commandcode` 存在但只有 settings.json，无会话。

## token
有，逐次 `usage{inputTokens(含 cacheRead), outputTokens, cacheReadTokens, cacheWriteTokens, costUsd}`，adapter 已减去缓存。


## 来源
npm command-code 包内 dist/bundled/command-code-knowledge/reference/sessions.md；codeburn docs/providers/command-code.md
