# Qwen Code（`qwen_code.py`）

## 数据路径
- 新版：`~/.qwen/projects/<sanitized-cwd>/chats/<sessionId>.jsonl`（可用 `QWEN_HOME` 覆盖根目录）。
- 旧版（与 Gemini CLI 同源）：`~/.qwen/tmp/<projectHash>/chats/session-*.json`，adapter 一并兼容。

## 格式
- JSONL 每行一个 `ChatRecord`：`uuid`、`parentUuid`、`sessionId`、`timestamp`(ISO)、`type`(`user`/`assistant`/`tool_result`/`system`)、`subtype`、`cwd`、`message`（Gemini `Content`：`role` + `parts[]`，含 `text`、`thought`、`functionCall`、`functionResponse`）、`model`、`usageMetadata`。
- 用户提示：`type=user` 且没有 `subtype`（或是 `mid_turn_user_message`），排除带 `functionResponse` 的 part，排除 `provenance` 为 system/mod_prompt 等注入。
- 工具调用：assistant 记录 `parts[].functionCall.name`。
- 标题：`type=system, subtype=custom_title` 的 `systemPayload.customTitle`，没有就用首条提示。
- 旧版 JSON：`messages[]` 里 `type` 为 `user`/`gemini`，`tokens{input,output,cached,thoughts}`、`toolCalls[]`。

## token
可得。`usageMetadata.promptTokenCount` 含缓存，扣掉 `cachedContentTokenCount` 填 input；`candidatesTokenCount` 填 output，`thoughtsTokenCount` 填 reasoning（若 `total == prompt + candidates` 说明 thoughts 已含在 candidates 里，按 tokscale 的做法拆出）。无缓存写入字段。

## 坑
- 每条 assistant 记录对应一次模型调用，按 `uuid` 去重。
- 测试机未安装，未实测。

## 来源
- https://github.com/QwenLM/qwen-code/blob/main/packages/core/src/services/chatRecordingService.ts
- https://github.com/junhoyeo/tokscale/blob/main/crates/tokscale-core/src/sessions/qwen.rs
- https://github.com/kenn-io/agentsview/tree/main/internal/parser/testdata/qwen

置信度：高（有源码与样例）。
