# Amp（Sourcegraph / ampcode）

测试机：未安装（无 `~/.local/share/amp`），`detect()` = False，会话数 0。置信度：中（闭源，格式来自 ccusage 与 sidecar 两个开源解析器，交叉一致）。

## 数据路径
- `~/.local/share/amp/threads/T-<uuid>.json`（可被 `AMP_DATA_DIR` 覆盖，adapter 不读环境变量）。线程主存于服务端，本地是缓存。

## 格式
- 顶层：`v`、`id`、`created`（ms）、`title`、`messages[]`、`env.initial.trees[].uri`（`file://` 工作区，取第一个作项目）、旧版有 `usageLedger.events[]`。
- message：`role`、`messageId`、`content[]`（`text`/`thinking`/`tool_use{name}`/`tool_result`）、`meta.sentAt`（用户消息 ms 时间）、`state`、`usage`。
- assistant `usage`：`model`、`inputTokens`、`outputTokens`、`cacheCreationInputTokens`、`cacheReadInputTokens`、`totalInputTokens`、`timestamp`、`credits`。
- 旧版 `usageLedger.events[]`：`{timestamp, model, tokens{input,output,total}, toMessageId, credits}`，与 message usage 描述同一调用，按 messageId 合并不重复计。
- 含 `tool_result` 的 user 消息不算用户提问。

## Token
- 可得，每条 assistant message 一次调用；`inputTokens` 不含缓存（另有 `totalInputTokens`）。无 USD 成本，只有 credits，`cost_usd` 留空由主程序估算。

## 来源
- https://github.com/ccusage/ccusage/tree/main/rust/adapters/amp （README、src/README.md、src/parser.rs、src/paths.rs）
- https://pkg.go.dev/github.com/marcus/sidecar/internal/adapter/amp
- https://ampcode.com/docs/threads
