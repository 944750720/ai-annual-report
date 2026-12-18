# DeepSeek Harness（`dsh.py`，Orca id `dsh`）

## 路径与格式
- 有公开资料：deepseek-ai/deepseek-harness，`$DSH_HOME`（默认 `~/.dsh`）`/sessions/--<cwd>--/<sessionId>/session[.vN].jsonl[.zstd]`，事件 `{type,seq,time,data}`，`assistant/message.data.usage` 逐次 token。
- 但同目录已由别人写的 `deepseek.py`（NAME=deepseek）完整解析。为避免同一批会话计两次，`dsh.py` 是 detect() 恒 False 的占位。详见 `research/deepseek.md`。

## token
有（由 deepseek adapter 统计）。


## 来源
github.com/deepseek-ai/deepseek-harness（docs/persistence-catalog.md），npm @deepseek-ai/dsh-session-persistence-jsonl
