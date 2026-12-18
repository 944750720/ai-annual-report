# Copilot CLI（copilot-cli）

## 数据路径
- `~/.copilot/session-state/<id>/events.jsonl`：当前主格式，每会话一个目录；同目录 `workspace.yaml` 有 `cwd`、`name`（用户命名标题）、`summary`、`client_name`（如 `vscode-agent-host`，即 VS Code 里通过 Copilot CLI 运行时跑的 agent 会话也落在这里）。
- `~/.copilot/session-state/<id>.jsonl`：旧版扁平布局，事件格式相同，也兼容。
- `~/.copilot/session-store.db`（SQLite）：`sessions`/`turns`/`assistant_usage_events` 等表，与 events.jsonl 内容重复，只对没有 events 文件的会话 id 做兜底。
- `~/.copilot/history-session-state/*.json`：更早版本（timeline + chatMessages），best-effort 兼容。
- `chats/<id>/` 只是"聊天"会话的空工作目录；`logs/` 是进程日志，不含会话统计；`credential-proxy-ca/`、`ide/*.lock`、`mcp-config.json` 不读。
- 支持 `COPILOT_HOME`、`XDG_CONFIG_HOME/.copilot`。

## 格式与关键字段（events.jsonl）
每行 `{type, data, id, parentId, timestamp, agentId?}`。
- `session.start`：`selectedModel`（带 provider 前缀，如 `customendpoint/...`）、`context.cwd`、`copilotVersion`。
- `user.message`：`content`。`content` 为空的是 autopilot 自动续跑（只有 `transformedContent` 注入的系统上下文），排除；带 `agentId` 的是发给子代理的提示，排除。
- `session.usage_record`（新）/`assistant.usage`（旧）：每次模型调用一条，`usage.model`、`inputTokens`、`outputTokens`、`cacheReadTokens`、`cacheWriteTokens`、`reasoningTokens`、`cost`（BYOK 为 0，不是美元）。
- `assistant.message`：`model`、`apiCallId`；同一 apiCallId 可能多条。
- `tool.execution_start`：`toolName`。
- `session.shutdown`：每次退出写一次**累计**快照（`modelMetrics`、`codeChanges.linesAdded/Removed`）。
- `subagent.*` 及带顶层 `agentId` 的事件属于内联子代理，adapter 拆成 `<id>:<agentId>` 的 `is_subagent=True` 会话。

## token
- 可得。按 `usage.accounting.usageId`（缺时 `apiCallId`）去重；新版部分记录没有 `apiCallId`，只有 `accounting.usageId`。
- `inputTokens` **包含**缓存读（实测 input 229765 / cacheRead 229568），adapter 减去 cacheRead+cacheWrite 得到非缓存输入（仅当二者之和不超过 input）。
- 没有 usage 记录的 `assistant.message` 记为 0 token 的 assistant 事件；完全没有 usage 记录的旧会话，用相邻 `session.shutdown` 累计值做差分摊到 assistant 事件上。
- 模型 id 原样保留（BYOK/自定义端点会是 `MyCompany DS/vllm/deepseek-chat` 这种带斜杠的名字）。

## 坑
- events.jsonl 可能几 MB（含 hook、permission、binary_asset 等大量噪声事件），逐行流式读。
- session-state 下多数目录是空的或只有 `inuse.*.lock`，不是会话。
- `lines_added/removed` 取 shutdown 快照最大值。
