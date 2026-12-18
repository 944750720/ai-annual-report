# Pi coding agent（`pi_agent.py`）

## 数据路径
`~/.pi/agent/sessions/--<cwd 中 / 换成 ->--/<timestamp>_<uuid>.jsonl`。环境变量 `PI_CODING_AGENT_SESSION_DIR` / `PI_CODING_AGENT_DIR` 可改。

## 格式
- 首行 header：`{"type":"session","version":3,"id","timestamp","cwd","parentSession"?}`。
- 之后是树状条目（`id`/`parentId`/`timestamp`）：`message`（`message.role` 为 `user`/`assistant`/`toolResult` 等）、`model_change`、`thinking_level_change`、`compaction`、`branch_summary`、`session_info`（`name` = 会话名）、`usage`（如 cache_warm 的额外调用）。
- assistant 消息：`model`、`responseModel`、`responseId`、`usage{input,output,cacheRead,cacheWrite,reasoning?,cost{...,total}}`、`content[]`（`toolCall.name` = 工具）。

## token
可得，且带官方计算的 `cost.total`（填 `cost_usd`）。`input` 不含缓存；`reasoning` 是 `output` 的子集，按 codex adapter 的口径 output 原样填、reasoning 另填。

## 坑
- `/fork`、`/clone` 会把分支历史复制进新文件，adapter 按文件名排序后以 (responseId, 消息时间戳, 模型, usage) 全局去重，避免重复计数。
- 测试机未安装，未实测。

## 来源
- https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/src/core/session-manager.ts
- https://github.com/badlogic/pi-mono/blob/main/packages/ai/src/types.ts
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/pi.rs

置信度：高。
