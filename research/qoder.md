# 阿里 Qoder IDE / Qoder CLI / Qoder CN（`qoder.py`）

## 数据路径
- `~/.qoder/projects/<project-slug>/<sessionId>.jsonl`（`QODER_CONFIG_DIR` 可改），子代理 `<sessionId>/subagents/agent-<id>.jsonl`。
- Qoder CN：`~/.qoder-cn/projects/...`（`QODERCN_CONFIG_DIR`）；QoderWork：`~/.qoderwork/projects/...`。
- Qoder IDE 内置 CLI：`~/Library/Application Support/Qoder/SharedClientCache/cli/projects/...`。
- 跳过 `journal.jsonl`、`*.checkpoints.jsonl`。

## 格式
与 Claude Code 基本一致：`type`(`user`/`assistant`/`agent-setting`/`summary`…)、`uuid`、`parentUuid`、`timestamp`、`sessionId`、`cwd`、`isSidechain`、`message{id, role, model, content[], usage}`；工具是 `tool_use.name`。用户提示排除 tool_result、`isMeta`、`<command-…>`/`<system-reminder>` 等注入。
标题：Qoder 桌面 App 把标题存在自己的应用数据库里，adapter 没读，取 `summary` / `custom-title` 或首条提示。

## token
部分可得。使用自定义 / BYOK 模型或开启 `QODER_EXPOSE_TOKEN_USAGE=1` 时 `message.usage` 是真实值（Anthropic 口径）；用 Qoder 托管模型时 usage 被清零或省略（只剩 credits / context_usage_ratio），adapter 不做估算，记为 0。同一 `message.id` 的流式分片只计一次（取各字段最大值）。模型名常是 `auto` 或内部槽位名（如 `qmodel`）。

## 坑
- Qoder Desktop 可从 Codex/Cursor 等导入会话（`sessionMigration.sqlite`），导入部分可能重复计数，adapter 未处理。
- 测试机未安装，未实测。

## 来源
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/qoder.rs
- https://github.com/kenn-io/agentsview/blob/main/internal/parser/qoder_paths.go 、qoder_titles.go 及 testdata/qoder

置信度：CLI 转录中高；token 多数为 0。
