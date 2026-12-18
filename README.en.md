# AI Year in Review · ai-annual-report

[中文](README.md) · [日本語](README.ja.md) · **English**

A Spotify Wrapped-style (inspired by NetEase Cloud Music's annual report) "AI edition". One command reads the local records of 50+ AI coding and chat apps on your computer, works out how you used AI this year, and builds a single-file HTML page of vertical cards, plus a summary card, a long image and a 3×3 grid for Instagram / X, ready to post on WeChat Moments, Xiaohongshu, Weibo or X. Pages and images are available in 中文, 日本語 and English.

<p align="center">
  <img src="docs/preview-en-summary.png" width="300" alt="Summary card preview">
  <img src="docs/preview-en-grid.png" width="340" alt="3×3 grid preview">
</p>
<p align="center"><sub>Previews use the <code>--demo</code> sample data, not real usage records.</sub></p>

- **What it looks at**: your most-used AI apps and models, token usage, estimated cost at API prices, what kind of work you did most, your most active hours, your latest night, your busiest day, plus a yearly AI persona and roast-style captions.
- **What it doesn't look at**: conversation content. It only takes timestamps, models, tokens, tool names and session titles.
- **Privacy**: fully offline. No network access, no external APIs or models, read-only on your original records, and it never touches credential files.

## Quick start

Requires Python 3.10+ (standard library only, no `pip install`). Image rendering uses your local Chrome, Edge or Chromium; without one you still get the HTML. macOS is the primary platform for now.

### Option 1: run without installing (npx)

```bash
npx github:944750720/ai-annual-report
```

The output folder opens automatically after a dozen seconds or so. To just see what it looks like without reading any of your records:

```bash
npx github:944750720/ai-annual-report --demo
```

### Option 2: install as an Agent Skill and ask for it

One command installs it into Claude Code (`-a codex` installs into Codex; drop `-a` to choose interactively):

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

Then tell your agent “make my AI year-in-review report”. The agent only runs `scripts/wrapped.py` and reads a 6-line summary; it never reads the source, so it uses almost no context.

Without npx, cloning into your skills directory works the same way:

```bash
git clone https://github.com/944750720/ai-annual-report ~/.claude/skills/ai-annual-report
```

### Option 3: clone and run with Python

```bash
git clone https://github.com/944750720/ai-annual-report && cd ai-annual-report
python3 scripts/wrapped.py
```

## Output

Saved to `~/AI-Wrapped/<year>/` by default. The table below shows the English file names; file names follow `--lang`. In Chinese they are `总结卡.png`, `九宫格/`, `长图.jpg`, `分享用-…`, `仅自己看-…`; in Japanese, `サマリー.png`, `グリッド/`, `縦長.jpg`, `シェア用-…`, `自分用-…`.

| File | Purpose |
|---|---|
| `summary.png` | 1080×1920 portrait image that tells your whole year in one picture |
| `grid/01.png` … `09.png` | 3×3 grid for Instagram / X; post them in order |
| `long.jpg` | 750 px wide, all cards stitched into one image |
| `share-ai-wrapped-<year>.html` | Strictly redacted single-file page; send it to anyone or put it on any static host |
| `private-ai-wrapped-<year>.html` | Contains original session titles and a redaction toggle; don't share it |

## Options

`npx …`, `python3 scripts/wrapped.py` and `python3 -m ai_wrapped` all accept these options:

| Option | Effect |
|---|---|
| `--lang zh` / `ja` / `en` | Language for the page and share images; defaults to your system language. You can also switch anytime from the bottom-right corner of the page |
| `--year 2025` | Report on a specific year; defaults to this year |
| `--demo` | Use built-in sample data without reading any local records |
| `--out-dir PATH` | Output directory; defaults to `~/AI-Wrapped/<year>` |
| `--no-icons` | Don't put AI app icons on the page (the icons are their makers' trademarks) |
| `--include-cloud` | Also count older history synced down from the cloud (by default only what came after this machine's first local record) |
| `--only claude-code,codex` / `--skip cursor` | Run only, or skip, the listed apps |
| `--html-only` | Output only the strictly redacted HTML, no images (`scripts/wrapped.py` only) |
| `--verbose` | Print a per-app scan log (`scripts/wrapped.py` only) |
| `--no-open` | Don't open the folder automatically when done (npx only) |
| `--list` | List supported apps, their data paths and what was detected on this machine (with `python3 -m ai_wrapped`) |

## Using the page

- Swipe up and down (mobile) or use the mouse wheel, arrow keys or space bar (desktop) to flip through about 17 cards: opening, first conversation, total sessions, total tokens, most-used app, go-to model, estimated cost, task types, things you kept doing, active hours, latest night, busiest day, monthly trend, habits together, keywords of the year, AI persona of the year, and the shareable summary card.
- The color scheme and background pattern follow "the AI you used most this year": Claude apps get warm terracotta with rays, Codex gets dark green with concentric rings, Cursor gets silver-gray with a perspective grid, Gemini / Antigravity get blue-violet with starlight, Grok gets black, white and purple with diagonal stripes, Copilot gets purple-teal with ripples, and everything else gets the default NetEase red. The background is slowly drifting gradient blobs with a grain texture, and the cover is a vinyl record printed with your AI of the year.
- **AI icons**: taken straight from apps installed on your machine (the `.icns` inside `/Applications/*.app`), parsed offline with the standard library, never downloaded. Your AI of the year's icon appears in the center of the record, in the background of every card (enlarged, tilted, semi-transparent), in the app ranking and on the summary card; other apps in the ranking that have an installed app also get a small icon. Apps without a matching installed app (pure CLI tools, for example) just use the colors and pattern. The icons are their companies' trademarks; add `--no-icons` if you'd rather leave them out.
- **Language button** in the bottom-right (中 / 日 / EN): switch the page language anytime; exported share images follow the current language.
- **"Redacted / Unredacted"** toggle in the bottom-right: on by default, hiding keywords and project names that may be project, company or personal names; they only show when you turn it off.
- **"Share image"** in the bottom-right: draws PNGs locally in the browser with Canvas. Choose "Summary" (1080×1920), "This card" (1080×1920) or "Long image" (750 wide, all cards stitched). On mobile, long-press the preview to save. Exports follow the current redaction toggle.
- Add `#5` to the URL to open card 5 directly.
- How share images are rendered: `--share` opens the "share" page in your local browser in headless mode; the page draws the images with Canvas and hands back the PNG data. The browser starts with a temporary profile directory and with background networking, sync and extensions turned off, and the page's own Content Security Policy blocks all network requests.

## Supported harnesses

Sources: every agent harness Orca supports (extracted from the list built into Orca.app, 47 in total; see `research/orca-harnesses.md`), plus mainstream AI coding and chat apps. Each harness has one adapter (`ai_wrapped/adapters/<name>.py`); ones not installed on your machine are skipped automatically. Research notes for each (paths, format, token availability, sources) are in `research/<name>.md`.

Run `python3 -m ai_wrapped --list` to see the latest list and what was detected on your machine.

51 adapters in total:

| Harness | id | Data path (macOS) | Basis |
|---|---|---|---|
| Aider | `aider` | `<project>/.aider.chat.history.md (scanned under ~/Code, ~/Projects, ~/src, ~/dev, ~/work, ... depth <= 3)` | From source or docs |
| Amp | `amp` | `~/.local/share/amp/threads/T-*.json` | From source or docs |
| Ante | `ante` | `~/.ante/sessions/<session-id>/events.jsonl` | From source or docs |
| Antigravity | `antigravity` | `~/.gemini/antigravity/brain/<id>/.system_generated/logs/transcript_full.jsonl`<br>`~/.gemini/antigravity/conversations/<id>.db`<br>`~/.gemini/antigravity/conversation_summaries.db` | Verified on real data |
| Augment Code (Auggie) | `augment` | `~/.augment/sessions-v2/--<cwd>--/<timestamp>_<uuid>.jsonl (Auggie 1.x)`<br>`~/.augment/sessions/<conversationId>.json (Auggie 0.x)` | From source or docs |
| Autohand Code | `autohand` | `~/.autohand/sessions/<uuid>-<ms>/{metadata.json,conversation.jsonl}` | From source or docs |
| ChatGPT Desktop | `chatgpt-desktop` | `~/Library/Application Support/com.openai.chat/conversations-v2-*/*.json`<br>`~/Library/Application Support/com.openai.chat/conversations-v3-*/*.data (encrypted, not readable)` | From source or docs |
| Claude Code | `claude-code` | `~/.claude/projects`<br>`~/.config/claude/projects`<br>`$CLAUDE_CONFIG_DIR/projects` | Verified on real data |
| Claude Desktop | `claude-desktop` | `~/Library/Application Support/Claude (no local chat transcripts; Code tab is covered by claude-code)` | Placeholder (no readable local chat history) |
| Cline | `cline` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/saoudrizwan.claude-dev/tasks/<id>/ui_messages.json`<br>`~/.cline/data/tasks/<id>/ui_messages.json`<br>`~/.cline/data/sessions/<id>/<id>.messages.json` | From source or docs |
| CodeBuddy | `codebuddy` | `~/.codebuddy/projects/<project>/<session>.jsonl`<br>`~/Library/Application Support/CodeBuddyExtension/Data/**/history/<ws>/<conversation>/index.json` | From source or docs |
| Codebuff / Freebuff | `codebuff` | `~/.config/manicode/projects/<project-name>/chats/<chatId>/{chat-messages.json,run-state.json,chat-meta.json}` | From source or docs |
| Codex | `codex` | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`<br>`~/.codex/archived_sessions/rollout-*.jsonl`<br>`~/.codex/state_*.sqlite` | Verified on real data |
| Command Code | `command-code` | `~/.commandcode/projects/<project-slug>/<session-id>.jsonl` | From source or docs |
| Continue | `continue` | `~/.continue/sessions/sessions.json`<br>`~/.continue/sessions/<sessionId>.json` | From source or docs |
| Copilot CLI | `copilot-cli` | `~/.copilot/session-state/<id>/events.jsonl`<br>`~/.copilot/session-state/<id>.jsonl`<br>`~/.copilot/session-store.db` | Verified on real data |
| Crush | `crush` | `~/.local/share/crush/projects.json -> <data_dir>/crush.db`<br>`<project>/.crush/crush.db (scanned under ~/Code, ~/Projects, ... depth <= 3)` | From source or docs |
| Cursor | `cursor` | `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb`<br>`~/Library/Application Support/Cursor/User/workspaceStorage/*/state.vscdb`<br>`~/.cursor/chats/*/*/store.db` | Verified on real data |
| DeepSeek Harness | `deepseek` | `~/.dsh/sessions/--<cwd>--/<session-id>/session[.vN].jsonl[.zstd]`<br>`~/.deepseek/sessions/*.json`<br>`~/.codewhale/sessions/*.json` | From source or docs |
| Devin CLI | `devin` | `~/.local/share/devin/cli/sessions.db (sessions, message_nodes)`<br>`~/.local/share/devin/cli/sessions/<id>/{meta.json,log.jsonl} (DEVIN_SESSION_STORE=files)`<br>`~/.local/share/cognition/cli (pre-2026.3 location)` | From source or docs |
| DeepSeek Harness (via deepseek adapter) | `dsh` | `~/.dsh/sessions/--<cwd>--/<sessionId>/session[.vN].jsonl[.zstd] (read by adapters/deepseek.py)` | Placeholder (same directory as the DeepSeek Harness adapter; avoids double counting) |
| Factory Droid | `factory-droid` | `~/.factory/sessions/<project>/<uuid>.jsonl`<br>`~/.factory/sessions/<project>/<uuid>.settings.json` | From source or docs |
| Gemini CLI | `gemini-cli` | `~/.gemini/tmp/<project>/chats/session-*.json[l]`<br>`~/.gemini/tmp/<project>/logs.json` | From source or docs |
| Goose | `goose` | `~/.local/share/goose/sessions/sessions.db`<br>`~/Library/Application Support/goose/sessions/sessions.db`<br>`~/.local/share/goose/sessions/*.jsonl` | From source or docs |
| Grok | `grok` | `~/.grok/sessions/<urlencoded-cwd>/<session-id>/{summary.json,updates.jsonl,signals.json}`<br>`~/Library/Application Support/Grok Bot/sand-client-persistence/*.blob (transcript.replicas.*)` | Verified on real data |
| Hermes Agent | `hermes` | `~/.hermes/state.db`<br>`~/.hermes/profiles/<name>/state.db` | From source or docs |
| jcode | `jcode` | `~/.jcode/sessions/session_*.json`<br>`~/.jcode/sessions/session_*.journal.jsonl` | From source or docs |
| Kilo Code | `kilo-code` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/kilocode.kilo-code/tasks/<id>/ui_messages.json`<br>`~/.kilocode/cli/global/tasks/<id>/ui_messages.json`<br>`~/.local/share/kilo/kilo.db` | From source or docs |
| Kimi CLI | `kimi-cli` | `~/.kimi/sessions/<md5(workdir)>/<session>/wire.jsonl`<br>`~/.kimi-code/sessions/**/agents/<agent>/wire.jsonl`<br>`~/Library/Application Support/kimi-desktop/daimon-share/daimon/runtime/kimi-code/home/sessions` | From source or docs |
| Kiro | `kiro` | `~/Library/Application Support/Kiro/User/globalStorage/kiro.kiroagent/`<br>`~/.kiro/sessions/`<br>`~/Library/Application Support/kiro-cli/data.sqlite3` | From source or docs |
| MiMo Code | `mimo-code` | `~/.local/share/mimocode/mimocode[-<channel>].db`<br>`~/Library/Application Support/mimocode/`<br>`$MIMOCODE_HOME/data` | From source or docs |
| MiniMax Code | `minimax-code` | `~/.minimax/v2/sqlite/runtime-state.sqlite`<br>`~/.minimax-<profile>/v2/sqlite/runtime-state.sqlite` | From source or docs |
| Mistral Vibe | `mistral-vibe` | `~/.vibe/logs/session/session_<YYYYMMDD_HHMMSS>_<id8>/{meta.json,messages.jsonl}` | From source or docs |
| Muse Code | `muse` | `~/.config/muse/settings.json (config only; session log location undocumented)` | Placeholder (no public local storage format found) |
| Oh My Pi | `omp` | `~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>.jsonl[.gz]`<br>`~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>/<agentId>.jsonl (subagents)`<br>`~/.omp/profiles/<name>/agent/sessions` | From source or docs |
| OpenClaude | `openclaude` | `~/.openclaude/projects/<sanitized-cwd>/<sessionId>.jsonl`<br>`~/.openclaude/projects/<sanitized-cwd>/<sessionId>/subagents/agent-<id>.jsonl` | From source or docs |
| OpenClaw | `openclaw` | `~/.openclaw/agents/<agentId>/agent/openclaw-agent.sqlite (transcript_events)`<br>`~/.openclaw/agents/<agentId>/sessions/<sessionId>.jsonl (legacy)`<br>`~/.openclaw-<profile>, ~/.clawdbot, ~/.moltbot` | From source or docs |
| OpenCode | `opencode` | `~/.local/share/opencode/opencode.db`<br>`~/.local/share/opencode/opencode-<channel>.db`<br>`~/.local/share/opencode/storage/{session,message,part}` | From source or docs |
| Orca | `orca` | `~/Library/Application Support/orca/agent-session-domain.db (mirror of other harnesses, not counted)`<br>`~/Library/Application Support/orca/orchestration.db (bot/worker routing, no model usage)` | Placeholder (creates no sessions of its own; counted by each harness) |
| Pi | `pi-agent` | `~/.pi/agent/sessions/--<cwd>--/<timestamp>_<uuid>.jsonl` | From source or docs |
| prime-agent | `prime-agent` | `~/.prime/agent/sessions/<uuidv7>.jsonl`<br>`~/.prime/agent/session-artifacts/**/*.jsonl (RLM child sessions)` | From source or docs |
| Qoder | `qoder` | `~/.qoder/projects/<project>/<session>.jsonl`<br>`~/.qoder-cn/projects/<project>/<session>.jsonl`<br>`~/Library/Application Support/Qoder/SharedClientCache/cli/projects/<project>/<session>.jsonl` | From source or docs |
| Qwen Code | `qwen-code` | `~/.qwen/projects/*/chats/*.jsonl`<br>`~/.qwen/tmp/*/chats/*.json` | From source or docs |
| Reasonix | `reasonix` | `~/.reasonix/sessions/<YYYYMMDD-HHMMSS.ns>-<model>.jsonl (+ .jsonl.meta)`<br>`~/.reasonix/projects/<slug>/sessions/*.jsonl`<br>`~/.reasonix/stats/YYYY-MM-DD.jsonl (per-request tokens)` | From source or docs |
| Roo Code | `roo-code` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/rooveterinaryinc.roo-cline/tasks/<id>/ui_messages.json` | From source or docs |
| Rovo Dev CLI | `rovo-dev` | `~/.rovodev/sessions/<session-id>/{session_context.json,metadata.json}` | From source or docs |
| Trae | `trae` | `~/Library/Application Support/Trae/User/{globalStorage,workspaceStorage/*}/state.vscdb`<br>`~/Library/Application Support/Trae CN/User/{globalStorage,workspaceStorage/*}/state.vscdb`<br>`~/.trae/cli/sessions/YYYY/MM/DD/rollout-*.jsonl` | From source or docs |
| VS Code Copilot Chat | `vscode-copilot` | `~/Library/Application Support/Code/User/workspaceStorage/*/chatSessions/*.json(l)`<br>`~/Library/Application Support/Code/User/globalStorage/emptyWindowChatSessions/*.json(l)`<br>`(also Code - Insiders, VSCodium, and ~/.config/<variant> on Linux)` | From source or docs |
| Windsurf | `windsurf` | `~/.codeium/windsurf/cascade/<cascade-id>.pb`<br>`~/Library/Application Support/Windsurf/User/{globalStorage,workspaceStorage/*}/state.vscdb` | From source or docs |
| ZCode | `zcode` | `~/.zcode/cli/db/db.sqlite (session, model_usage, tool_usage)` | From source or docs |
| Zed Agent | `zed` | `~/Library/Application Support/Zed/threads/threads.db`<br>`~/.local/share/zed/threads/threads.db` | From source or docs |

Notes:

- "Basis" column: **Verified on real data** = tested end to end with real data; **From source or docs** = implemented from official source code or docs, without a real sample; **Placeholder** = no public local storage format found; the adapter only registers the name and `detect()` always returns False.
- Regular chats in Claude Desktop live only on the server, so there are no readable local records; sessions from the desktop app's Code tab are written to `~/.claude/projects` and already counted under Claude Code, so they aren't counted twice.
- Orca doesn't create sessions of its own: the Claude, Codex, Cursor and other agents it launches write their own records, which the corresponding adapters count.
- Cursor is named after its data directory; Grok means the Grok CLI and the Grok Bot desktop app.

## Privacy guarantees

1. **No network**: at startup the program replaces Python's socket connect functions with ones that raise an error, so no code can send a network request. The code uses only the standard library, with no third-party dependencies.
2. **The page doesn't go online either**: all styles, scripts and data in the HTML are inlined, with no CDN, external fonts or images; the Content-Security-Policy in the page header blocks all network requests (`connect-src 'none'` and so on). Share images are drawn locally in the browser with Canvas.
3. **Read-only**: adapters only read files. SQLite databases are always copied to the system temp directory first and opened read-only, so no lock or journal files appear next to the original; temporary copies are deleted when the run ends.
4. **No credentials**: when walking files it skips any whose name contains auth, token, secret, credential, cookie, key, password, oauth, `.env` and the like; when reading databases of apps such as Cursor it only queries session-related keys and never login credentials.
5. **No conversation content**: stats only use each record's timestamp, role, model, token usage and tool names, plus session titles/summaries. Only sessions without a title fall back to the first question, truncated into a title. Content never enters the stats and is never written to the page; the page holds only totals and short labels (app names, model names, task categories, title keywords).
6. **Redaction before sharing**: project names and keywords that may be proper nouns are hidden by default; when you need to send the HTML file itself, generate it with `--strict` so those labels are never written into the file at all.

## How cost is estimated

- The price table is in `data/pricing.json`, in USD per million tokens, matched against model ids by regex; feel free to edit it.
- Formula: non-cached input × input price + (output + reasoning) × output price + cache reads × cache-read price + cache writes × cache-write price. Models without cache prices are estimated at 0.1× (read) and 1.25× (write) the input price.
- When the source data includes a USD cost (e.g. OpenCode, Cline, Pi), that is used first.
- Models without public pricing count as 0, and the page notes how many there are; apps that don't store tokens locally (e.g. newer Cursor versions, the Grok Bot desktop app) also count as 0 cost.
- This is an **estimate at API list prices**, not a real bill. Users on subscriptions (Claude Max, ChatGPT Pro, Cursor Pro, etc.) usually spend far less. CNY is converted at a fixed rate of 7.1.

## How things are counted

- **Session**: one conversation in a harness; subagents (subagent / sidechain) count as separate sessions but are excluded from task classification, keywords and "longest session".
- **Question**: a message sent by a human, excluding tool results, system injections, command echoes and messages sent on your behalf by other agents.
- **AI reply turn**: one model call is one turn (a single call written across several lines counts once).
- **Tokens**: input + output + reasoning + cache reads + cache writes. Cache reads usually dominate; that's normal for agents that re-read context over and over.
- **Time spent together**: the sum of stretches within a session where adjacent events are no more than 30 minutes apart.
- **Task type**: based on the session title/summary plus the kinds of tools the AI called in the session (tool names are metadata, not conversation content), sorted by built-in rules without calling a model. Sessions where the AI edited more than 3 files count as "Coding" (titles that clearly say bug fixing, testing, code review and so on keep their finer category); when the title says nothing useful, sessions with lots of web searches count as "Research" and those that only run commands count as "Ops & deploys". For catch-all windows that stay open forever and get everything thrown at them (e.g. ones titled "万能问答" or "侧边对话"), the title is ignored and only tools count. Sessions with no human question (scheduled tasks, ones started by other agents) go under "Automations". Rankings are by AI reply turns, not session count, so a one-line question and an afternoon-long task don't count the same.
- **Keywords of the year**: the most frequent words in session titles.
- **Specific tasks (the "things you kept doing" card and the late-night card)**: session titles are shown directly. With the redaction toggle on (the default) they are processed as follows: project names, your username, non-generic English words (usually personal names, company names or internal system names), numbers of 4+ digits, links, emails, @mentions and anything in backticks are all replaced with "××"; titles about sensitive topics such as leaving a job, salary, health, ID or account numbers, or adult content are hidden entirely and shown as "something best left unsaid"; titles that are just window names, like "万能问答" or "侧边对话", don't count as tasks. Turn the toggle off to see the original titles; with `--strict`, original titles are never written into the page. Chinese personal names can't be detected reliably, so take one more look before you share.
- **Late night**: human questions between midnight and 5 a.m. Scheduled tasks and sessions started by other agents don't count, so "a job that ran automatically at 3 a.m." isn't mistaken for you staying up. The late-night card shows the title of that session; with redaction on it only shows the task category, and with `--strict` the title is never written into the page.
- **Active days / streaks / first conversation**: only days with human questions count.
- **This-machine scope**: some apps sync your entire cloud history down to the machine (currently the Grok Bot desktop app, which may include conversations from your phone and other devices). By default only what came after this computer's first local record is counted; older cloud history is excluded and the page says so. Add `--include-cloud` to count everything.
- **Persona of the year**: scored on late-night share, tool-call density, number of apps used, longest session duration, weekend share, streaks, token volume, main task type and so on; the top score wins, with up to 3 extra tags.

## Known limitations

- It depends on each app's local records. History the apps have already cleaned up themselves (e.g. old sessions Codex deleted or compressed, Grok CLI's 30-day auto-cleanup) can't be counted.
- Some old Codex sessions are compressed as `.jsonl.zst`; Python below 3.14 has no standard-library zstd, so those files are skipped (read automatically from 3.14 on).
- Newer Cursor versions don't write tokens locally, and the Grok Bot desktop app has no model or token info locally, so for these two only sessions, messages and time are counted.
- Adapters without a real sample are implemented only from source code or docs and may stop working if the format changes; each run shows how many sessions every harness read, and errors are reported without stopping the run.
- Keywords and task classification are rule-based matches on titles, so very short or casual titles end up in "Misc"; title redaction is rule-based too and may miss Chinese personal names.

## Project layout

```
ai_wrapped/
  __main__.py      CLI entry point (python3 -m ai_wrapped)
  export.py        Renders share images offline with the local browser
  demo.py          Sample data
  runner.py        Runs a single adapter in a subprocess with networking disabled
  adapters/        One module per harness (ones starting with _ hold shared parsing code)
  model.py         Unified data structures Session / Event
  util.py          Read-only helpers: credential skipping, read-only SQLite snapshots, time parsing
  stats.py         Aggregate statistics
  classify.py      Local task classification and keywords
  persona.py       Persona of the year and roast captions
  pricing.py       Cost estimation
  icons.py         Extracts icons offline from local app bundles
  render.py        Builds the single-file HTML
  template.html    Page template (all styles and scripts inlined)
scripts/wrapped.py Agent entry point: generates all share assets in one go, with compact output
bin/cli.js         npx entry point: finds local Python and calls scripts/wrapped.py
data/pricing.json  Model price table
research/          Research notes for each harness
docs/              Preview images for the README (sample data, one set each for Chinese, Japanese and English)
SKILL.md           Agent Skill entry point
```
