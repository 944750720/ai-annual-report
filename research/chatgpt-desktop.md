# ChatGPT Desktop（macOS App）

## 数据路径

- `~/Library/Application Support/com.openai.chat/`
  - 公开资料：2024 年年中以前的版本把会话以明文 JSON 存在 `conversations-v2-<id>/*.json`（结构接近网页版 conversation：`mapping` 节点里有 `message.author.role`、`create_time`、`content.parts`、`metadata.model_slug`）。2024 年 7 月曝出明文存储问题后改为 `conversations-v3-<id>/*.data`，内容加密，密钥在 Keychain。
  - 加密的 `.data` 不解，Keychain 也不碰，adapter 不读这部分。


## adapter 行为

- `detect()`：只有存在明文 `conversations-v2-*/*.json` 时才返回 True，测试机为 False，主程序会跳过。
- `collect()`：按 conversation JSON 做 best-effort 解析，user 和 assistant 各算一个事件；assistant 消息的 `recipient` 不是 `all` 时记为一次工具调用。没有 token 数据。

## 已知限制

- 新版不在本地落会话，或者落的是加密的 v3，本地统计不到 ChatGPT 桌面端的使用量。要统计只能用官网「导出数据」得到的 `conversations.json`，这超出了本地 adapter 的范围。
- v2 明文格式的解析是按公开描述写的，测试机没有样本验证。
