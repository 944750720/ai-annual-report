# Ante（`ante.py`，Antigma Labs）

## 路径与格式
- `$ANTE_HOME` 或 `~/.ante`，`sessions/<session-id>/events.jsonl`（另有快照和元数据文件，文件名未公开，不读）。
- 行：`{timestamp RFC3339, id, event:{<外部标签枚举>}}`；`SessionStart{session_id,cwd,model{id},title}`、`UserInput`、`AgentMessage`、`ToolStart{name}`、`UsageUpdate{usage}`、`SessionEnd{usage}`。
- 坑：文档没说 `UsageUpdate`/`AgentMessage` 是否落盘。有 UsageUpdate 时每条作为一次 assistant 事件；否则 AgentMessage 作为回复，SessionEnd 总量放在最后一条。

## token
有（增量 `UsageUpdate`，或 `SessionEnd` 总计）；缓存写字段 v0.3.8 前叫 `cache_creation_tokens`，两者都认。


## 来源
https://docs.antigma.ai/reference/storage-reference ，https://docs.antigma.ai/reference/protocol-reference ，https://github.com/AntigmaLabs/ante（crates/protocol-shape/src/msg.rs）
