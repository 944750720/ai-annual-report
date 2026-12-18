# prime-agent（`prime_agent.py`，PrimeIntellect-ai）

## 路径与格式
- pi-mono 的 Rust 移植，沿用 pi v3 JSONL。`~/.prime/agent/sessions/<uuidv7>.jsonl`（平铺，cwd 读 header），`PRIME_AGENT_CODING_AGENT_DIR` / `PRIME_AGENT_SESSION_DIR` 可覆盖；RLM 子会话在 `session-artifacts/`。
- 用 `_pi_like.py` 解析；`child_usage_attributed` 行不计（避免重复），fork 复制的记录按时间戳+usage 去重。

## token
有，逐次 `usage{input,output,cacheRead,cacheWrite,cost.total}`。


## 来源
https://github.com/PrimeIntellect-ai/prime-agent （crates/pa-types/src/platform/dirs.rs、crates/pa-types/src/session.rs），tokscale sessions/prime_agent.rs
