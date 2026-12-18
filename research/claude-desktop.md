# Claude Desktop（claude-desktop）

结论：本地没有可可靠读取的普通聊天记录，adapter 的 `detect()` 恒为 False。

## 调研（只 ls 和看 JSON 键名，未打开 Cookies / Local Storage / 任何 auth、token 文件）
`~/Library/Application Support/Claude` 下：
- `IndexedDB/https_claude.ai_0.indexeddb.leveldb`（约 5 MB）+ `.blob`：claude.ai 网页的 Chromium IndexedDB 缓存，LevelDB + Snappy 压缩的二进制，只是前端缓存，不保证完整，标准库无法可靠解析，不做。普通 claude.ai 聊天以服务端为准。
- `claude-code-sessions/<account>/<org>/local_<id>.json`（测试机 141 个）：桌面端 Code 标签页的会话元数据（键有 `cliSessionId`、`cwd`、`model`、`title`、`createdAt`、`lastActivityAt`、`completedTurns` 等），没有消息内容。`cliSessionId` 指向 `~/.claude/projects/**/<id>.jsonl`，测试机 141 个全部能找到，已由 claude-code adapter 计入。另有 `deleted_<id>` 目录 132 个（已删会话残留）。
- `local-agent-mode-sessions/`（Cowork / local agent）：测试机只有 `scheduled-tasks.json`、`remote-session-spaces.json`、`rpm/` 插件包和 `skills-plugin/` 技能文件，没有任何 jsonl / transcript。Cowork 会话在 VM（`vm_bundles/`）或服务端运行，本地不留对话。
- `scratch-workspaces/`、`side-session-notes/`：会话产生的文件和笔记，不是对话记录；对应 transcript 同样在 `~/.claude/projects`（目录名以 `-Users-...-Library-Application-Support-Claude-scratch-workspaces-...` 编码）。
- `Session Storage`、`Local Storage`、`WebStorage`、`Partitions`：浏览器存储，可能含登录态，按约定不碰。

## 去重
桌面端 Code 标签页 transcript 本来就在 `~/.claude/projects`，只由 claude-code 产出（`entrypoint=claude-desktop`），本 adapter 不产出任何会话。若以后版本把 Cowork transcript 落到本地 jsonl，再在这里解析，并排除 cliSessionId 已在 `~/.claude/projects` 的会话。
