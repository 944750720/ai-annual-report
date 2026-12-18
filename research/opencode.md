# OpenCode（sst/opencode → anomalyco/opencode）

测试机：未安装，`detect()` = False，会话数 0。置信度：中高（表结构直接读自官方源码迁移文件）。

## 数据路径（macOS 同 Linux，走 XDG）
- `~/.local/share/opencode/opencode.db`（stable/latest 渠道）；其它渠道 `opencode-<channel>.db`。1.2.0 起首次启动把旧 JSON 迁进 SQLite。
- 旧版 JSON：`~/.local/share/opencode/storage/session/<projectID>/ses_*.json`、`storage/message/<sessionID>/msg_*.json`、`storage/part/<messageID>/prt_*.json`（更老的 0.x 是 `storage/session/{info,message,part}/...`，也兼容）。
- 迁移后 JSON 目录可能还留着：按 session id 去重，DB 优先。

## 格式
- v1 表：`session(id, parent_id, directory, title, time_created, summary_additions, summary_deletions, ...)`、`message(id, session_id, time_created, data JSON)`、`part(id, message_id, session_id, data JSON)`。
- `message.data`：`role`、`time.created`（ms）、`modelID`、`providerID`、`cost`、`tokens{input,output,reasoning,cache{read,write}}`、`path.cwd`。
- `part.data.type`：`text`（`synthetic`/`ignored` 为注入内容，排除）、`tool`（`tool` 为工具名，`state.time.start`）、`step-finish` 等。
- 2026 年中后的 v2：`session` 改名 `session_v2`；新增 `session_message(id, session_id, type, seq, time_created, data)`，`type` 为 user/assistant/synthetic/system/shell/compaction…；assistant 的 `data.model{id,providerID}`、`tokens`（同上结构）、`cost`、`content[]`（`type: tool` 带 `name`）；`session_part`（`type='tool'`，`data.name`）。adapter 对同一会话优先读 v1 `message`，没有才读 `session_message`。

## Token
- 每次模型调用一条 assistant message，带完整 token 与 cost，可直接用。`tokens.input` 为非缓存输入（v2 源码 `input: nonCachedInputTokens`）。
- 子会话（task 工具派生）`parent_id` 非空 → `is_subagent`。

## 来源
- https://github.com/anomalyco/opencode/blob/dev/packages/core/src/database/migration/20260127222353_familiar_lady_ursula.ts
- https://github.com/anomalyco/opencode/blob/dev/packages/core/src/database/migration/20260510033149_session_usage.ts
- https://github.com/anomalyco/opencode/blob/dev/packages/core/src/database/migration/20260804233008_loose_psylocke.ts
- https://github.com/anomalyco/opencode/blob/dev/packages/schema/src/session-message.ts
- https://github.com/anomalyco/opencode/blob/dev/packages/core/src/session/usage.ts
- https://github.com/Kilo-Org/kilocode/blob/main/packages/opencode/src/kilocode/storage/json-migration.ts （JSON 目录布局）
- https://learnopencode.com/en/changelog/v1.2.0
