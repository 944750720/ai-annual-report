# Adapter 约定

每个 harness 一个文件 `ai_annual_report/adapters/<name>.py`，只用 Python 3.12 标准库。

```python
"""One-line English docstring."""
from __future__ import annotations
from collections.abc import Iterator
from ..model import Event, Session
from ..util import HOME, APP_SUPPORT, safe_files, read_jsonl, read_json, parse_ts, clip, text_of, open_sqlite

NAME = "claude-code"            # 唯一 id，小写短横线
LABEL = "Claude Code"           # 展示名
PATHS = ["~/.claude/projects"]  # README 用的数据路径说明（字符串）

def detect() -> bool: ...                 # 本机有没有数据，没有就返回 False
def collect() -> Iterator[Session]: ...   # 产出全部会话，不做年份过滤（主程序过滤）
```

硬性要求：
- 只读。不写、不改、不删 harness 目录里的任何东西；SQLite 一律用 `util.open_sqlite`（它会复制到临时目录再开）。
- 不打开任何凭据文件（auth/token/key/cookie/.env/credentials/oauth 等）。遍历文件用 `util.safe_files`。
- 不联网，不 import 第三方库，不起子进程。
- 代码里不写 `#` 注释；docstring 用英文。
- `Event.ts` 用 `util.parse_ts` 得到带时区的本地时间；拿不到时间戳的事件丢弃。
- `Event.role`：`user`（人发的提示，排除工具结果、系统注入、命令回显）、`assistant`（模型回复，一次模型调用一个事件，token 填这里）、`tool`（一次工具调用，`tool` 填工具名）。
- token 必须去重（如流式分片重复写同一个 message id 的 usage 只算一次）；`input_tokens` 不含缓存部分，缓存读写分别填 `cache_read_tokens`/`cache_write_tokens`。如果源数据只有累计值，要换算成增量。
- `Event.model` 填原始模型 id（如 `claude-opus-4-5-20251101`、`gpt-5.1-codex`）。
- `Session.title`：会话标题或首条用户消息，`clip()` 截断；`Session.user_texts`：每条真实用户提示 `clip()` 后的文本（仅供内存里做关键词分类，不落盘）。
- `Session.project`：工作目录完整路径或项目名（主程序只做计数和哈希）。
- `Session.is_subagent`：子代理/sidechain 会话置 True。
- 任何单个文件解析失败都要吞掉继续，不能让整个 adapter 崩。
- 本机没装的 harness：按公开文档/开源实现写出 best-effort 解析，`detect()` 返回 False 时主程序自动跳过。

调研结论写到 `research/<name>.md`（中文，简短）：数据路径、格式、关键字段、token 是否可得、坑、本机实测的会话数/时间范围（只写数量，不写对话内容）。
