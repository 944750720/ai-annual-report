# Mistral Vibe CLI（`mistral_vibe.py`）

## 路径与格式
- `$VIBE_HOME`（默认 `~/.vibe`）`/logs/session/session_<YYYYMMDD_HHMMSS>_<id8>/`，可被 `VIBE_SESSION_LOGGING__SAVE_DIR` 改。
- `meta.json`：`session_id, parent_session_id, start_time, end_time, title, environment.working_directory, config.active_model, stats`。
- `messages.jsonl`：OpenAI 风格 `role/content/tool_calls[].function.name`，**无逐条时间戳**，adapter 在 start/end 间按序号线性插值。
- 子代理：`parent_session_id` 非空。
- 坑：main 分支在迁移到私有 `logs/session/unified/` 格式（ADR 声明不稳定），未解析；1.x 单 JSON 文件也不解析。

## token
只有会话累计 `stats.session_prompt_tokens / session_completion_tokens`，放到最后一次 assistant 事件；无缓存拆分。


## 来源
https://github.com/mistralai/mistral-vibe/blob/v2.5.0/vibe/core/session/session_logger.py ，v2.5.0/vibe/core/types.py ，docs/adr/0006-local-sessions.md
