# Factory Droid（`factory_droid.py`）

## 数据路径
`~/.factory/sessions/<项目路径 / 换成 ->/<uuid>.jsonl`，同名 `<uuid>.settings.json` 是会话侧车文件。

## 格式
- jsonl：`session_start`（`id`、`title`、`cwd`）、`message`（`timestamp` + Anthropic 风格 `message{role, content[], modelId}`）、`todo_state`、`agent_turn_outcome`、`session_end`。
- 用户提示：`role=user` 的 text 块；排除 `visibility=llm_only`、带 `hookEventName` 的钩子消息、`<system-reminder>` 注入、只含 `tool_result` 的消息。
- 工具：assistant `content[].tool_use.name`。
- settings.json：`model`、`providerLock`、`tokenUsage{inputTokens, outputTokens, cacheCreationTokens, cacheReadTokens, thinkingTokens, factoryCredits}`、`childInclusiveTokenUsageBySessionId`（子会话 id → 用量）。

## token
只有会话级累计值，没有逐条用量。adapter 把总量平均分摊到该会话各条 assistant 事件上（余数给前几条），所以按天分布是近似值，总量准确。`thinkingTokens` 填 reasoning，output 不扣减（与 Anthropic 计费口径是否重叠无法确认）。
子会话：出现在其他会话 `childInclusiveTokenUsageBySessionId` 里的会话标 `is_subagent`；父会话只用自己的 `tokenUsage`，不加子会话，避免重复。

## 坑
- Factory 官方没有公开格式文档，字段来自开源解析器的样例。
- 测试机未安装，未实测。

## 来源
- https://skills.sh/factory-ai/factory-plugins/session-navigation
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/droid.rs
- https://github.com/kenn-io/agentsview/tree/main/internal/parser/testdata/factory

置信度：中高（路径和 tokenUsage 多方一致，逐条分摊是估算）。
