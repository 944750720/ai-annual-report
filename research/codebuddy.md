# 腾讯 CodeBuddy（`codebuddy.py`）

## 数据路径
- CodeBuddy Code CLI / IDE 5.x：`~/.codebuddy/projects/<project>/<session>.jsonl`，子代理 `<session>/subagents/agent-*.jsonl`。
- CodeBuddy IDE 4.x（插件版）：`~/Library/Application Support/CodeBuddyExtension/Data/**/history/<ws>/<conversation>/index.json` + `messages/<msg>.json`，工作区索引 `history/<ws>/index.json`（`conversations[].name` = 标题）。

## 格式
- CLI 并不是 Claude Code 格式，而是类 OpenAI Responses 的条目流：每行 `id`、`parentId`、`timestamp`(ms)、`type`(`message`/`function_call`/`function_call_result`/`custom-title`/`ai-title`/`topic`/`model-usage`/`turn-metrics`…)、`role`、`status`、`sessionId`、`cwd`、`content[]`、`name`（工具名）、`providerData{model, requestModelId, messageId, usage, rawUsage}`。
- 用户提示：`message/user`；文本含 `<user_query>…</user_query>` 时只取其中内容，整段是 `<...>` 标签注入的跳过。
- IDE 4.x：消息文件里 `message`、`extra` 常是 JSON 字符串；`extra.modelId`、`lastStepInputTokens`、`lastStepOutputTokens`、`lastStepCachedInputTokens`、`statsSnapshot.thinkingTokens`；`tool-call` 块的 `toolName` = 工具。

## token
- CLI：`providerData.usage` 字段名多变（`prompt_tokens`/`input_tokens`/`cachedMissTokens`…），按 tokscale 的规则归一；OpenAI 风格 `prompt_tokens` 含缓存，扣掉 `cached_tokens`。同一 `messageId` 只计一次（文本消息和 function_call 共用一次响应的 usage）。
- IDE 4.x：每条 assistant 的 lastStep* 字段，input 扣缓存。
- IDE 5.x 的扩展日志（`*.log`，tokscale 会解析 "Model prepared" 行）没有接入，太脆弱。

## 坑
测试机未安装，未实测。WorkBuddy（`~/.workbuddy`）是另一款产品，未纳入。

## 来源
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/tencent_buddy.rs
- https://github.com/kenn-io/agentsview/blob/main/internal/parser/codebuddy.go 、codebuddy_cbc.go、codebuddy_provider.go 及 testdata/codebuddy

置信度：中。
