# Augment Code / Auggie CLI（`augment.py`，Orca id `aug`）

## 路径与格式
- 根目录：`$AUGGIE_CODING_AGENT_DIR` → `$AUGMENT_CACHE_DIR` → `~/.augment`。
- 1.x（基于 pi 重写）：`sessions-v2/--<cwd>--/<timestamp>_<uuid>.jsonl`，pi v3 JSONL，共用 `_pi_like.py` 解析。
- 0.x 旧版：`sessions/<conversationId>.json`，`chatHistory[].exchange.{request_message,response_text,response_nodes}`、`finishedAt`；1.x 已导入的 id 跳过。
- `~/.augment/session.json` 是登录凭据，不读。

## token
1.x 有逐次 `usage{input,output,cacheRead,cacheWrite,cost}`；0.x 无 token 字段。


## 来源
闭源，结论来自读 npm 包打包 JS（未执行）：https://unpkg.com/@augmentcode/auggie@1.3.0/auggie-v2.mjs ，https://unpkg.com/@augmentcode/auggie/CHANGELOG.md
