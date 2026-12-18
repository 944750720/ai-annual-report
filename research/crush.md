# Crush（Charm）

测试机：未安装（无 `~/.local/share/crush`，常见项目目录下无 `.crush/`），`detect()` = False，会话数 0。置信度：中（表结构读自官方迁移；token 只有会话级快照）。

## 数据路径
- 每个项目一个库：`<项目>/.crush/crush.db`（`data_directory` 默认 `.crush`，可在配置里改）。
- 全局 `~/.local/share/crush/projects.json`：`{projects:[{path, data_dir, last_accessed}]}`，adapter 据此找到所有 `<data_dir>/crush.db`；再在常见项目目录（深度 ≤3）里补扫 `.crush/crush.db`。同目录的 `crush.json` 是配置，不读。

## 格式
- `sessions`：`id`、`parent_session_id`（子代理）、`title`、`message_count`、`prompt_tokens`、`completion_tokens`、`cost`、`created_at/updated_at`（秒）。
- `messages`：`session_id`、`role`（user/assistant/tool/system）、`parts`（JSON 数组 `[{type, data}]`，type 为 text/reasoning/tool_call/tool_result/finish/...，工具名 `data.name`）、`model`、`created_at`（秒）。

## Token
- 不可得：`sessions.prompt_tokens/completion_tokens` 是最近一次调用的上下文大小（`updateSessionTokenCounters` 直接赋值），不是累计，不能求和。`cost` 是累计值，挂到会话最后一条 assistant 事件上；assistant 事件 token 全为 0。

## 来源
- https://github.com/charmbracelet/crush/blob/main/internal/db/migrations/20250424200609_initial.sql
- https://github.com/charmbracelet/crush/blob/main/internal/message/message.go
- https://github.com/charmbracelet/crush/blob/main/internal/agent/agent.go
- https://github.com/charmbracelet/crush/blob/main/internal/projects/projects.go
- https://github.com/charmbracelet/crush/blob/main/internal/config/load.go
