# Muse Code（`muse.py`，Meta）

## 路径与格式
- 命令 `muse`，闭源原生二进制；只开源 SDK（meta-models/muse-code-sdk）。设置在 `~/.config/muse/settings.json`。
- changelog 提到 append-only 会话日志、`session-index.db`、可自定义日志目录，但默认路径与文件结构均无文档。
- **未找到公开的本地存储格式**，adapter 为 detect() 恒 False 的占位。测试机 `/Applications/Muse.app`（com.meta.endo）是否同一产品未确认。

## token
未知。


## 来源
dev.meta.ai/docs/muse-code（configuration、changelog），unpkg @muse-code/sdk
