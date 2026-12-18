# Codex（CLI / 桌面 App / IDE 插件）

## 数据路径

根目录：`$CODEX_HOME`，未设置时 `~/.codex`。CLI、Codex 桌面 App、VS Code 插件共用这一套数据。

| 路径 | 内容 | adapter 是否读 |
|---|---|---|
| `sessions/YYYY/MM/DD/rollout-<时间>-<thread_id>[_<page_id>].jsonl` | 会话 rollout（主数据源） | 读 |
| `sessions/**/rollout-*.jsonl.zst`、`archived_sessions/*.jsonl.zst` | 旧分页被 zstd 压缩 | 只有 `compression.zstd` 可用（Python 3.14+）时读，3.12 跳过 |
| `archived_sessions/rollout-*.jsonl` | 归档会话 | 读 |
| `state_<N>.sqlite` 表 `threads` | 每个 thread 的元数据：cwd、title/name、model、source、originator、tokens_used（总量） | 读（取最大 N） |
| `thread_history_<N>.sqlite` 表 `thread_items` / `thread_turns` | 桌面 App 的会话条目投影（用户消息、回复、命令、MCP 调用等，带毫秒时间戳） | 读，补 rollout 缺失的 turn |
| `session_index.jsonl` | `{id, thread_name, updated_at}`，会话标题 | 读 |
| `history.jsonl` | CLI 的提示历史 `{session_id, ts, text}`（测试机不存在） | 读，仅作标题兜底 |
| `auth.json`、`config.toml`、`mcp-oauth-locks/` | 凭据/配置 | 不碰 |
| `logs_2.sqlite` | 滚动日志，只保留近期 | 不读 |
| `~/Library/Application Support/Codex/` | 桌面 App 内置 Chromium 的 profile（Default/、Local State、GPUCache 等），浏览器缓存，与会话统计无关 | 忽略 |

## rollout 格式（每行 `{timestamp, type, payload}`，新版还有 `ordinal`）

- `session_meta`：`id`（thread id）、`cwd`、`originator`（`codex_cli_rs` = CLI，`Codex Desktop` / `codex_work_desktop` = 桌面，`codex_vscode` = IDE；`import-claude-chat` / `local_session_import` / `session-import-cli` = 从 Claude 等导入）、`source`（`vscode`/`cli`/`exec`，或 `{"subagent": ...}`）、`thread_source`（`user`/`subagent`/`guardian_review`/`automation`）、`history_mode: paginated`、`history_base`（分页续接上一页）。
- `turn_context`：每个 turn 的 `model`、`cwd`、`effort`。
- `event_msg`：
  - 旧版：`user_message`（真实用户提示）、`agent_message`、`token_count`。
  - 新版：`task_started`/`task_complete`（带 `turn_id`）、`item_completed`（`UserMessage`、`AgentMessage`、`CommandExecution`、`McpToolCall`、`Extension`(web.search)、`CollabAgentToolCall`、`SubAgentActivity`、`Reasoning` …，带 `started_at_ms`）、`thread_settings_applied`（含 model）、`token_count`。
- `token_usage_record`（新版）：每次模型响应一条，`response_id` + `usage`（单次）+ `thread_token_usage`（累计）。
- `response_item`：`message`（role 为 user 的大量是注入的 AGENTS.md / 环境上下文，不当作用户提示）、`function_call` / `custom_tool_call` / `local_shell_call` / `web_search_call`、`reasoning`（加密）。

## token 口径

- 优先用 `token_usage_record.usage`，按 `response_id` 去重；没有时用 `token_count`：`total_token_usage` 是累计值，相邻两次做差得增量，总量不变的重复事件跳过，差为负或没有上一条时用 `last_token_usage`。
- `input_tokens` 包含 `cached_input_tokens`（以及 `cache_write_input_tokens`），adapter 扣掉后再填；`reasoning_output_tokens` 填 `reasoning_tokens`（它本身包含在 `output_tokens` 里）。
- `state.threads.tokens_used` = `total_tokens`（含缓存），只有总量没有拆分，adapter 不使用。

## 实现要点

- 同一 thread 被分成多页 rollout（文件名 `<thread_id>_<page_id>`），按 `session_meta.id` 合并成一个 Session。分页的 `thread_token_usage` 是从第一页开始累计的，所以不能拿它从 0 做差。
- 用户事件：文件里有 `user_message` 就用它，否则用 `item_completed/UserMessage`；跳过 `<environment_context>` 等注入文本。工具事件：文件里有 `item_completed` 就用它（粒度到每条命令 / MCP 工具），否则用 `response_item` 的调用。
- rollout 读不到的 turn（文件已删或是 .zst），从 `thread_history` 的 `thread_items` 补，按 `turn_id` 去重。补出来的事件**没有 token**，assistant 事件按每条 agentMessage 一个近似。
- 导入会话（originator 含 `import`）：第一条 `turn_context` 之前的内容是从 Claude 等导入的历史，时间戳全是导入时刻，统计会和 claude-code adapter 重复，所以跳过；导入后在 Codex 里继续聊的 turn 照常统计。thread_history 里补的部分同样跳过 `started_at` 早于 thread 创建时间的 turn。
- 子代理：`source` 含 `subagent`、`thread_source` 为 `subagent`/`guardian_review`（自动审批 reviewer，模型 `codex-auto-review`）时 `is_subagent=True`，并去掉其中的 user 事件（那是父代理发的指令）。
- 标题：`session_index.thread_name` > `threads.name` > `threads.title` > `first_user_message` > 首条用户提示。
- `originator` 能区分 CLI / 桌面 / IDE，但 `Session` 没有对应字段，目前没有输出。


## 已知限制

- Python 3.12 没有 zstd，`.jsonl.zst` 全部跳过；这部分 turn 只能从 thread_history 补出事件，没有 token。
- thread_history 只覆盖桌面 App 投影过的 thread；它和 rollout 都没有的 thread（测试机 216 个 guardian 子代理）不输出。
- 12 月以后新建的 thread 在测试机 rollout 和 thread_history 里都没有条目，所以时间范围停在 11-30。
- thread_history 补出的 assistant 事件数是按回复条数估的，不等于模型调用次数。
