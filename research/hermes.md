# Nous Research Hermes Agent（`hermes.py`）

## 路径与格式
- `$HERMES_HOME` 或 `~/.hermes`，主存储 SQLite `state.db`；profile 在 `profiles/<name>/state.db`。`sessions/*.jsonl` 只是写库失败时的应急转储，不读。
- `sessions`：`id, source, parent_session_id, model, model_config, title, cwd, started_at/last_activity_at`（epoch 秒），累计 token 与费用。
- `messages`：`session_id, role, content, tool_calls(JSON), timestamp`。
- 子代理：`source='tool'` 或 `model_config` 含 `_delegate_from/_subagent_id`；branch/compression 的子会话不算子代理。

## token
只有累计：优先 `session_model_usage`（按模型），否则 `sessions` 表累计列；放到会话最后一次 assistant 事件上（多模型时额外追加）。


## 来源
https://github.com/NousResearch/hermes-agent/blob/main/persistence/sqlite/_schema_ddl.py ，hermes_constants.py
