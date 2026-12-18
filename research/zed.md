# Zed Agent Panel（`zed.py`）

## 数据路径
- macOS：`~/Library/Application Support/Zed/threads/threads.db`
- Linux：`~/.local/share/zed/threads/threads.db`（adapter 也会看）

## 格式
SQLite 表 `threads`：`id`、`summary`、`updated_at`(RFC3339)、可选 `created_at`、`folder_paths`（换行分隔）、`data_type`（`json` / `zstd`）、`data`(BLOB)。
解开后的线程 JSON：`title`、`model{provider, model}`、`messages[]`（`{"User":{content:[{"Text":..}]}}`、`{"Agent":{content:[Text/Thinking/ToolUse{name}]}}`）、`request_token_usage{<请求id>: {input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens}}`、`cumulative_token_usage`、`imported`。

## token
JSON 可读时可得：每个 `request_token_usage` 条目算一次 assistant 调用（Anthropic 口径，input 不含缓存）；没有逐请求数据时用 `cumulative_token_usage`。
消息本身没有时间戳：用户事件记在 `created_at`（没有则 `updated_at`），assistant / 工具事件记在 `updated_at`。

## 坑
- 默认 `data_type=zstd`，Python 3.12 标准库解不开：只产出元数据（`summary` 作标题，一个 user 事件记在线程时间）。Python 3.14+ 用 `compression.zstd` 读全量。
- `imported: true` 的线程是从外部 ACP agent 导入的，跳过。
- 测试机未安装，未实测。

## 来源
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/zed.rs
- https://github.com/kenn-io/agentsview/blob/main/internal/parser/zed_paths.go 、testdata/zed/thread.json

置信度：路径/表结构高；3.12 下只有会话数与时间。
