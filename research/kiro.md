# AWS Kiro / Kiro CLI / Amazon Q Developer CLI（`kiro.py`）

## 数据路径与格式
| 来源 | 路径 | 内容 |
|---|---|---|
| Kiro CLI / Amazon Q CLI（SQLite） | `~/Library/Application Support/kiro-cli/data.sqlite3`、`.../amazon-q/data.sqlite3`（Linux `~/.local/share/...`） | 表 `conversations_v2(key=cwd, conversation_id, value JSON, created_at, updated_at)`；旧表 `conversations(key=cwd, value)` 每个目录只留最近一个会话 |
| Kiro CLI 文件版 | `~/.kiro/sessions/cli/<id>.json` + 同名 `.jsonl` | header：`session_id`、`cwd`、`title`、`created_at`、`session_state.rts_model_state.model_info.model_id`、`conversation_metadata.user_turn_metadatas[]`；jsonl：`kind`=`Prompt`/`AssistantMessage`/`ToolResults`，`data.content[{kind,data}]`、`data.meta.timestamp`(秒) |
| Kiro IDE 新版 | `~/Library/Application Support/Kiro/User/globalStorage/kiro.kiroagent/workspace-sessions/<b64 路径>/<uuid>.json` + 同目录 `sessions.json` | `sessionId`、`title`、`workspaceDirectory`、`history[{message{role,content,id}, executionId}]`；索引里有 `dateCreated` |
| Kiro IDE 旧版 | `.../kiro.kiroagent/<ws-hash>/<hash>.chat` | `executionId`、`chat[{role: human/bot/tool, content}]`、`metadata{modelId,startTime,endTime}` |
| Kiro IDE（tokscale 所述另一布局） | `~/.kiro/sessions/<ws>/sess_<uuid>/session.json` + `messages.jsonl` | `payload.type`=user/assistant/tool_call/tool_result，带 ISO `timestamp` |

SQLite `value`：`history[]` 每项 `{user{content{Prompt{prompt}} | ToolUseResults, timestamp, env_context}, assistant{Response | ToolUse{tool_uses[{name}]}}, request_metadata{request_start_timestamp_ms, stream_end_timestamp_ms, model_id, …}}`；更老版本是 `[user, assistant]` 二元组，adapter 兼容。

## token
大多拿不到。Kiro 按 credit 计费，Auto 模型的 token 计数为 0；只有 `request_metadata` 或 `user_turn_metadatas` 里出现 `input_token_count` / `output_token_count` / `cache_*` 时才填。credit（`metering_usage`、`usage_info`）没有换算成美元，`cost_usd` 留空。

## 坑
- IDE 新版消息没有逐条时间戳：用户事件记在 `dateCreated`（缺省用文件创建时间），assistant 记在文件修改时间。
- 新版会话引用的 `executionId` 对应旧版 `.chat` 执行日志，adapter 跳过已被引用的 `.chat`，避免重复。
- 多个来源可能是同一会话：按 session id 去重。
- 测试机未安装，未实测。

## 来源
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/kiro.rs
- https://github.com/kenn-io/agentsview/blob/main/internal/parser/kiro_ide.go 、kiro_sqlite.go 及 testdata/kiro*
- https://github.com/aws/amazon-q-developer-cli （conversations 表的来源项目）

置信度：SQLite 与 CLI 文件中高；IDE 中（格式随扩展版本变化）。
