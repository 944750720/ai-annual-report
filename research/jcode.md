# jcode（`jcode.py`，1jehuang/jcode）

## 路径与格式
- `$JCODE_HOME` 或 `~/.jcode`，`sessions/session_*.json` 快照 + `session_*.journal.jsonl` 追加日志（`append_messages`，按 message id 合并）。
- 顶层：`id, title, custom_title, created_at, model, working_directory, messages[]`；消息 `{id, role, content[] (text/tool_use/tool_result), display_role?, timestamp?, token_usage?}`；带 `display_role` 的跳过，含 tool_result 的 user 消息不算用户提示。
- 消息无时间戳时退回上一条消息或会话 `created_at`。模型只有会话级。

## token
有，assistant 消息 `token_usage{input_tokens, output_tokens, cache_read_input_tokens, cache_creation_input_tokens}`，逐请求。


## 来源
https://github.com/1jehuang/jcode （crates/jcode-session-types/src/lib.rs、crates/jcode-base/src/session/journal.rs），tokscale crates/tokscale-core/src/sessions/jcode.rs
