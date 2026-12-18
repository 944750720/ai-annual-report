# Orca（orca）

结论：Orca 测试机**没有自己的模型会话记录**，adapter 的 `detect()` 返回 False，`collect()` 不产出任何内容。

## 看过的数据
- `~/Library/Application Support/orca/agent-session-domain.db`（SQLite）：Orca 聊天界面的会话/日志镜像。`agent_session_records.record_json` 里有 `provider`（测试机 22 条：claude 21、antigravity 1）、`accountHome`、`providerHandleChain[].handle.sessionId`（指向原生会话 id）。`journal_items` 是把底层 agent 的消息、推理、工具调用重新存一份（7 个会话、约 4000 行）。**全部是别的 harness 的镜像**，抽查 claude 的原生 sessionId 基本都能在 `~/.claude/projects/*/<id>.jsonl` 找到，计入会重复统计。
- `claude-profiles/<id>/home`：Orca 启动 Claude Code 时设置的 `CLAUDE_CONFIG_DIR`。其中 `projects`、`history.jsonl` 等是指向 `~/.claude/...` 的软链接，所以 transcript 仍落在 `~/.claude/projects`，`claude-code` adapter 已覆盖，不会漏。
- antigravity 会话用 `GEMINI_HOME=~/.gemini`，由 antigravity adapter 负责。
- `orchestration.db`：worker 派发、bot 群聊（`bot_groups`、`bot_group_messages`、`bot_requests`）等路由表，测试机除 `runs` 1 行外全是空表；格式中也没有模型或 token 字段。
- `ai-vault/session-search.sqlite`、`session-parse-cache.v10.sqlite`：Orca 对其他 harness 会话建的搜索索引/解析缓存，属于重复数据。
- `acp-listing-sessions/<agent>/`（aug、copilot、dsh、hermes、kimi、omp、opencode、opencode2）：测试机都是空目录。
- `orca-stats.json`、`orca-usage-readings.json`：只有聚合计数和额度读数，没有会话。
- `agent-session-runtimes/*.json`、`provider-processes/*.json`：进程运行状态。
- 未打开：`~/.orca/bot-tool-credentials`、`agent-session-authority.key`、`orca-e2ee-keypair.json`、`mcp-server-set-key.sealed`、Cookies、Local Storage、`daemon/*.token`。

## muse / dsh / zcode
在 `app.asar` 里，这些都是外部 CLI 的 agent id，不是 Orca 自带的 agent：dsh = DeepSeek Harness（`/Applications/DeepSeek Harness.app/.../cli/bin`），muse = Muse Code，zcode = 外部 `zcode` 可执行文件。Orca 只负责启动和镜像它们，transcript 由各自的 harness 写。

## 以后要重新评估的情况
如果 Orca bot 群聊（`bot_group_messages.record.turns[]`）开始有数据，并且其中包含 Orca 自己发起的模型调用，再考虑解析。目前测试机没有样本。
