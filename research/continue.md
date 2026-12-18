# Continue（continue.dev 扩展 / cn CLI）

测试机：未安装（无 `~/.continue`），`detect()` = False，会话数 0。置信度：中（会话文件格式来自源码类型定义；缺消息级时间戳）。

## 数据路径
- `~/.continue/sessions/sessions.json`：索引 `[{sessionId, title, dateCreated, workspaceDirectory, messageCount}]`。
- `~/.continue/sessions/<sessionId>.json`：单个会话。`CONTINUE_GLOBAL_DIR` 可改根目录（不读）。
- `~/.continue/dev_data/devdata.sqlite` 的 `tokens_generated(model, provider, tokens_prompt, tokens_generated, timestamp)` 及 `dev_data/0.2.0/*.jsonl`：全局按次统计，含自动补全，无会话归属，adapter 不读，以免和会话内 usage 重复。

## 格式
- Session：`sessionId`、`title`、`workspaceDirectory`（`file://` URI）、`history[]`、`chatModelTitle`、`usage{promptTokens, completionTokens, promptTokensDetails{cachedTokens, cacheWriteTokens}, totalCost}`（新版才有）。
- history 项：`message{role: user|assistant|thinking|tool|system, content, toolCalls[].function.name, usage}`、`promptLogs[].modelTitle`。
- 消息没有时间戳：全部事件用 `dateCreated`（缺失时用文件 mtime）。模型只有展示名（如 "GPT-5"），不是原始 id。

## Token
- 新版 assistant 消息带 `usage`：OpenAI 系 `promptTokens` 含缓存读，Anthropic 不含（有 `cacheWriteTokens` 字段时视为 Anthropic，不减）。没有消息级 usage 时用会话 `usage` 挂到最后一条 assistant 上，并带 `totalCost`。老会话无 token。

## 来源
- https://github.com/continuedev/continue/blob/main/core/index.d.ts （Session、ChatHistoryItem、Usage）
- https://github.com/continuedev/continue/blob/main/core/util/paths.ts
- https://github.com/continuedev/continue/blob/main/core/data/devdataSqlite.ts
- https://github.com/continuedev/continue/blob/main/core/llm/llms/Anthropic.ts
