# Aider

测试机：未发现任何 `.aider.chat.history.md`，`detect()` = False，会话数 0。置信度：中（格式简单可靠，但只能在常见项目目录里扫，覆盖不全）。

## 数据路径
- 没有全局索引；每个项目（git 根）下写 `.aider.chat.history.md`（另有 `.aider.input.history`，不读）。
- adapter 只扫 `~` 本身以及 `~/Code ~/Projects ~/src ~/dev ~/work ~/workspace ~/repos ~/git ~/GitHub ~/Developer ~/Sites ~/Documents/{GitHub,Code,Projects} ~/Desktop` 下深度 ≤3，跳过隐藏目录、node_modules、Library 等。大小写不敏感文件系统上按 inode 去重。

## 格式
- `# aider chat started at YYYY-MM-DD HH:MM:SS`（本地时间，无时区）开始一个会话。
- `#### ` 开头为用户输入，多行输入每行都带 `#### `，合并为一条；`/add` 等命令跳过，`/ask /code /architect /chat /context` 去掉前缀后计入。
- `> ` 开头为 aider 输出：`> Model: X with ... edit format` 或 `> Main model: X ...` 给模型名；`> Tokens: 12k sent, 2.5k cache write, 1.1k cache hit, 345 received. Cost: $0.05 message, $0.05 session.` 每次 LLM 调用一行（有缓存读写时 Cost 换行）。
- 其余文本为模型回复。

## Token
- 部分可得：从 `Tokens:` 行解析，k/M 四舍五入的近似值；`sent` 含缓存写（Anthropic）及缓存读（litellm），adapter 用 sent − cache write − cache hit 作为非缓存输入。没有 Tokens 行的回复只记一次 assistant 事件、token 为 0。
- 时间戳只有会话开始时间，会话内所有事件都用它。

## 来源
- https://github.com/Aider-AI/aider/blob/main/aider/io.py （`chat started at`、`####` 前缀）
- https://github.com/Aider-AI/aider/blob/main/aider/coders/base_coder.py （Tokens/Cost 报告格式、Model 公告行）
- https://aider.chat/docs/config/options.html （`--chat-history-file` 默认 `.aider.chat.history.md`）
