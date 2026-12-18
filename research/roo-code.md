# Roo Code

测试机：未安装，`detect()` = False，会话数 0。置信度：中高（Cline 分支，格式同源；仓库已于 2026-05 归档）。

## 数据路径
- `~/Library/Application Support/<宿主>/User/globalStorage/rooveterinaryinc.roo-cline/tasks/<taskId>/`（宿主通配扫描，同 Cline）。
- 每个任务：`ui_messages.json`、`api_conversation_history.json`、`history_item.json`（新版，含 `workspace`、`parentTaskId`、`rootTaskId`、`mode`）、`task_metadata.json`；`tasks/_index.json` 为索引。
- 用户在设置里改过「自定义存储路径」的不覆盖。

## 格式
- `ui_messages.json` 同 Cline：`say=task`/`user_feedback` 为用户；`say=api_req_started` 的 JSON 有 `tokensIn/tokensOut/cacheWrites/cacheReads/cost/apiProtocol`；`ask=tool`（`tool` 字段）、`command`、`use_mcp_server`、`new_task` 为工具。
- 模型 id 不在 ui_messages 里：从 `api_conversation_history.json` 的 environment_details 里 `<model>...</model>` 抓（取前 256KB 的最后一个）。
- `parentTaskId` 非空（`new_task` 派生的子任务）→ `is_subagent`。

## Token
- 可得。新版 Roo（带 `apiProtocol` 字段）`tokensIn` = 非缓存输入 + 缓存写 + 缓存读（`calculateApiCost*` 返回 totalInputTokens），adapter 在有 `apiProtocol` 且 tokensIn ≥ 缓存和时减去缓存部分；老版本原样使用。

## 来源
- https://github.com/RooCodeInc/Roo-Code/blob/main/src/shared/globalFileNames.ts
- https://github.com/RooCodeInc/Roo-Code/blob/main/packages/types/src/message.ts
- https://github.com/RooCodeInc/Roo-Code/blob/main/packages/types/src/history.ts
- https://github.com/RooCodeInc/Roo-Code/blob/main/src/core/task/Task.ts
- https://github.com/RooCodeInc/Roo-Code/blob/main/src/shared/cost.ts
