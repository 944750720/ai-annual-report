# Cursor（现名 Grok Build）

adapter：`ai_annual_report/adapters/cursor.py`，NAME=`cursor`，LABEL=`Cursor`。Cursor 已改名 Grok Build，但测试机目录、数据库结构仍是 Cursor 的（`~/Library/Application Support/Cursor`、`~/.cursor`），展示名先沿用 "Cursor"。

## 数据路径与格式

| 来源 | 路径 | 用途 |
|---|---|---|
| IDE 全局库 | `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb`（SQLite，测试机约 97MB + WAL） | 主数据源 |
| IDE 工作区库 | `.../User/workspaceStorage/<hash>/state.vscdb` + `workspace.json` | 工作区路径映射；旧版 `composer.composerData.allComposers`；`aiService.generations` 里的非 composer 生成（Cmd+K 等） |
| CLI（cursor-agent） | `~/.cursor/chats/<md5(cwd)>/<agentId>/store.db`、`~/.cursor/acp-sessions/<id>/store.db` | CLI 会话（测试机不存在，按 CLI 打包代码确认的路径 best-effort） |
| AI 代码追踪 | `~/.cursor/ai-tracking/ai-code-tracking.db` 的 `ai_code_hashes` | 每行是一条 AI 生成代码行的 hash，按 `conversationId` 计数作为 `lines_added` 兜底 |

全局库 `cursorDiskKV` 表（key/value，value 是 JSON 文本）：

- `composerData:<composerId>`：会话元数据。`name`（标题，可能缺）、`createdAt`/`lastUpdatedAt`（epoch ms）、`modelConfig.modelName`（会话所选模型，可能是 `default`）、`subagentInfo`（子代理，含 `parentComposerId`）、`workspaceIdentifier{id,uri}`、`totalLinesAdded/Removed`、`fullConversationHeadersOnly`（测试机新版全部为空）。旧版可能内联 `conversation` 数组。注意该 JSON 里有 `blobEncryptionKey`/`speculativeSummarizationEncryptionKey`，只在内存解析，不输出。
- `composerConvHeaders:<composerId>:<6 位页号>`（新版）：分页的消息顺序列表 `[{bubbleId,type,createdAt,...}]`，按页号拼接即为会话顺序。
- `bubbleId:<composerId>:<bubbleId>`：每条消息。**bubbleId 自身含冒号**（如 `<uuid>/s:0`），必须 `split(":", 2)`。字段：`type`（1=user 2=assistant）、`createdAt`（ISO）、`startedAtMs/completedAtMs`、`text`、`thinking`、`modelInfo.modelName`、`tokenCount{inputTokens,outputTokens}`、`toolFormerData{name,modelCallId,...}`（有它就是一次工具调用）、`isSimulatedMsg`（系统模拟的 user 消息，排除）。旧版用 `timingInfo.clientStartTime` 等。
- `agentKv:blob:<sha256>`：新版 agent 的内容寻址消息块（AI SDK 风格 `{role,content,providerOptions}` 或 protobuf），无时间戳、不直接关联 composer，未使用。
- 另有 `composerHeaders` 表（列 `composerId, workspaceId, createdAt, isSubagent, subagentTypeName, value`），用于补子代理标记和工作区。

查询只用 `cursorDiskKV` 的 `composerData:%`、`composerConvHeaders:%`、`bubbleId:%` 前缀和 `composerHeaders` 表、工作区 `ItemTable` 的两个固定 key；`ItemTable` 全局里的 `cursorAuth/*` 等凭据 key 从不 SELECT。

CLI `store.db`：`meta` 表 value 为 hex 编码的 JSON（`agentId,name,createdAt,lastUsedModel`）；`blobs` 表里 JSON 块是 `{role,content}` 消息，用户输入包在 `<user_query>` 里，工具调用是 assistant content 中 `type=tool-call` 的 part。

## 事件映射

- user：type=1 且非 `isSimulatedMsg`/`isSummary`。
- tool：type=2 且有 `toolFormerData`，tool 取 `name`（如 `run_terminal_command_v2`、`read_file_v2`、`mcp-...`）。
- assistant：同一次模型调用产生的 thinking/text/tool 气泡合并为一个事件。切分规则：user 之后或工具之后出现的 text/thinking 开启新调用；工具气泡的 `modelCallId` 变化也开启新调用。属近似。
- model：气泡 `modelInfo.modelName`，缺失时用 `composerData.modelConfig.modelName`；`default`/`auto` 原样保留。
- 子代理：`composerHeaders.isSubagent`、`subagentInfo`、或 id 以 `task-` 开头（task 工具派生的子会话）。
- project：`workspaceIdentifier.uri` → 工作区 `workspace.json` 的 folder；`empty-window`（未打开文件夹）为空。
- 没有任何事件的会话（草稿、空窗口）不输出。

## token

测试机新版（2026-12，`_v` 18）所有气泡 `tokenCount` 都是 0，`composerData.usageData` 为空，`agentKv` 的 JSON 块里也没有 usage，**测试机拿不到 token**。代码仍会累加旧版气泡里的 `tokenCount`（旧版只有 input/output，没有缓存拆分）。`contextTokensUsed`/`promptTokenBreakdown` 是上下文占用快照，不是消耗量，未使用。


## 已知限制 / 坑

- token 测试机为 0，花费只能靠消息数估算。
- assistant 事件数是按气泡切分的近似值。
- CLI 消息没有逐条时间戳，所有事件用会话 `createdAt`，时段统计会偏。
- `~/.cursor/projects/*/agent-transcripts/*.jsonl` 是 IDE/CLI 会话的引用副本（测试机已被 agent-data-cleanup 清空），与主库重复且无时间戳，不读。
- `agentKv` protobuf 块和 `conversationState` 未解析；若将来 Cursor 停止写 `bubbleId:*`，需要改为解析这些块。
- 很老的版本（`workbench.panel.aichat.view.aichat.chatdata` 聊天面板）未支持。
