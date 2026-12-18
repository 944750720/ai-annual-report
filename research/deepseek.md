# DeepSeek 相关本地客户端（`deepseek.py`，NAME=`deepseek`）

## 取舍
| 候选 | 结论 |
|---|---|
| DeepSeek Harness（`dsh`，deepseek-ai/deepseek-harness，官方，开发者预览） | 采用。本地 JSONL 事件流，带逐次 usage |
| DeepSeek TUI（社区项目，`~/.deepseek/sessions`、`~/.codewhale/sessions`） | 采用，只有会话/消息，无 token |
| DeepSeek 官方桌面 / 网页 | 无官方桌面会话存储可读，不做 |
| Cherry Studio | 主对话在 Electron IndexedDB（LevelDB），标准库难以可靠解析；它内置 Agent 写的 `CherryStudio/.claude/projects/*.jsonl` 是 Claude Code 格式、与 DeepSeek 无特定关系，不纳入 |
| Chatbox | 数据在 Electron localStorage / IndexedDB，同样难读，不做 |

## DeepSeek Harness 数据路径
`$DSH_HOME/sessions/--<规范化 cwd>--/<session-id>/session[.vN].jsonl[.zstd]`，`DSH_HOME` 默认 `~/.dsh`。同目录可能有多个格式代（`session.jsonl`、`session.v4.jsonl`），adapter 只读最高代。

## 格式
- 默认是多个独立 zstd frame 拼接的 `.jsonl.zstd`；配置 `compression: none` 才是明文 `.jsonl`。
- 首行 header：`{"type":"session","id","createdAt","cwd","delegationDepth","seedLength"?}`；`delegationDepth>0` 视为子代理；`seq < seedLength` 的是 fork 复制的历史，跳过。
- 事件：`{type, seq, time(ms), data}`。`user/message`（`data.source.kind=user`、`data.content[]`）、`assistant/message`（`data.turn/step`、`data.message.source.model`、`data.usage`）、`assistant/attempt`（失败重试，usage 在 `data.stream` 末尾 usage chunk）、`compaction/summary`、`tool/call`（`data.name`）、`request/header`（`data.header.config.model`）、`session/title`（`data.title`）。

## token
可得：`usage.inputTokens`、`outputTokens`（含 reasoning）、`cacheReadTokens`、`cacheWriteTokens`、`reasoningTokens`。同一 (turn, step) 多次结算取最后一次。

## 坑
- Python 3.12 标准库没有 zstd：默认压缩的会话读不了内容，adapter 退化为「每个会话一个按文件创建时间的 user 事件」，只保证会话数和时间。Python 3.14+ 自动用 `compression.zstd` 读全量。
- 测试机未安装（`~/.dsh` 不存在；Orca 的 `acp-listing-sessions/dsh` 是空目录），未实测。

## 来源
- https://github.com/deepseek-ai/deepseek-harness/blob/master/.agents/notes/archived/architecture/2026-07-24-project-session-directories.md
- https://github.com/deepseek-ai/deepseek-harness/blob/master/.agents/notes/archived/architecture/2026-07-19-zstandard-jsonl-session-logs.md
- https://github.com/deepseek-ai/deepseek-harness/blob/master/benchmarks/session-open/synthetic-released-v0-session.ts
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/dsh.rs
- https://github.com/kenn-io/agentsview/tree/main/internal/parser/testdata/deepseek-harness 、testdata/deepseek-tui

置信度：dsh 明文格式高、zstd 会话只有元数据；DeepSeek TUI 中。
