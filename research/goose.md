# Goose（Block）

测试机：未安装，`detect()` = False，会话数 0。置信度：中高（表结构读自官方 session_manager.rs）。

## 数据路径
- `~/.local/share/goose/sessions/sessions.db`（主路径）；兼容 `~/Library/Application Support/goose/sessions/`、`~/.local/share/Block/goose/sessions/`。可被 `GOOSE_PATH_ROOT` 覆盖（不读）。
- 旧版 JSONL：同目录 `*.jsonl`（首行元数据，其余每行一条消息）；新版启动时会导入 DB，adapter 只在 DB 里没有该 id 时才读 JSONL。

## 格式（sessions.db）
- `sessions`：`id`、`name`/`description`（标题）、`session_type`（`user`/`sub_agent`…）、`working_dir`、`created_at`（UTC 文本）、`parent_session_id`、`model_config_json.model_name`、`provider_name`、`accumulated_{input,output,cache_read,cache_write}_tokens`、`accumulated_cost`。
- `messages`：`session_id`、`role`、`content_json`（`[{type: text|toolRequest|toolResponse|thinking...}]`，工具名在 `toolRequest.toolCall.value.name`）、`created_timestamp`（秒）、`metadata_json.userVisible`。
- `usage_ledger`（新）：每次调用一行，`created_timestamp`（秒）、`model`、`input_tokens`、`output_tokens`、`cache_read_tokens`、`cache_write_tokens`、`cost`、`is_compaction`。

## Token
- 新版可得（usage_ledger 每次调用）。Goose 规定 `input_tokens` 含缓存读写，adapter 减去缓存得非缓存输入。
- 没有 usage_ledger 的老库：assistant 事件来自 messages（不带 token），会话累计值挂在最后一条 assistant 事件上。
- `toolResponse` 的 user 消息、`userVisible=false` 的注入消息不算用户提问。

## 来源
- https://github.com/block/goose/blob/main/crates/goose/src/session/session_manager.rs
- https://github.com/block/goose/blob/main/crates/oi-kit-provider-types/src/conversation/token_usage.rs
- https://github.com/ccusage/ccusage/tree/main/rust/adapters/goose
