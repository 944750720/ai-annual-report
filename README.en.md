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

#### Mobile AI apps

Tap the copy button at the top right of the code block, then paste it into Gemini, ChatGPT, Claude or another AI app. It looks back over your chats in that app and builds 9 animated vertical cards; screenshot them one by one to post.

````text
Make me a Spotify-Wrapped-style "AI Year in Review", covering only my conversations with you in this app, as 9 animated vertical cards.

Step 1: tell me honestly what you can see
- If you have tools to search past conversations (past chat search, recent chat list, etc.), search this year's chats repeatedly, month by month, and go through all of them before counting.
- If you only have long-term memory, write from memory only.
- If you have neither, say plainly that you can't, and tell me which setting to turn on. Don't make anything up.

Step 2: counting rules
- Use only what you can actually see. Don't invent numbers you can't get; use something you do know instead. Prefix estimates with "~".
- Look only at conversation titles, times and topics. Don't quote message text.
- Replace project names, company names, people's names, accounts and addresses with "××". For private topics (health, relationships, money), just write "a topic I'll keep private".

Step 3: what goes on the 9 cards
1. First hello: the first day you came to me this year, and the topic
2. This year: total number of chats, and the weekly average
3. What you asked me most: top 3 categories with shares
4. Topics that kept coming back: 3 topics with counts
5. Latest night: what time, and what kind of topic
6. Busiest stretch: which month, and what kept you busy
7. Words of the year: 5 of them
8. AI persona: a witty title, a two-sentence explanation, and 3 side tags
9. Summary card: the persona title plus 6 data tiles
End every card with one warm, teasing line of up to 12 words.

Step 4: output
Use your web preview, canvas or artifact feature to create and run the HTML below. The styles and animations live in the cards.js it loads, so you don't write any. Rules:
- Change only what's inside window.REPORT and keep the rest as is. The data below is a sample; replace all of it with mine, and use your own name for app and for the app name on the last card.
- window.REPORT must be standard JSON: straight double quotes around keys and text, no comments.
- Fields: wm (card type, sets the artwork; keep as in the example), kicker (small heading), big (large text; plain numbers count up), unit (unit after a number), title (true shrinks big for long titles), sub (supporting line), rows (ranking: [label, shown value, bar percent]), tags, grid (data tiles: [value, caption]), quote (the teasing line), cover (true shows the spinning record).
- If you can't run HTML, output only the window.REPORT JSON in a code block and tell me: copy it and paste it into https://944750720.github.io/ai-annual-report/ to see the cards.

Finally, outside the page, add one sentence on where the data came from and how reliable it is, e.g. "Based on ~120 conversations found by search; counts are estimates."

<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>
<script>
window.REPORT = {"lang": "en", "year": 2026, "app": "Gemini", "cards": [
{"wm":"HELLO","kicker":"First hello","cover":true,"big":"Jan 3","sub":"The first time you came to me this year, with a question about ××","quote":"You had no idea how much we'd talk this year."},
{"wm":"CHATS","kicker":"This year","big":486,"unit":"chats","sub":"9.3 a week on average, 31 in your busiest week","quote":"More than you text your family."},
{"wm":"TASKS","kicker":"What you asked me most","big":"Coding","rows":[["Coding","~41%",41],["Work docs","~23%",23],["Learning","~15%",15]],"quote":"Half the year was a battle with bugs."},
{"wm":"AGAIN","kicker":"Topics that kept coming back","big":"This again","rows":[["API errors","17x",85],["Weekly reports","12x",60],["English emails","9x",45]],"quote":"Some questions you asked again and again."},
{"wm":"NIGHT","kicker":"Latest night","big":"3:06","unit":"a.m.","sub":"Dec 5, still asking me about work","quote":"The city slept. We didn't."},
{"wm":"BUSY","kicker":"Busiest stretch","big":"November","title":true,"sub":"96 chats that month, mostly about one big launch","quote":"That month must have been rough."},
{"wm":"WORDS","kicker":"Words of the year","big":"Deploy","tags":["Deploy","Reports","Debugging","Translation","Interviews"],"quote":"Five words that spell out your year."},
{"wm":"YOU","kicker":"Your AI persona","big":"Midnight Cyber Monk","title":true,"sub":"Office by day, enlightenment by night. Your best ideas show up after midnight.","tags":["Efficiency Freak","Report Warrior","Gentle Asker"],"quote":"Thanks for spending this year with me."},
{"wm":"2026","kicker":"My 2026 AI Year in Review · Gemini","big":"Midnight Cyber Monk","title":true,"grid":[["486","chats"],["Coding","top task"],["3:06 a.m.","latest night"],["November","busiest month"],["Deploy","word of the year"],["Jan 3","first hello"]],"quote":"See you next year."}
]};
</script>
<script src="https://cdn.jsdelivr.net/gh/944750720/ai-annual-report@0.3.0/docs/cards.js"></script>
<script>
if (!document.getElementById("deck")) {
  const d = JSON.stringify(window.REPORT), a = document.createElement("a"), p = document.createElement("p"), x = document.createElement("textarea");
  a.href = "https://944750720.github.io/ai-annual-report/#" + encodeURIComponent(d); a.target = "_blank"; a.textContent = "Open your cards here";
  p.textContent = "or copy the data below and paste it into that page"; x.value = d; x.style.cssText = "width:100%;height:50vh";
  document.body.append(a, p, x);
}
</script>
</body></html>
````

If no cards appear, tap "Open your cards here" on the page, or paste the data the AI gave you into the [card viewer](https://944750720.github.io/ai-annual-report/).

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

- This section covers the desktop version. On mobile, the AI app you use does the work under its own privacy policy. The card page downloads its template from jsDelivr; your report data isn't sent to jsDelivr or to the card viewer's server.
- Stats stay local: networking is disabled in the process, and the page's CSP blocks every request.
- The AI writer only sees totals (counts, tokens, cost, tool and model names, task categories), never session titles, project names or conversations. If no agent writes the copy and you don't pass `--ai`, it's fully offline.
- Read-only: original records are never changed or deleted, and credential files are skipped.
- No message bodies: only timestamps, models, tokens, tool names and session titles.
- Project, people and company names are redacted for sharing. Costs are estimates at API list prices, not your actual bill.

## License

[MIT](LICENSE)
