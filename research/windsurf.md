# Windsurf / Codeium Cascade（`windsurf.py`）

## 数据路径
| 来源 | 路径 | 处理 |
|---|---|---|
| Cascade 会话 | `~/.codeium/windsurf/cascade/<cascade-id>.pb`（Next 版 `~/.codeium/windsurf-next/`） | 只取元数据 |
| 编辑器状态 | `~/Library/Application Support/{Windsurf, Windsurf - Next}/User/globalStorage/state.vscdb`、`workspaceStorage/*/state.vscdb` | 读 ItemTable |

## 格式
- `.pb` 是用 AES-256-GCM 加密的 `CortexTrajectory` protobuf（12 字节 nonce + 密文 + 16 字节 tag），密钥是语言服务器内置的常量。解密等于绕过加密，adapter 不做；每个文件只当作一个会话：id = 文件名，时间 = 文件创建时间，产出 1 个 user 事件。
- state.vscdb：
  - 老 Codeium Chat：key `workbench.panel.aichat.view.aichat.chatdata` / `aiChat.chatdata`，结构 `{sessionId, creationDate, lastMessageDate, customTitle, requests[{message{text}, response, timestamp}]}` 或 `{tabs[{tabId, chatTitle, bubbles[{type,text}]}]}`，可读出用户提示。
  - 含 `cascade` 的 key（第三方称有 `cascade.sessionData`）：结构未公开，adapter 递归找带 cascade/session id 和 summary/title/创建时间的对象，拿来给 `.pb` 会话补标题、开始时间和工作区。

## token
不可得。本地没有逐条 token 数据。

## 坑
- Windsurf 只保留有限数量的历史 Cascade（社区观察），老会话会被删掉。
- 新版 Windsurf 已改名 Devin Desktop，会话写进 Devin 自己的数据库，这里没覆盖。
- 测试机未安装，未实测。

## 来源
- https://vshulcz.github.io/deja-vu/guide/memory-for-windsurf.html
- https://github.com/samzong/Recall/issues/299
- https://github.com/kenn-io/agentsview/blob/main/internal/parser/windsurf_provider.go 及 testdata/windsurf

置信度：低到中（只保证会话数与大致时间）。
