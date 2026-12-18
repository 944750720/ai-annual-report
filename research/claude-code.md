# Claude Code

## 数据路径
- `~/.claude/projects/<cwd 编码>/<sessionId>.jsonl`：主会话（CLI 和 Claude 桌面端 Code 标签页都写这里，`entrypoint` 分别为 `cli` / `claude-desktop`，另有 `orca` 等）。
- `~/.claude/projects/<cwd>/<sessionId>/subagents/agent-<id>.jsonl`，以及 `subagents/workflows/<wf>/agent-<id>.jsonl`：子代理，行上 `isSidechain=true`。旁边的 `*.meta.json` / `*.prefix.json` / `custom-title.json` / `*.desktop-released.json` 是元数据，adapter 不读。
- 备选：`$CLAUDE_CONFIG_DIR/projects`（可逗号分隔多个）、`~/.config/claude/projects`（测试机不存在）。按真实路径去重。

## 格式与关键字段
每行一个 JSON，`type` 有 user / assistant / custom-title / ai-title / summary / cost-state / system / attachment / api-request 等 30 余种，只用前几种。
- assistant：`message.id`、`message.model`、`message.usage`（`input_tokens` 不含缓存，`cache_read_input_tokens`、`cache_creation_input_tokens`、`output_tokens_details.thinking_tokens`）。同一次模型调用的 thinking / text / tool_use 各写一行，共用 `message.id` 和重复的 usage，按 id 分组、各字段取最大值，一次调用一个事件。`<synthetic>` 模型与 `isApiErrorMessage` 丢弃。
- tool：assistant 内容里的 `tool_use` / `server_tool_use` 块，按块 id 去重，`tool` 取 `name`（含 `mcp__*`）。
- user：排除 `tool_result`、`isMeta`、`isCompactSummary`、`isVisibleInTranscriptOnly`、`promptSource=system`、`turnOrigin`/`origin.kind` 非 human（peer、task_notification、scheduled、host_synthetic、sdk、auto_continuation）；去掉 `<system-reminder>` 块后，以 `<command-name>`、`<command-message>`、`<local-command-*>`、`<bash-*>`、`<task-notification>`、`[Request interrupted`、续写摘要开头的也排除。纯图片消息计为 user 但无文本。子代理文件里的 user 全是父代理写的 prompt，不计。
- 标题：`custom-title` > `ai-title` > `summary` > 首条用户消息。project 用首个 `cwd`。`cost-state` 行的 `totalLinesAdded/Removed` 填到 lines_added/removed。

## 坑
- resume / fork / 桌面端重开会话会把历史整段复制到新文件（uuid、message.id、timestamp 完全相同，sessionId 可能被改写）。测试机 487 个文件里约一半的 message.id 出现在多个文件。做法：按文件创建时间（st_birthtime）排序，全局按 message.id、user uuid、tool_use id 去重，先出现的文件拿到记录；去重后为空的文件不产出会话。
- 一个 sessionId 可能出现在多个目录（relocated / worktree），session_id 冲突时加目录名后缀。
- 桌面端 Code 标签页的元数据在 `~/Library/Application Support/Claude/claude-code-sessions/.../local_*.json`，其 `cliSessionId` 全部能在 `~/.claude/projects` 找到 transcript（测试机 141/141），所以由本 adapter 统一计入，claude-desktop 不重复产出。
- 有约 59 个主会话没有 user 事件：由定时任务、其他 agent（peer）或编排器驱动，或其用户消息已归属到被复制的原会话。
- cost 没按事件填（`cost-state` 只有会话累计值），cost_usd 留空。
