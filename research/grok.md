# Grok（grok）

一个 adapter 覆盖两处数据：Grok Build CLI（`~/.local/bin/grok` → `~/.grok/bin/grok`）和 Grok Bot 桌面端（Electron）。

## 数据路径
- **CLI 旧路由（legacy）**：`$GROK_HOME/sessions/<urlencode(cwd)>/<uuid>/`（`GROK_HOME` 缺省为 `~/.grok`）。`summary.json`（`info.id`、`info.cwd`、`generated_title`/`session_summary`、`current_model_id`、`created_at`、`session_kind`、`hidden`、`parent_session_id`）、`updates.jsonl`（ACP 更新流，是权威会话记录）、`signals.json`（token/工具计数）、`chat_history.jsonl`（发给模型的原始消息）。来源：`~/.grok/docs/user-guide/17-sessions.md`，以及 Grok 自带的 `~/.grok/runtime/*/host-dist/skills/shared/resume-session/session_reader.py` 读取逻辑。测试机**没有** `~/.grok/sessions`。
- **CLI daemon 路由（当前默认）**：存储在 `~/.grok/agent-host-daemon/`，全局库 `data.sqlite`（Cursor 风格 `ItemTable`/`cursorDiskKV` KV，只有 execConfig、requestedModel 之类配置，无对话），每会话 `sessions/<id>/session.sqlite`（同为 KV + protobuf）。测试机 `sessions/` 为空；`projects/.agent-data-cleanup-*` 说明 agent-transcripts 有 30 天 TTL 清理。daemon 也会列出 `~/.cursor/chats` 下的 Cursor CLI 会话，那部分由 `cursor` adapter 负责。adapter **不解析** daemon 的 session.sqlite（格式为私有 KV/protobuf，测试机无样本）。
- **Grok Bot 桌面端**：`~/Library/Application Support/Grok Bot/sand-client-persistence/*.blob`。文件名是 key 的小写 base32 编码，解码后形如 `sand.client.slice.account.<acct>.transcript.replicas.<agentId>`（每个 bot/agent 一份对话副本）和 `...roster.last-roster`（agent 列表：`title`/`name`、`path`、`harness`=`temporal`、`isGroup`）。内容是 JSON：`{schemaVersion, value:{entries:[...]}}`。

## 关键字段（桌面 replicas）
- `kind=message, role=user`：用户消息（`content`/`richText`、`timestampMs`）；带 `fromAgent`/`channelSender`/`fromUser` 的是其他 agent 或频道成员转来的，排除。
- `kind=send-message`：bot 发给用户的回复（`message.type` 为 text/widget/attachment/email-draft 等），记为 assistant 事件。
- `kind=message, role=assistant`（带 `toAgent`）：bot 发给其他 agent 的消息，记为 assistant。
- `user-attachment`、`event`（自动化触发）、`voice-call`、`notice` 不计。

## token / 模型
- 桌面端：**不可得**。agent 在云端（`harness: temporal`）运行，本地副本里没有模型 id、usage、工具调用明细；`weekly-usage.cache` 只有百分比额度。
- CLI legacy：summary 提供 `current_model_id`；token 按 best-effort 从 `_x.ai/session/update` 的 `turn_completed`（或任何带 usage 的更新）提取，每轮只记一次；全会话都没有时退回 `signals.json` 总量挂在最后一个 assistant 事件。字段名未经测试机样本验证。
- CLI 工具调用：`tool_call`（按 `toolCallId` 去重），工具名取 `_meta["x.ai/tool"].name`。

## 坑
- `sand-secrets.json`、`Cookies`、`Local Storage`、`~/.grok` 下 auth 文件均不打开（`safe_files` 自动过滤）。
- 桌面 replica 是客户端缓存的副本，可能不是服务器端完整历史。
- legacy `updates.jsonl` 每行时间戳字段名未确认；缺失时沿用上一条已知时间（起点为 `summary.created_at`）。
