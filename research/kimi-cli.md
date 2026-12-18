# Kimi CLI（`kimi_cli.py`）

## 数据路径
- `~/.kimi/sessions/<md5(工作目录)>/<session_id>/wire.jsonl`（`KIMI_SHARE_DIR` 可改根目录），同目录还有 `context.jsonl`、`state.json`；子代理在 `<session>/subagents/<id>/wire.jsonl`。
- 工作目录映射：`~/.kimi/kimi.json` 的 `work_dirs[].path`，目录名是其 md5（非本地 kaos 时前缀 `<kaos>_`）。
- Kimi Code / Kimi 桌面版（Kimi Work）：`~/.kimi-code/sessions/.../agents/<agent>/wire.jsonl`、`~/Library/Application Support/kimi-desktop/daimon-share/daimon/runtime/kimi-code/home/sessions/...`。

## 格式
- 首行 `{"type":"metadata","protocol_version":...}`，之后每行 `{"timestamp": 秒(float), "message": {"type": ..., "payload": {...}}}`。
- `TurnBegin.user_input` / `SteerInput.user_input` = 用户提示；`ToolCall.function.name` = 工具；`StatusUpdate.token_usage` + `message_id` = 一次模型响应的用量。
- 标题：`state.json.custom_title`（旧版 `metadata.json.title`），否则首条 TurnBegin 文本。
- Kimi Code 新格式（tokscale 所述）：行级 `type`，`llm.request` 带 `model`，`usage.record`（`usageScope=turn`）带 `usage`、`time`(ms)。adapter 尽力兼容，用户/工具事件字段名未经验证。

## token
可得：`input_other`（不含缓存）、`output`、`input_cache_read`、`input_cache_creation`。同一 `message_id` 多次 StatusUpdate 取最后一次。
模型名：wire 里没有；模型只在 `~/.kimi/config.toml`，该文件含 API key，adapter 不读，model 留空。

## 坑
- 父 wire 里的 `SubagentEvent` 是子代理事件的镜像，adapter 不重复计数，子代理按自己的 wire 文件单独成会话并标 `is_subagent`。
- 测试机未安装，未实测。

## 来源
- https://github.com/MoonshotAI/kimi-cli/tree/main/src/kimi_cli （session.py、metadata.py、share.py、session_state.py、wire/file.py、wire/types.py）
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/kimi.rs
- https://github.com/kenn-io/agentsview/tree/main/internal/parser/testdata/kimi

置信度：经典 Kimi CLI 高；Kimi Code 新格式中低。
