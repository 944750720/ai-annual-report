# MiMo Code（`mimo_code.py`，小米）

## 路径与格式
- XiaomiMiMo/MiMo-Code，opencode 的 fork，应用名 `mimocode`。
- 库：`$MIMOCODE_DB`，或 `$MIMOCODE_HOME/data`、`$XDG_DATA_HOME/mimocode`、`~/.local/share/mimocode`、`~/Library/Application Support/mimocode` 下的 `mimocode[-<channel>].db`（README 与源码对 macOS 路径说法不一，都探测）。
- 表结构同 opencode（session/message/part），复用别人写的 `_opencode_like.py`。

## token
有，逐条 assistant 消息 `tokens{input,output,reasoning,cache{read,write}}` 与 `cost`。


## 来源
https://github.com/XiaomiMiMo/MiMo-Code （README Data directories；packages/shared/src/global.ts、packages/cli/src/storage/db.ts、session/session.sql.ts）
