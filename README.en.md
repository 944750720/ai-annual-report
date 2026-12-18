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

Requires Python 3.10+, no dependencies. Images are rendered with your local Chrome / Edge / Chromium.

### Option 1: install as an Agent Skill (recommended)

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

Then ask your agent for "my AI annual report". The stats are computed locally and the agent only sees the totals, then writes your persona and the copy on every card, so each report reads differently and is far more fun than the built-in copy.

### Option 2: run without installing

```bash
npx github:944750720/ai-annual-report
```

Fully offline: no AI is called and the built-in copy is used. Add `--demo` to try it with sample data.

### Option 3: clone and run

```bash
git clone https://github.com/944750720/ai-annual-report && python3 ai-annual-report/scripts/run.py
```

## On mobile AI apps

No computer needed: copy the whole prompt from [prompts/mobile-en.md](prompts/mobile-en.md) into Gemini, ChatGPT, Claude or another AI app. It looks back over your chats in that app and builds 9 animated vertical cards; screenshot them one by one to post.

The mobile version relies on the app's own chat search, so the numbers are estimates. How much it can see depends on the app and your settings, and tokens and cost aren't available on mobile.

## Output

Written to `~/AI-Annual-Report/<year>/` by default:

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
| `--ai claude` / `codex` / `gemini` | Want AI copy without the skill? Let that signed-in CLI write it (goes online, sends totals only) |

## Supported tools

- **Verified on real data**: Claude Code, Codex, Cursor, Copilot CLI, Grok, Antigravity
- **Implemented from source/docs**: Aider, Amp, Ante, Augment Code, Autohand Code, ChatGPT Desktop, Cline, CodeBuddy, Codebuff, Command Code, Continue, Crush, DeepSeek Harness, Devin CLI, Factory Droid, Gemini CLI, Goose, Hermes Agent, jcode, Kilo Code, Kimi CLI, Kiro, MiMo Code, MiniMax Code, Mistral Vibe, Oh My Pi, OpenClaude, OpenClaw, OpenCode, Pi, prime-agent, Qoder, Qwen Code, Reasonix, Roo Code, Rovo Dev CLI, Trae, VS Code Copilot Chat, Windsurf, ZCode, Zed Agent
- **Registered, not counted**: Claude Desktop (regular chats aren't stored locally; the Code tab is counted under Claude Code), Orca (the agents it launches are counted themselves), Muse Code (no public local format)

Tools that aren't installed are skipped. `python3 -m ai_annual_report --list` shows each data path and what was detected; research notes are in `research/`.

## Privacy

- Stats stay local: networking is disabled in the process, and the page's CSP blocks every request.
- The AI writer only sees totals (counts, tokens, cost, tool and model names, task categories), never session titles, project names or conversations. Without the skill and without `--ai`, it's fully offline.
- Read-only: original records are never changed or deleted, and credential files are skipped.
- No message bodies: only timestamps, models, tokens, tool names and session titles.
- Project, people and company names are redacted for sharing. Costs are estimates at API list prices, not your actual bill.

## License

[MIT](LICENSE)
