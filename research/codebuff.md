# Codebuff / Freebuff（`codebuff.py`）

## 路径与格式
- `$FREEBUFF_CONFIG_DIR` 或 `~/.config/manicode`（非 prod 为 `manicode-<env>`）；`projects/<项目目录名>/chats/<chatId>/`，chatId 是冒号换成 `-` 的 ISO 时间。
- `chat-messages.json`：`ChatMessage[]`，`variant` = user/ai/agent/error，`timestamp`，`blocks[]` 里 `type:tool` 的 `toolName`（递归 `type:agent` 子块）。
- `chat-meta.json.firstPrompt` 作标题；`run-state.json.inference.model` 作模型（BYOK 才有）。
- 项目只按目录名区分，不同路径的同名项目会合并。

## token
无。只有累计 credits（`creditsUsed`），没有 input/output token，token 字段全为 0。


## 来源
https://github.com/CodebuffAI/codebuff/blob/main/cli/src/project-files.ts ，cli/src/utils/config-dir.ts ，cli/src/types/chat.ts ，common/src/types/session-state.ts
