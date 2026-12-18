# ZCode（`zcode.py`，智谱 Z.ai）

## 路径与格式
- 闭源；路径来自第三方逆向：`~/.zcode/cli/db/db.sqlite`（WAL）。
- 表：`session(id, directory, …)`、`model_usage(session_id, model_id, input_tokens, output_tokens, reasoning_tokens, cache_creation_input_tokens, cache_read_input_tokens, started_at ms)`、`tool_usage(session_id, tool_name, started_at)`；消息表列名不详，adapter 尝试 `message/messages` 表的 `role='user'` 行。
- `ZCODE_DATA_BASE_DIR` 覆盖未证实，也一并探测。

## token
有，逐请求；`input_tokens` 含缓存读写，adapter 已减去。


## 来源
codeburn docs/providers/zcode.md（按 CLI db v0.14.8 验证），llmnesia.com/blog/where-does-zcode-store-session-history
