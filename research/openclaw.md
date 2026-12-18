# OpenClaw（`openclaw.py`）

## 路径与格式
- 根目录 `$OPENCLAW_STATE_DIR` / `~/.openclaw` / `~/.openclaw-<profile>`，旧名 `~/.clawdbot`、`~/.moltbot`。
- 新版（2026.8+）SQLite：`agents/<agentId>/agent/openclaw-agent.sqlite`（及 incognito 库），表 `transcript_events(session_id, seq, event_json|event_zstd)`、`session_windows`。`event_zstd` 需 Python 3.14 的 `compression.zstd`，3.12 下跳过。
- 旧版：`agents/<agentId>/sessions/<sessionId>.jsonl`（`sessions.json` 为索引）；已迁移的 `*.jsonl.deleted.*` 和归档目录不读，已在库里的会话 id 跳过。
- 行格式即 pi v3，用 `_pi_like.py`。

## token
有，逐次 `message.usage{input,output,cacheRead,cacheWrite,cost.total}`。


## 来源
docs.openclaw.ai/reference/session-management-compaction ，github.com/openclaw/openclaw（src/config/sessions/paths.ts、src/state/openclaw-agent-schema.sql），codeburn docs/providers/openclaw.md
