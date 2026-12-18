# Oh My Pi（`omp.py`）

## 路径与格式
- `~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>.jsonl`（归档为 `.jsonl.gz`，用 gzip 读），profile 在 `~/.omp/profiles/<name>/agent/sessions`；`PI_CONFIG_DIR` 可改 `.omp` 目录名。
- pi v3 JSONL，额外：首行固定 256 字节 `{"type":"title"}`、header 带 `title/forkTrigger`、`model_usage` 行（对话外的模型调用，计入）、`session_init` 行。
- 子代理：`<会话文件去掉 .jsonl>/<agentId>.jsonl`，`forkTrigger:"task"` 或有 `session_init` 时置 is_subagent。
- 不读 `PI_CODING_AGENT_DIR`，避免和 pi-agent adapter 重复。

## token
有，逐次 `usage{input,output,cacheRead,cacheWrite,cost.total}`；fork 复制的记录按 message 时间戳+usage 去重。


## 来源
https://github.com/can1357/oh-my-pi/blob/main/docs/session.md ，packages/utils/src/dirs.ts
