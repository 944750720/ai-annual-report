---
name: ai-annual-report
description: 生成「AI 版网易云年度报告」和朋友圈/小红书分享图：读取本机 50 多种 AI 编程与聊天软件的会话元数据，统计这一年用了哪些 AI 和模型、token、估算花费、任务、深夜记录和年度人格。用户提到 AI 年度报告、AI wrapped、年度总结、今年怎么用 AI 时使用。
---

# AI 年度报告（ai-annual-report）

只需运行脚本并转述它的输出。不要读 `ai_annual_report/`、`research/` 或 `README.md`，除非用户要改功能或排错。

## 运行

文案默认由你（当前 agent）来写，分三步：

1. 拿提示：

   ```bash
   python3 <本 skill 目录>/scripts/run.py --print-prompt
   ```

   它只打印一段写作要求和一份汇总数字 JSON（不含会话标题、项目名和对话）。

2. 按提示写出 `{"zh": {...}, "ja": {...}, "en": {...}}` 的 JSON，存到临时目录里的一个文件。
3. 生成报告，`--copy-by` 填你自己的名字（如 Claude、Codex）：

   ```bash
   python3 <本 skill 目录>/scripts/run.py --copy <JSON 文件> --copy-by Claude
   ```

用户要求完全离线或不想用 AI 写文案时，跳过前两步，直接运行 `python3 <本 skill 目录>/scripts/run.py`，文案用内置模板。

脚本会在十几秒内生成全套分享素材，只打印几行摘要：文案作者、年度人格、年度 AI、本命模型、几项关键数字和输出目录（默认 `~/AI-Annual-Report/<年份>/`）。

可加的参数，按用户需求选：

- `--lang zh|ja|en`：报告和图片的语言，默认跟随系统；用户用日语或英语交流时按对应语言传。
- `--year 2025`：统计其他年份。
- `--demo`：用户没有 AI 使用记录或只想看效果；用示例数据，不读本机。
- `--html-only`：不渲染 PNG，只出 HTML。
- `--no-icons`：去掉各家 AI 的图标（商标）。
- `--include-cloud`：把云端同步回本机的更早历史也算进来。
- `--out-dir 路径`：换输出目录。
- `--verbose`：打印逐个软件的扫描日志，排错时用。

## 回复用户

1. 用一两句话讲结果：年度人格加两三个最有梗的数字。
2. 把摘要里列出的总结卡图片发给或展示给用户；九宫格目录可以按顺序直接发朋友圈或 Instagram。
3. 说明两个 HTML 的区别：「分享用 / シェア用 / share」严格脱敏，可以外发；「仅自己看 / 自分用 / private」含原始会话标题，不要外发。文件名跟随语言，以脚本摘要里打印的为准。

## 规则

- 未经用户明确要求，不要上传或发布任何产出。上传时只用严格脱敏的那份 HTML 和图片。
- 不要读对话正文来补充报告；写文案只用 `--print-prompt` 给出的数字，不要编造项目名或事实。
- 用户追问统计口径时（为什么是这个数），再去读 `ai_annual_report/stats.py`、`classify.py` 和 `persona.py` 里对应的部分。
