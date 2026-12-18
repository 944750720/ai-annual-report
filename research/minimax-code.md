# MiniMax Code（`minimax_code.py`，命令 `mcode`）

## 路径与格式
- MiniMax-AI/minimax-code，内置 pi-mono。数据目录 `$MINIMAX_DATA_DIR` / `$MAVIS_DATA_DIR` / `~/.minimax`（profile 为 `~/.minimax-<profile>`；`~/.minimax-code` 是安装目录，排除）。
- `v2/sqlite/runtime-state.sqlite`：`local_runtime_sessions(session_id, record_json)`、`local_runtime_message_rows(session_id, role, created_at_ms, data_json)`、`local_runtime_token_usage(session_id, model, ts, input/output/reasoning/cache_read/cache_write_tokens, cost_usd)`。
- `record_json`/`data_json` 内部字段（标题、cwd、工具块）未核实，按常见键名 best-effort。

## token
有，按 turn 逐行，直接作为 assistant 事件。


## 来源
https://github.com/MiniMax-AI/minimax-code （packages/shared/src/local-runtime-paths.ts、packages/local-runtime/src/persistence/db.ts、docs/installation.md）
