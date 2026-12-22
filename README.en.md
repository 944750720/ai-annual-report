# AI Annual Report · ai-annual-report

[中文](README.md) · [日本語](README.ja.md) · **English**

A Spotify-Wrapped-style year in review for your AI tools. One command reads the local records of 50+ AI coding and chat tools on your Mac (Claude Code, Codex, Cursor, Gemini CLI, Copilot, Grok, …) and builds your AI annual report plus images ready to post.

<p align="center"><img src="docs/en/2026-summary.jpg" width="420" alt="Summary card"></p>

<table>
  <tr><td><img src="docs/en/2026-card-01.jpg" width="100%"></td><td><img src="docs/en/2026-card-02.jpg" width="100%"></td><td><img src="docs/en/2026-card-03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/en/2026-card-04.jpg" width="100%"></td><td><img src="docs/en/2026-card-05.jpg" width="100%"></td><td><img src="docs/en/2026-card-06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/en/2026-card-07.jpg" width="100%"></td><td><img src="docs/en/2026-card-08.jpg" width="100%"></td><td><img src="docs/en/2026-card-09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>Images use the <code>--demo</code> sample data, with copy written by Claude.</sub></p>

## Quick start

On your phone, all you need is a prompt. On a computer you need Python 3.10+, no dependencies; images are rendered with your local Chrome / Edge / Chromium.

### Option 1: copy a prompt (recommended)

#### Mobile AI apps

Open [prompts/mobile-en.md](prompts/mobile-en.md), copy the whole prompt, and send it to Gemini, ChatGPT, Claude or another AI app. It looks back over your chats in that app and builds 9 animated vertical cards; screenshot them one by one to post.

The mobile version covers only that one app and relies on the app's own chat search, so the numbers are estimates. How much it can see depends on the app and your settings, and tokens and cost aren't available on mobile.

#### Desktop agent harnesses

Covers every supported AI tool on this computer, counted from local records. Send this to any agent that can run commands on your computer (Claude Code, Codex, Cursor, …). Nothing to install; Node is required:

```text
Make my AI annual report (a year in review of how I used AI tools) with this open-source tool: https://github.com/944750720/ai-annual-report

1. Run npx --yes github:944750720/ai-annual-report --lang en --print-prompt
   It tallies the AI tools I used, on this machine, and prints only writing instructions and totals: no conversations, titles or project names.
2. Follow those instructions to write the Chinese, Japanese and English copy as JSON, and save it to a temporary file. Use only the numbers given; don't make anything up.
3. Run npx --yes github:944750720/ai-annual-report --lang en --copy <path to the JSON file> --copy-by <your name>
4. Show me the summary card image, tell me the funniest result in a sentence or two, and give me the output folder.

Don't read my conversation logs, and don't upload or publish any files. The HTML file whose name starts with "private" contains raw session titles, so remind me not to share it.
```

The stats are computed locally and the agent only sees the totals, then writes your persona and the copy on every card, so each report reads differently and is far more fun than the built-in copy.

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

- This section covers the desktop version. On mobile, the AI app you use does the work under its own privacy policy.
- Stats stay local: networking is disabled in the process, and the page's CSP blocks every request.
- The AI writer only sees totals (counts, tokens, cost, tool and model names, task categories), never session titles, project names or conversations. If no agent writes the copy and you don't pass `--ai`, it's fully offline.
- Read-only: original records are never changed or deleted, and credential files are skipped.
- No message bodies: only timestamps, models, tokens, tool names and session titles.
- Project, people and company names are redacted for sharing. Costs are estimates at API list prices, not your actual bill.

## License

[MIT](LICENSE)
