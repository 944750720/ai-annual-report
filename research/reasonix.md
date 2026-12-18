# Reasonix（`reasonix.py`，esengine/DeepSeek-Reasonix）

## 路径与格式
- `$REASONIX_STATE_HOME` / `$REASONIX_HOME` / `~/.reasonix`；会话 `sessions/<YYYYMMDD-HHMMSS.ns>-<model>.jsonl`，桌面版 `projects/<slug>/sessions/`，子代理文件名以 `subagent-` 开头；`.jsonl.meta`（`id, custom_title, topic_title, workspace_root`）。`.events.jsonl/.execution.jsonl` 等 sidecar 跳过。
- 会话行是 OpenAI 风格消息：`role, content, tool_calls[{name}], tool_call_id, createdAt(ms), modelRef(provider/model)`，无 token。
- token 在 `stats/YYYY-MM-DD.jsonl`，每请求一行（`ts, model, prompt, completion, reasoning, cache_hit, cache_miss, cache_write`），**不带 session id**；adapter 按时间窗（±5 分钟）归到非子代理会话，归不上的按天放进 `stats-<日期>` 会话。有 stats 时 assistant 事件只来自 stats，避免重复计调用。

## token
有（stats 逐请求）；input 取 `cache_miss`，cache_read 取 `cache_hit`。


## 来源
https://github.com/esengine/DeepSeek-Reasonix/blob/studio/docs/CONFIG_PATHS.md ，internal/state/sessionstore/*.go ，internal/state/stats/record.go
