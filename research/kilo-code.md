# Kilo Code

测试机：未安装，`detect()` = False，会话数 0。置信度：中（两代存储都覆盖；新版按 Kilo 源码确认路径，未实测）。

## 两代存储
1. 旧版扩展（v4/v5，Roo Code 分支）：`~/Library/Application Support/<宿主>/User/globalStorage/kilocode.kilo-code/tasks/<taskId>/ui_messages.json`，格式同 Roo（含 `apiProtocol`）。旧 Kilo CLI（0.x，Roo 内核）推测为 `~/.kilocode/cli/global/tasks/`，未核实，存在才读。
2. 新版（2026 年起 Kilo CLI 1.0 与新 VS Code 扩展都跑在 OpenCode 分支的服务上）：`~/.local/share/kilo/kilo.db`（非 latest/beta/prod 渠道为 `kilo-<channel>.db`，从 opencode 迁来的可能仍叫 `opencode-<channel>.db`），旧 JSON 在 `~/.local/share/kilo/storage/`。表结构与 OpenCode v1 相同（session/message/part），复用 `_opencode_like.py`。

## Token
- 两代都可得：旧版见 roo-code.md；新版见 opencode.md（每条 assistant message 带 tokens 和 cost）。

## 来源
- https://github.com/Kilo-Org/kilocode/blob/main/packages/core/src/global.ts （`app = "kilo"`，XDG data 目录）
- https://github.com/Kilo-Org/kilocode/blob/main/packages/opencode/src/storage/db.ts （`kilo.db` / `kilo-<channel>.db`）
- https://github.com/Kilo-Org/kilocode/blob/main/packages/opencode/src/kilocode/storage/json-migration.ts
- https://kilo.ai/articles/roo-to-kilo-migration-guide
- https://kilo.ai/docs/cli
