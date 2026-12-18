# Gemini CLI

- 数据路径：`~/.gemini/tmp/<project>/chats/`（`<project>` 早期是项目路径的 SHA-256，新版可能是目录名并带 `.project_root` 文件），以及 `~/.gemini/tmp/<project>/logs.json`。
- 格式（依据 google-gemini/gemini-cli `packages/core/src/services/chatRecordingService.ts`）：
  - 新版：`session-<ISO 时间前 16 位>-<sessionId 前 8 位>.jsonl`，追加写。行类型：元数据行（含 `sessionId`/`projectHash`/`startTime`/`kind`/`directories`）、消息行（有 `id`+`type`，同 id 后写覆盖先写）、`{"$set":{...}}`（summary、directories 等）、`{"$rewindTo":id}`（删掉该消息及之后）、`{"$patch":{...}}`（updates/removeIds/orderIds）。子代理会话在 `chats/<父 sessionId>/<id>.jsonl`，`kind: "subagent"`。
  - 旧版：`session-*.json` 整个 ConversationRecord（`sessionId, projectHash, startTime, lastUpdated, messages[]`）。同名 .json 与 .jsonl 并存时取 .jsonl。
  - 消息：`type` 为 `user`/`gemini`/`info`/`error`/`warning`；gemini 消息带 `model`、`tokens`、`toolCalls[{id,name,...,timestamp}]`、`thoughts`。
  - `logs.json`：数组，`{sessionId, messageId, type:"user", message, timestamp}`，只有用户提示。仅在 chats 里没有对应会话时用它兜底（只有 user 事件）。
- token：可得。`tokens = {input: promptTokenCount, output: candidatesTokenCount, cached: cachedContentTokenCount, thoughts, tool: toolUsePromptTokenCount, total}`。Gemini API 的 promptTokenCount 含缓存部分，所以 `input_tokens = input + tool - cached`，`cache_read_tokens = cached`，`reasoning_tokens = thoughts`，`output_tokens = output`（不含思考）。
- 坑：rewind/patch 必须回放，否则会重复计 token；单词斜杠命令（如 `/stats`）不算用户提示；project 优先取 `directories[0]`，其次 `.project_root`，再退回目录名（哈希）。
- 测试机实测：`~/.gemini/tmp` 不存在，`detect()` 为 False，0 会话。已用手造 fixture（jsonl+rewind+$set、旧版 json、子代理、logs.json）验证解析。
