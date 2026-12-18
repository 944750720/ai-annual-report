# Atlassian Rovo Dev CLI（`rovo_dev.py`）

## 路径与格式
- 官方文档：`~/.rovodev/sessions/<session-id>/{session_context.json,metadata.json}`。
- 字段来自第三方解析器（官方无 schema）：`session_context.json` 是 pydantic-ai 消息：`id, workspace_path, initial_prompt, message_history[]`，`kind` = request/response，`parts[].part_kind` = user-prompt / text / tool-call(`tool_name`) / tool-return；response 带 `model_name`、`usage`。
- `metadata.json`：`title, workspace, created_at`。
- 另一种旧格式 `conversation[{role,content}]` 只用 `created_at` 兜底时间。

## token
有，逐次 `usage{input_tokens,output_tokens,cache_read_tokens,cache_write_tokens}`；pydantic-ai 的 input_tokens 含缓存，adapter 已减去。


## 来源
https://support.atlassian.com/rovo/docs/manage-sessions-in-rovo-dev-cli/ ，github.com/multimodal-art-projection/TACO（src/harbor/agents/installed/rovodev_cli.py），github.com/kunchenguid/no-mistakes（internal/intent/reader_rovodev.go）
