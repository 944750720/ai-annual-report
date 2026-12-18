# Cline

测试机：未安装（各 VS Code 系宿主的 globalStorage 下都没有 `saoudrizwan.claude-dev`，也没有 `~/.cline`），`detect()` = False，会话数 0。置信度：中高（legacy 任务格式成熟；SDK 新格式按官方 contract 文档写，未实测）。

## 数据路径
1. 旧版/VS Code 扩展任务：`~/Library/Application Support/<宿主>/User/globalStorage/saoudrizwan.claude-dev/tasks/<taskId>/`，宿主用通配扫描（Code、Code - Insiders、Cursor、Windsurf、Antigravity、VSCodium、Trae、Kiro…），外加 `~/.vscode-server` 等远程目录。任务索引 `.../state/taskHistory.json`。
2. Cline CLI / JetBrains：`~/.cline/data/tasks/<taskId>/`（同格式），索引 `~/.cline/data/tasks/taskHistory.json`。
3. Cline SDK（新 CLI 和新版扩展走 SDK）：`~/.cline/data/sessions/<id>/<id>.json`（manifest：cwd、model、provider、started_at、metadata.title）+ `<id>.messages.json`；子代理是同目录下其它 stem 的 `*.messages.json`。`~/.cline/data/db/sessions.db` 只是索引，不读。`~/.cline/data/secrets.json` 不碰。

## 格式（任务目录）
- `ui_messages.json`：`ClineMessage[]`，`{ts, type: ask|say, say|ask, text, partial, modelInfo{providerId, modelId, mode}}`。
  - 用户：`say=task`（首条）、`say=user_feedback`。
  - 模型调用：`say=api_req_started`，`text` 是 JSON：`tokensIn/tokensOut/cacheWrites/cacheReads/cost`；同一 ts 原地改写，按 ts 去重。很老的任务 token 在随后的 `api_req_finished` 里，adapter 兼容。
  - 工具：`ask/say=tool`（text JSON 的 `tool` 字段）、`command`、`use_mcp_server`、`browser_action_launch`。
  - `say=subagent_usage`：子代理汇总用量，作为一条 assistant 事件计入。
- `task_metadata.json` 的 `model_usage[{ts, model_id}]`：按时间给模型 id（消息没带 `modelInfo` 时用）。
- `api_conversation_history.json`：只读前 256KB 用正则抓 `# Current Working Directory (...) Files` 作为项目。
- SDK `messages.json`：`{version:1, agent, sessionId, messages:[{role, content[], ts, modelInfo{id,provider}, metrics{inputTokens,outputTokens,cacheReadTokens,cacheWriteTokens,cost}}]}`；只有一轮的最后一条 assistant 带 metrics；`tool_result` 在 user 消息里，排除。

## Token
- 可得。`tokensIn` 在 Anthropic 路径不含缓存，OpenAI 兼容路径可能含缓存读，Cline 没记录协议，adapter 原样使用（可能对 OpenAI 系模型略高估输入）。

## 来源
- https://github.com/cline/cline/blob/main/apps/vscode/src/shared/ExtensionMessage.ts
- https://github.com/cline/cline/blob/main/apps/vscode/src/core/storage/disk.ts
- https://github.com/cline/cline/blob/main/apps/vscode/src/hosts/vscode/vscode-to-file-migration.ts
- https://github.com/cline/cline/blob/main/apps/vscode/src/shared/HistoryItem.ts
- https://github.com/cline/cline/blob/main/.clinerules/storage.md
- https://github.com/cline/cline/blob/main/sdk/packages/core/docs/messages-contract-v1.md
- https://github.com/cline/cline/blob/main/sdk/packages/shared/src/storage/paths.ts
