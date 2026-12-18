# VS Code Copilot Chat（vscode-copilot）

## 数据路径
- `~/Library/Application Support/<变体>/User/workspaceStorage/<hash>/chatSessions/<sessionId>.json|.jsonl`，`<hash>/workspace.json` 的 `folder`/`workspace` URI 给出项目路径。
- `.../User/globalStorage/emptyWindowChatSessions/*.json|.jsonl`（无文件夹窗口），以及 `User/profiles/*/globalStorage/emptyWindowChatSessions`。
- 变体：`Code`、`Code - Insiders`、`VSCodium`、`VSCodium - Insiders`、`Code - OSS`；Linux `~/.config/<变体>`、Windows `%APPDATA%/<变体>` 也扫。
- 不读 `chatEditingSessions/`（编辑快照，无对话统计）和 `state.vscdb`（2024 年前的 `interactive.sessions` 旧存储，未兼容）。

## 格式
- `.json`（旧）：完整会话对象 `{version, sessionId, creationDate, customTitle?, requests[]}`。
- `.jsonl`（新，v3）：变更日志。`kind:0` 初始完整状态 `v`；`kind:1` 按路径 `k` 赋值；`kind:2` 往 `k` 指向的数组追加 `v`（有 `i` 时先截断到 `i`）；`kind:3` 删除。adapter 顺序重放得到最终对象。同目录同 id 两种都有时优先 jsonl。
- `requests[]`：`timestamp`(ms)、`message.text`、`modelId`（如 `copilot/gpt-4.1`，去掉 `copilot/` 前缀）、`agent`、`response[]`（`toolInvocationSerialized.toolId`）、`result.timings.totalElapsed`、`result.metadata.toolCallRounds[].toolCalls[].name`。
- 模型兜底：`inputState.selectedModel.identifier`。

## 事件映射
- 每个有文本的 request 一个 user 事件。
- assistant：每个 `toolCallRounds` 一轮算一次模型调用（没有则 1 次），时间取 `timestamp + totalElapsed`。
- tool：`toolCallRounds` 里的工具调用，没有时退回 `response[]` 里的工具调用部件。

## token
- 大多数版本**不落盘** token。adapter 尝试读 `result.usage` / `result.metadata.usage` / `result.metadata` 里的 `promptTokens`/`completionTokens`（及 `promptTokenDetails.cachedTokens`，按"prompt 含缓存"扣除），挂在该 request 第一轮 assistant 事件上；读不到为 0。

## 坑
- 新建但没发消息的会话也会落一个只有 `kind:0/1` 的 jsonl，`requests` 为空，adapter 不产出。
- VS Code 里走 Copilot CLI agent host 的会话不在这里，而在 `~/.copilot/session-state`（由 copilot-cli adapter 统计），不会重复。
