# Devin CLI（`devin.py`，Cognition）

## 路径与格式
- `${XDG_DATA_HOME:-~/.local/share}/devin/cli/sessions.db`（SQLite），`DEVIN_SESSIONS_DIR` 可挪；federal 版 `cli-federal/`；2026.3.20 前旧路径 `~/.local/share/cognition/cli/`（现为软链，按 realpath 去重）。
- 表：`sessions(id, working_directory, model, title, …)`、`message_nodes(session_id, created_at 秒, chat_message JSON)`；`chat_message.role`、`tool_calls[].name`、`metadata.{request_id, generation_model, is_user_input, metrics}`。
- `DEVIN_SESSION_STORE=files` 时为 `sessions/<id>/{meta.json,log.jsonl}`，按 `node.id` 取最后版本。
- 表结构来自第三方逆向，官方只确认是 SQLite。

## token
有，逐请求 `metadata.metrics{input_tokens,output_tokens,cache_read_tokens,cache_creation_tokens}`，按 request_id 去重；会话级 `model` 可能是 `adaptive` 等路由名，模型取 `generation_model`。


## 来源
https://docs.devin.ai/federal/air-gapped/on-disk-formats ，https://docs.devin.ai/cli/changelog/stable ，github.com/junhoyeo/tokscale（crates/tokscale-core/src/sessions/devin.rs），codeburn docs/providers/devin.md
