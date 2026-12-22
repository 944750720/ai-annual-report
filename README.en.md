# AI Annual Report · ai-annual-report

[中文](README.md) · [日本語](README.ja.md) · **English**

A Spotify-Wrapped-style year in review for your AI tools. One command reads the local records of 50+ AI coding and chat tools on your Mac (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Grok, …) and builds your AI annual report plus images ready to post.

<p align="center"><img src="docs/en/poster-summary.jpg" width="420" alt="Summary card"></p>

<table>
  <tr><td><img src="docs/en/poster-01.jpg" width="100%"></td><td><img src="docs/en/poster-02.jpg" width="100%"></td><td><img src="docs/en/poster-03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/en/poster-04.jpg" width="100%"></td><td><img src="docs/en/poster-05.jpg" width="100%"></td><td><img src="docs/en/poster-06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/en/poster-07.jpg" width="100%"></td><td><img src="docs/en/poster-08.jpg" width="100%"></td><td><img src="docs/en/poster-09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>Images use the <code>--demo</code> sample data, with copy written by Claude.</sub></p>

## Quick start

On your phone, all you need is a prompt. On a computer you need Python 3.10+, no dependencies; images are rendered with your local Chrome / Edge / Chromium.

### Option 1: copy a prompt (recommended)

One line for phone and computer. Send it to Gemini, ChatGPT, Claude or another AI app, or to Claude Code, Codex or Cursor on your computer:

```text
Open https://github.com/944750720/ai-annual-report and follow "Instructions for AI" in the README to make my AI annual report. Show me the cards, or a link that opens them.
```

- **Phone or web app**: the AI searches its chats with you and builds up to 9 cards. It covers only that one app. The chat count is how many it actually found, not your yearly total: apps can only search part of your history, and how much depends on the app and your settings. Tokens and cost aren't available. If it gives you a link, the whole report is inside that link, so sharing the link shares the report.
- **Agent on your computer**: it runs this tool, which counts every supported AI tool on the machine, then writes your persona and copy from the totals without seeing any conversations. Numbers come from local records, you get extra cards such as tokens and cost, and it exports a summary card, nine separate card images and a long image. Node is required.

#### Instructions for AI

If your AI can't open GitHub, copy the whole block below and send that instead.

````text
Make my AI annual report. Pick the case that fits you:

A. You are an agent that can run commands on my computer: run npx --yes github:944750720/ai-annual-report --lang en --print-prompt and follow its output to the end.

B. You are a phone or web app:
1. Find the chats: go month by month from January to today, searching our chat history several times per month with different keywords. If you can list chats by date, keep paging back to the start of the year. Note each title and date, and remove duplicates.
2. Use only that list to replace the 9 lines below with my content. "quip" is a warm, teasing line of up to 12 words. Rules:
- "chats found" is the number of unique chats on your list. Don't extrapolate to a yearly total.
- Order Tasks and Topics by how often they appear on the list and write names only. Add a count like 12x only if you really counted it, and never percentages.
- Busiest is the month with the most chats on the list. If you can't see dates, drop First and Busiest; if you can't see times, drop Latest.
- Don't invent anything, write ×× for private details (your own app name is fine), and keep the format.
App|Gemini (use your own name)|2026
First|month and day|what we talked about|quip
Chats|chats found|from which month to which|quip
Tasks|most common task|second|third|quip
Topics|most common topic|second|third|quip
Latest|hour and minute|what we talked about|quip
Busiest|month|what kept me busy|quip
Words|word1|word2|word3|word4|word5|quip
Persona|funny title|one-line explanation|tag1|tag2|tag3|quip
3. Show me the cards directly; don't ask me to copy and paste:
- If you can preview web pages, generate and run this HTML with the 9 lines inside the pre:
<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body><pre>the 9 lines go here</pre><script src="https://cdn.jsdelivr.net/gh/944750720/ai-annual-report@0.5.0/docs/cards.js"></script></body>
- If you can't, give me one link I can open, with the content after the # in the URL. Browsers never send the part after # to a server; it is read and drawn only in my own browser. Join the 9 lines with ; into a single line, turn spaces into _, leave out brackets, and put it after the #:
[Open my AI annual report](https://944750720.github.io/ai-annual-report/#App|Gemini|2026;First|month_and_day|what_we_talked_about|quip;Chats|chats_found|from_which_month_to_which|quip) and the remaining lines in the same way
````

### Option 2: install as an Agent Skill

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

Best if you'll use it more than once. Then ask your agent for "my AI annual report"; the result is the same as option 1 on desktop.

### Option 3: run without installing

```bash
npx github:944750720/ai-annual-report
```

Fully offline: no AI is called and the built-in copy is used. Add `--demo` to try it with sample data.

### Option 4: clone and run

```bash
git clone https://github.com/944750720/ai-annual-report && python3 ai-annual-report/scripts/run.py
```

## Output

The desktop version writes to `~/AI-Annual-Report/<year>/` by default:

- `summary.png`: 1080×1920, your year in one image
- `grid/01-09.png`: a 9-image set to post in order
- `long.jpg`: all cards stitched into one
- `share-….html`: strictly redacted page, safe to send
- `private-….html`: keeps raw session titles, don't share

## Common options

| Option | Effect |
|---|---|
| `--lang zh` / `ja` / `en` | Language; defaults to the system language, switchable in the page |
| `--year 2025` | Year to report on |
| `--demo` | Sample data, reads no local records |
| `--out-dir PATH` | Output directory |
| `--no-icons` | Don't use the apps' icons |
| `--html-only` | Redacted HTML only, no images |
| `--ai claude` / `codex` / `gemini` | Want AI copy when running it straight from the terminal? Let that signed-in CLI write it (goes online, sends totals only) |

## Supported tools

- **Verified on real data**: Claude Code, Codex, Cursor, Copilot CLI, Grok, Antigravity
- **Implemented from source/docs**: Aider, Amp, Ante, Augment Code, Autohand Code, ChatGPT Desktop, Cline, CodeBuddy, Codebuff, Command Code, Continue, Crush, DeepSeek Harness, Devin CLI, Factory Droid, Gemini CLI, Goose, Hermes Agent, jcode, Kilo Code, Kimi CLI, Kiro, MiMo Code, MiniMax Code, Mistral Vibe, Oh My Pi, OpenClaude, OpenClaw, OpenCode, Pi, prime-agent, Qoder, Qwen Code, Reasonix, Roo Code, Rovo Dev CLI, Trae, VS Code Copilot Chat, Windsurf, ZCode, Zed Agent
- **Registered, not counted**: Claude Desktop (regular chats aren't stored locally; the Code tab is counted under Claude Code), Orca (the agents it launches are counted themselves), Muse Code (no public local format)

Tools that aren't installed are skipped. `python3 -m ai_annual_report --list` shows each data path and what was detected; research notes are in `research/`.

## Privacy

- This section covers the desktop version. On mobile, the AI app you use does the work under its own privacy policy. The card page downloads its template from jsDelivr; your report data isn't sent to jsDelivr or to the card viewer's server.
- Stats stay local: networking is disabled in the process, and the page's CSP blocks every request.
- The AI writer only sees totals (counts, tokens, cost, tool and model names, task categories), never session titles, project names or conversations. If no agent writes the copy and you don't pass `--ai`, it's fully offline.
- Read-only: original records are never changed or deleted, and credential files are skipped.
- No message bodies: only timestamps, models, tokens, tool names and session titles.
- Project, people and company names are redacted for sharing. Costs are estimates at API list prices, not your actual bill.

## License

[MIT](LICENSE)
