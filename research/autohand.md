# Autohand Code CLI（`autohand.py`）

## 路径与格式
- `$AUTOHAND_HOME` 或 `~/.autohand`，`sessions/<uuid>-<ms>/`：`metadata.json`（`sessionId, projectPath, model, title, usage`）、`conversation.jsonl`（`role, content, timestamp ISO, toolCalls`）。
- 根目录 `sessions/index.json` 是索引，不需要读。

## token
只有会话累计 `metadata.usage{promptTokens, completionTokens, cacheReadTokens, cacheWriteTokens, tokenUsageStatus}`，放到最后一次 assistant 事件；`tokenUsageStatus=unavailable` 时不计。


## 来源
https://github.com/autohandai/code-cli （src/constants.ts、src/session/SessionManager.ts、src/session/types.ts）
