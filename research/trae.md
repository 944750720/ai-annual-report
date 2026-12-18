# 字节 Trae / Trae CN / TRAE SOLO（`trae.py`）

## 数据路径
| 来源 | 路径 | 处理 |
|---|---|---|
| IDE 旧版 | `~/Library/Application Support/{Trae, Trae CN, TRAE SOLO, TRAE SOLO CN}/User/globalStorage/state.vscdb` 与 `workspaceStorage/*/state.vscdb` | 读 ItemTable，key 前缀 `memento/icube-ai-agent-storage[-<user-id>]`，以及 `icube-ai-chat-storage*`、`icube-ai-ng-chat-storage*` |
| IDE 新版 | `.../ModularData/ai-agent/database.db` | SQLCipher 加密，不读 |
| TRAE CLI 2.0（traex） | `~/.trae/cli/sessions/YYYY/MM/DD/rollout-<ts>-<uuid>.jsonl`、`~/.trae/cli/archived_sessions/` | 读，Codex rollout 格式 |
| TRAE CLI 1.x（coco） | `~/Library/Caches/coco/sessions/<id>/events.jsonl` | 尽力读 |

## 格式
- IDE ItemTable 值：`{"list":[{sessionId, title?, createdAt, updatedAt, model, messages[{role, content, timestamp?, turnIndex, agentTaskContent}]}]}`；adapter 递归找带 `messages` 和 `sessionId` 的对象，多库重复的会话取消息最多的一份。
- traex：Codex rollout（`session_meta`、`turn_context.model`、`event_msg`、`response_item`、`token_usage_record`），另有 Trae 特有的 `history_mutation`（`payload.items[]` 内含 user 消息与 `custom_tool_call`）。
- coco：`message.message{role, content, tool_calls}`、`created_at`；真实用户输入带 `extra.is_original_user_input: true`。

## token
- IDE：本地没有 token。tokscale 的 Trae 用量来自调用 Trae 云端 usage API（需要解密登录凭据），违反「不联网、不碰凭据」，不做。
- traex：`token_usage_record.usage`（按 `response_id` 去重），没有时退回 `event_msg.token_count` 的 `last_token_usage`（累计值不变的重复事件跳过）；input 扣掉 `cached_input_tokens`。
- coco：`response_meta.usage` 字段名未经验证，尽力解析。

## 坑
- 当前 Trae CN 2.3.x 起会话已迁入加密库，state.vscdb 只剩索引/UI 状态，新版 IDE 大概率读不到会话。
- traex 的 `response_item` 里 role=user 的大量是注入内容，优先用 `event_msg.user_message`，没有时才回退并过滤以 `<` 开头的注入。
- 测试机未安装，未实测。

## 来源
- https://github.com/vshulcz/deja-vu/issues/4680
- https://github.com/kenn-io/agentsview/blob/main/internal/parser/trae_provider.go 、traex.go 及 testdata/trae、testdata/traex
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-cli/src/trae.rs （说明 token 只能走云端 API）

置信度：traex 高；IDE 旧版中；IDE 新版不可读；coco 低。
