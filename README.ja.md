# AI 年間レポート · ai-annual-report

[中文](README.md) · **日本語** · [English](README.en.md)

Spotify Wrapped 風（中国の NetEase Cloud Music の年間レポートがモチーフ）の「AI 版」です。コマンド 1 つで、パソコンに入っている 50 種類以上の AI コーディング・チャットアプリのローカル記録を読み取り、この 1 年の AI の使い方を集計して、縦型カード形式の単一ファイル HTML を生成します。さらに、WeChat モーメンツ、小紅書、Weibo、X にそのまま投稿できるサマリーカード、縦長画像、Instagram や X 向けの 3×3 グリッドも作ります。ページと画像は中文・日本語・English に対応しています。

<p align="center">
  <img src="docs/preview-ja-summary.png" width="300" alt="サマリーカードのプレビュー">
  <img src="docs/preview-ja-grid.png" width="340" alt="3×3 グリッドのプレビュー">
</p>
<p align="center"><sub>プレビュー画像は <code>--demo</code> のサンプルデータで、実際の利用記録ではありません。</sub></p>

- **見るもの**：よく使った AI アプリとモデル、token 使用量、API 価格での推定費用、主にどんな作業をしていたか、何時台に一番アクティブか、一番遅くまで起きていた時刻、一番忙しかった日、そして年間 AI パーソナリティとツッコミ風コメントです。
- **見ないもの**：会話の本文。取得するのは時刻、モデル、token、ツール名、セッションタイトルだけです。
- **プライバシー**：完全オフラインで動作し、ネットワークに接続せず、外部 API やモデルも呼び出しません。元の記録は読み取りのみで変更せず、認証情報ファイルには一切触れません。

## クイックスタート

Python 3.10 以上が必要です（標準ライブラリのみ使用、`pip install` は不要）。画像のレンダリングにはローカルの Chrome、Edge、Chromium を使いますが、なくても HTML は生成できます。現在は主に macOS 向けです。

### 方法 1：インストールせずに実行（npx）

```bash
npx github:944750720/ai-annual-report
```

十数秒後に出力フォルダが自動で開きます。記録を一切読まずに、まず見た目だけ確認したい場合は：

```bash
npx github:944750720/ai-annual-report --demo
```

### 方法 2：Agent Skill としてインストールし、ひと言で生成

コマンド 1 行で Claude Code にインストールできます（`-a codex` なら Codex に、`-a` を外すと選択画面が出ます）：

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

インストール後、agent に「今年の AI 年間レポートを作って」と頼むだけです。agent は `scripts/wrapped.py` を実行して 6 行の要約を読むだけで、ソースコードは読まないため、コンテキストはほとんど消費しません。

npx を使わない場合は、skills ディレクトリに clone しても同じです：

```bash
git clone https://github.com/944750720/ai-annual-report ~/.claude/skills/ai-annual-report
```

### 方法 3：clone して Python で実行

```bash
git clone https://github.com/944750720/ai-annual-report && cd ai-annual-report
python3 scripts/wrapped.py
```

## 出力

デフォルトの出力先は `~/AI-Wrapped/<年>/` です。下表は日本語版のファイル名で、ファイル名は `--lang` に従います。中国語版は `总结卡.png`、`九宫格/`、`长图.jpg`、`分享用-…`、`仅自己看-…`、英語版は `summary.png`、`grid/`、`long.jpg`、`share-…`、`private-…` です。

| ファイル | 用途 |
|---|---|
| `サマリー.png` | 1080×1920 の縦長画像。1 枚であなたの 1 年をまとめます |
| `グリッド/01.png` … `09.png` | Instagram や X 向けの 3×3 グリッド。順番どおりに投稿します |
| `縦長.jpg` | 幅 750、全カードを 1 枚につなげた画像 |
| `シェア用-ai-wrapped-<年>.html` | 厳格にマスクした単一ファイルのページ。そのまま人に送ったり、任意の静的ホスティングに置いたりできます |
| `自分用-ai-wrapped-<年>.html` | 元のセッションタイトルを含み、マスクの切り替えができます。人には送らないでください |

## オプション

`npx …`、`python3 scripts/wrapped.py`、`python3 -m ai_wrapped` はいずれも以下のオプションを受け付けます：

| オプション | 効果 |
|---|---|
| `--lang zh` / `ja` / `en` | ページとシェア画像の言語。デフォルトはシステム言語で、ページ右下からいつでも切り替えられます |
| `--year 2025` | 指定した年を集計します。デフォルトは今年です |
| `--demo` | 内蔵のサンプルデータを使い、ローカルの記録は一切読みません |
| `--out-dir パス` | 出力ディレクトリ。デフォルトは `~/AI-Wrapped/<年>` です |
| `--no-icons` | ページに AI アプリのアイコンを入れません（アイコンは各社の商標です） |
| `--include-cloud` | クラウドからローカルに同期された過去の履歴も含めます（デフォルトでは、このマシンにローカル記録が残り始めた以降の分のみ） |
| `--only claude-code,codex` / `--skip cursor` | 指定したアプリだけ実行、またはスキップします |
| `--html-only` | 厳格マスクの HTML だけを出力し、画像はレンダリングしません（`scripts/wrapped.py` 専用） |
| `--verbose` | アプリごとのスキャンログを表示します（`scripts/wrapped.py` 専用） |
| `--no-open` | 生成後にフォルダを自動で開きません（npx 専用） |
| `--list` | 対応アプリ、データパス、このマシンでの検出結果を一覧表示します（`python3 -m ai_wrapped` と併用） |

## ページの使い方

- 上下スワイプ（スマホ）、またはホイール・矢印キー・スペース（PC）でページをめくります。カードは約 17 枚です：オープニング、はじめての会話、セッション総数、token 総数、よく使ったアプリ、推しモデル、推定費用、タスクの種類、くり返していたこと、アクティブな時間帯、一番遅い夜、一番忙しい日、月ごとの推移、付き合い方のクセ、今年のキーワード、年間 AI パーソナリティ、シェア用サマリーカード。
- 配色と背景パターンは「今年一番使った AI」に合わせて変わります。Claude 系は暖かいテラコッタ色 + 光線、Codex は深緑 + 同心円、Cursor はシルバーグレー + パースグリッド、Gemini / Antigravity は青紫 + 星明かり、Grok は黒白紫 + 斜線、Copilot は紫と青緑 + 波紋、それ以外のアプリはデフォルトの NetEase レッドです。背景はゆっくり流れるグラデーションの光とザラついた質感で、表紙には年間 AI の名前が刻まれたレコードが描かれます。
- **AI アイコン**：ローカルにインストール済みのアプリ（`/Applications/*.app` 内の `.icns`）からアイコンを直接取り出し、標準ライブラリでオフライン解析します。ネットからはダウンロードしません。年間 AI のアイコンはレコードの中央、各カードの背景（拡大・傾斜・半透明）、アプリランキング、サマリーカードに表示され、ランキング内でアプリがインストールされている他のソフトにも小さなアイコンが付きます。対応するアプリが入っていないもの（コマンドラインツールのみの場合など）は配色とパターンだけを使います。アイコンは各社の商標なので、入れたくない場合は `--no-icons` を付けてください。
- 右下の **言語ボタン**（中 / 日 / EN）：ページの言語をいつでも切り替えられ、書き出すシェア画像も現在の言語に従います。
- 右下の **「マスク中 / マスク解除」** スイッチ：デフォルトでオンで、プロジェクト名・会社名・人名の可能性があるキーワードやプロジェクト名を隠します。オフにすると表示されます。
- 右下の **「シェア画像」**：ブラウザ内で Canvas を使って PNG を描画します。「サマリー」（1080×1920）、「このページ」（1080×1920）、「縦長画像」（幅 750、全カードを連結）から選べます。スマホではプレビュー画像を長押しすると保存できます。書き出しは現在のマスク設定に従います。
- URL の末尾に `#5` を付けると 5 枚目のカードを直接開けます。
- シェア画像のレンダリング：`--share` はローカルのブラウザをヘッドレスモードで起動して「シェア用」ページを開き、ページが Canvas で画像を描いて PNG データを返します。ブラウザは一時的なプロファイルディレクトリで起動し、バックグラウンド通信・同期・拡張機能はオフにしてあり、ページ自身の Content Security Policy でもあらゆるネットワークリクエストを禁止しています。

## 対応 harness

リストの出典：Orca が対応しているすべての agent harness（Orca.app に内蔵されたリストから抽出、計 47 個。`research/orca-harnesses.md` を参照）に、主要な AI コーディング・チャットアプリを加えたものです。harness ごとに adapter が 1 つあり（`ai_wrapped/adapters/<name>.py`）、ローカルにインストールされていないものは自動でスキップされます。それぞれの調査メモ（パス、形式、token の取得可否、情報源）は `research/<name>.md` にあります。

`python3 -m ai_wrapped --list` を実行すると、最新のリストとこのマシンでの検出結果を確認できます。

adapter は計 51 個です：

| Harness | id | データパス（macOS） | 根拠 |
|---|---|---|---|
| Aider | `aider` | `<project>/.aider.chat.history.md (scanned under ~/Code, ~/Projects, ~/src, ~/dev, ~/work, ... depth <= 3)` | ソース・ドキュメント |
| Amp | `amp` | `~/.local/share/amp/threads/T-*.json` | ソース・ドキュメント |
| Ante | `ante` | `~/.ante/sessions/<session-id>/events.jsonl` | ソース・ドキュメント |
| Antigravity | `antigravity` | `~/.gemini/antigravity/brain/<id>/.system_generated/logs/transcript_full.jsonl`<br>`~/.gemini/antigravity/conversations/<id>.db`<br>`~/.gemini/antigravity/conversation_summaries.db` | 実機検証 |
| Augment Code (Auggie) | `augment` | `~/.augment/sessions-v2/--<cwd>--/<timestamp>_<uuid>.jsonl (Auggie 1.x)`<br>`~/.augment/sessions/<conversationId>.json (Auggie 0.x)` | ソース・ドキュメント |
| Autohand Code | `autohand` | `~/.autohand/sessions/<uuid>-<ms>/{metadata.json,conversation.jsonl}` | ソース・ドキュメント |
| ChatGPT Desktop | `chatgpt-desktop` | `~/Library/Application Support/com.openai.chat/conversations-v2-*/*.json`<br>`~/Library/Application Support/com.openai.chat/conversations-v3-*/*.data (encrypted, not readable)` | ソース・ドキュメント |
| Claude Code | `claude-code` | `~/.claude/projects`<br>`~/.config/claude/projects`<br>`$CLAUDE_CONFIG_DIR/projects` | 実機検証 |
| Claude Desktop | `claude-desktop` | `~/Library/Application Support/Claude (no local chat transcripts; Code tab is covered by claude-code)` | プレースホルダー（ローカルに読めるチャット記録なし） |
| Cline | `cline` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/saoudrizwan.claude-dev/tasks/<id>/ui_messages.json`<br>`~/.cline/data/tasks/<id>/ui_messages.json`<br>`~/.cline/data/sessions/<id>/<id>.messages.json` | ソース・ドキュメント |
| CodeBuddy | `codebuddy` | `~/.codebuddy/projects/<project>/<session>.jsonl`<br>`~/Library/Application Support/CodeBuddyExtension/Data/**/history/<ws>/<conversation>/index.json` | ソース・ドキュメント |
| Codebuff / Freebuff | `codebuff` | `~/.config/manicode/projects/<project-name>/chats/<chatId>/{chat-messages.json,run-state.json,chat-meta.json}` | ソース・ドキュメント |
| Codex | `codex` | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`<br>`~/.codex/archived_sessions/rollout-*.jsonl`<br>`~/.codex/state_*.sqlite` | 実機検証 |
| Command Code | `command-code` | `~/.commandcode/projects/<project-slug>/<session-id>.jsonl` | ソース・ドキュメント |
| Continue | `continue` | `~/.continue/sessions/sessions.json`<br>`~/.continue/sessions/<sessionId>.json` | ソース・ドキュメント |
| Copilot CLI | `copilot-cli` | `~/.copilot/session-state/<id>/events.jsonl`<br>`~/.copilot/session-state/<id>.jsonl`<br>`~/.copilot/session-store.db` | 実機検証 |
| Crush | `crush` | `~/.local/share/crush/projects.json -> <data_dir>/crush.db`<br>`<project>/.crush/crush.db (scanned under ~/Code, ~/Projects, ... depth <= 3)` | ソース・ドキュメント |
| Cursor | `cursor` | `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb`<br>`~/Library/Application Support/Cursor/User/workspaceStorage/*/state.vscdb`<br>`~/.cursor/chats/*/*/store.db` | 実機検証 |
| DeepSeek Harness | `deepseek` | `~/.dsh/sessions/--<cwd>--/<session-id>/session[.vN].jsonl[.zstd]`<br>`~/.deepseek/sessions/*.json`<br>`~/.codewhale/sessions/*.json` | ソース・ドキュメント |
| Devin CLI | `devin` | `~/.local/share/devin/cli/sessions.db (sessions, message_nodes)`<br>`~/.local/share/devin/cli/sessions/<id>/{meta.json,log.jsonl} (DEVIN_SESSION_STORE=files)`<br>`~/.local/share/cognition/cli (pre-2026.3 location)` | ソース・ドキュメント |
| DeepSeek Harness (via deepseek adapter) | `dsh` | `~/.dsh/sessions/--<cwd>--/<sessionId>/session[.vN].jsonl[.zstd] (read by adapters/deepseek.py)` | プレースホルダー（DeepSeek Harness adapter と同じディレクトリのため、重複を回避） |
| Factory Droid | `factory-droid` | `~/.factory/sessions/<project>/<uuid>.jsonl`<br>`~/.factory/sessions/<project>/<uuid>.settings.json` | ソース・ドキュメント |
| Gemini CLI | `gemini-cli` | `~/.gemini/tmp/<project>/chats/session-*.json[l]`<br>`~/.gemini/tmp/<project>/logs.json` | ソース・ドキュメント |
| Goose | `goose` | `~/.local/share/goose/sessions/sessions.db`<br>`~/Library/Application Support/goose/sessions/sessions.db`<br>`~/.local/share/goose/sessions/*.jsonl` | ソース・ドキュメント |
| Grok | `grok` | `~/.grok/sessions/<urlencoded-cwd>/<session-id>/{summary.json,updates.jsonl,signals.json}`<br>`~/Library/Application Support/Grok Bot/sand-client-persistence/*.blob (transcript.replicas.*)` | 実機検証 |
| Hermes Agent | `hermes` | `~/.hermes/state.db`<br>`~/.hermes/profiles/<name>/state.db` | ソース・ドキュメント |
| jcode | `jcode` | `~/.jcode/sessions/session_*.json`<br>`~/.jcode/sessions/session_*.journal.jsonl` | ソース・ドキュメント |
| Kilo Code | `kilo-code` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/kilocode.kilo-code/tasks/<id>/ui_messages.json`<br>`~/.kilocode/cli/global/tasks/<id>/ui_messages.json`<br>`~/.local/share/kilo/kilo.db` | ソース・ドキュメント |
| Kimi CLI | `kimi-cli` | `~/.kimi/sessions/<md5(workdir)>/<session>/wire.jsonl`<br>`~/.kimi-code/sessions/**/agents/<agent>/wire.jsonl`<br>`~/Library/Application Support/kimi-desktop/daimon-share/daimon/runtime/kimi-code/home/sessions` | ソース・ドキュメント |
| Kiro | `kiro` | `~/Library/Application Support/Kiro/User/globalStorage/kiro.kiroagent/`<br>`~/.kiro/sessions/`<br>`~/Library/Application Support/kiro-cli/data.sqlite3` | ソース・ドキュメント |
| MiMo Code | `mimo-code` | `~/.local/share/mimocode/mimocode[-<channel>].db`<br>`~/Library/Application Support/mimocode/`<br>`$MIMOCODE_HOME/data` | ソース・ドキュメント |
| MiniMax Code | `minimax-code` | `~/.minimax/v2/sqlite/runtime-state.sqlite`<br>`~/.minimax-<profile>/v2/sqlite/runtime-state.sqlite` | ソース・ドキュメント |
| Mistral Vibe | `mistral-vibe` | `~/.vibe/logs/session/session_<YYYYMMDD_HHMMSS>_<id8>/{meta.json,messages.jsonl}` | ソース・ドキュメント |
| Muse Code | `muse` | `~/.config/muse/settings.json (config only; session log location undocumented)` | プレースホルダー（公開されたローカル保存形式が見つからない） |
| Oh My Pi | `omp` | `~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>.jsonl[.gz]`<br>`~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<uuidv7>/<agentId>.jsonl (subagents)`<br>`~/.omp/profiles/<name>/agent/sessions` | ソース・ドキュメント |
| OpenClaude | `openclaude` | `~/.openclaude/projects/<sanitized-cwd>/<sessionId>.jsonl`<br>`~/.openclaude/projects/<sanitized-cwd>/<sessionId>/subagents/agent-<id>.jsonl` | ソース・ドキュメント |
| OpenClaw | `openclaw` | `~/.openclaw/agents/<agentId>/agent/openclaw-agent.sqlite (transcript_events)`<br>`~/.openclaw/agents/<agentId>/sessions/<sessionId>.jsonl (legacy)`<br>`~/.openclaw-<profile>, ~/.clawdbot, ~/.moltbot` | ソース・ドキュメント |
| OpenCode | `opencode` | `~/.local/share/opencode/opencode.db`<br>`~/.local/share/opencode/opencode-<channel>.db`<br>`~/.local/share/opencode/storage/{session,message,part}` | ソース・ドキュメント |
| Orca | `orca` | `~/Library/Application Support/orca/agent-session-domain.db (mirror of other harnesses, not counted)`<br>`~/Library/Application Support/orca/orchestration.db (bot/worker routing, no model usage)` | プレースホルダー（独自のセッションを作らず、各 harness 側で集計） |
| Pi | `pi-agent` | `~/.pi/agent/sessions/--<cwd>--/<timestamp>_<uuid>.jsonl` | ソース・ドキュメント |
| prime-agent | `prime-agent` | `~/.prime/agent/sessions/<uuidv7>.jsonl`<br>`~/.prime/agent/session-artifacts/**/*.jsonl (RLM child sessions)` | ソース・ドキュメント |
| Qoder | `qoder` | `~/.qoder/projects/<project>/<session>.jsonl`<br>`~/.qoder-cn/projects/<project>/<session>.jsonl`<br>`~/Library/Application Support/Qoder/SharedClientCache/cli/projects/<project>/<session>.jsonl` | ソース・ドキュメント |
| Qwen Code | `qwen-code` | `~/.qwen/projects/*/chats/*.jsonl`<br>`~/.qwen/tmp/*/chats/*.json` | ソース・ドキュメント |
| Reasonix | `reasonix` | `~/.reasonix/sessions/<YYYYMMDD-HHMMSS.ns>-<model>.jsonl (+ .jsonl.meta)`<br>`~/.reasonix/projects/<slug>/sessions/*.jsonl`<br>`~/.reasonix/stats/YYYY-MM-DD.jsonl (per-request tokens)` | ソース・ドキュメント |
| Roo Code | `roo-code` | `~/Library/Application Support/<Code/Cursor/Windsurf/Antigravity/VSCodium/...>/User/globalStorage/rooveterinaryinc.roo-cline/tasks/<id>/ui_messages.json` | ソース・ドキュメント |
| Rovo Dev CLI | `rovo-dev` | `~/.rovodev/sessions/<session-id>/{session_context.json,metadata.json}` | ソース・ドキュメント |
| Trae | `trae` | `~/Library/Application Support/Trae/User/{globalStorage,workspaceStorage/*}/state.vscdb`<br>`~/Library/Application Support/Trae CN/User/{globalStorage,workspaceStorage/*}/state.vscdb`<br>`~/.trae/cli/sessions/YYYY/MM/DD/rollout-*.jsonl` | ソース・ドキュメント |
| VS Code Copilot Chat | `vscode-copilot` | `~/Library/Application Support/Code/User/workspaceStorage/*/chatSessions/*.json(l)`<br>`~/Library/Application Support/Code/User/globalStorage/emptyWindowChatSessions/*.json(l)`<br>`(also Code - Insiders, VSCodium, and ~/.config/<variant> on Linux)` | ソース・ドキュメント |
| Windsurf | `windsurf` | `~/.codeium/windsurf/cascade/<cascade-id>.pb`<br>`~/Library/Application Support/Windsurf/User/{globalStorage,workspaceStorage/*}/state.vscdb` | ソース・ドキュメント |
| ZCode | `zcode` | `~/.zcode/cli/db/db.sqlite (session, model_usage, tool_usage)` | ソース・ドキュメント |
| Zed Agent | `zed` | `~/Library/Application Support/Zed/threads/threads.db`<br>`~/.local/share/zed/threads/threads.db` | ソース・ドキュメント |

補足：

- 「根拠」列：**実機検証** = 実データで動作確認済み、**ソース・ドキュメント** = 公式のソースコードやドキュメントに基づいて実装し、実機サンプルはなし、**プレースホルダー** = 公開されたローカル保存形式が見つからず、adapter は名前を登録するだけで `detect()` は常に False です。
- Claude デスクトップ版の通常のチャットはサーバー側にしか保存されず、ローカルに読める記録はありません。デスクトップ版 Code タブのセッションは `~/.claude/projects` に書き込まれ、Claude Code として集計済みなので、重複してカウントしません。
- Orca 自体は独自のセッションを作りません。Orca が起動した Claude、Codex、Cursor などの agent がそれぞれ記録を書き込み、対応する adapter が集計します。
- Cursor はデータディレクトリ名に基づく名称です。Grok は Grok CLI と Grok Bot デスクトップ版を指します。

## プライバシーの保証

1. **ネットに接続しない**：起動時に Python の socket 接続関数を、呼ばれると即エラーになるものに置き換えるため、どのコードもネットワークリクエストを送れません。コードは標準ライブラリのみを使い、サードパーティ依存はありません。
2. **ページもネットに接続しない**：HTML 内のスタイル、スクリプト、データはすべてインライン化されており、CDN、外部フォント、外部画像はありません。ページヘッダーの Content-Security-Policy があらゆるネットワークリクエストを禁止しています（`connect-src 'none'` など）。シェア画像はブラウザ内で Canvas を使って描画します。
3. **読み取り専用**：adapter はファイルを読むだけです。SQLite データベースは必ずシステムの一時ディレクトリにコピーしてから読み取り専用で開くため、元のデータベースの横にロックファイルやジャーナルファイルは作られません。一時コピーは実行終了後に削除します。
4. **認証情報は読まない**：ファイルを走査する際、名前に auth、token、secret、credential、cookie、key、password、oauth、`.env` などを含むファイルはスキップします。Cursor などのアプリのデータベースを読むときも、セッション関連のキーだけを照会し、ログイン認証情報は一切照会しません。
5. **会話の本文は読まない**：集計に使うのは各記録の時刻、ロール、モデル、token 使用量、ツール名と、セッションのタイトル・要約だけです。タイトルのないセッションに限り、最初の質問を切り詰めてタイトル代わりにします。本文は集計に使われず、ページにも書き込まれません。ページにあるのは集計値と短いラベル（アプリ名、モデル名、タスク分類、タイトルのキーワード）だけです。
6. **シェア前にマスク**：プロジェクト名や固有名詞の可能性があるキーワードはデフォルトで隠します。HTML ファイル自体を送る必要がある場合は `--strict` で生成すれば、これらのラベルはファイルにそもそも書き込まれません。

## 費用の推定方法

- 価格表は `data/pricing.json` にあり、単位は米ドル / 100 万 token で、モデル id に正規表現でマッチします。自由に編集できます。
- 推定式：非キャッシュ入力 × 入力単価 +（出力 + 推論）× 出力単価 + キャッシュ読み取り × キャッシュ読み取り単価 + キャッシュ書き込み × キャッシュ書き込み単価。キャッシュ単価が記載されていないモデルは、入力単価の 0.1 倍（読み取り）と 1.25 倍（書き込み）で推定します。
- 元データに米ドルの費用が含まれている場合（OpenCode、Cline、Pi など）は、それを優先します。
- 公開価格のないモデルは 0 として計算し、ページにその数を明記します。ローカルで token を取得できないアプリ（新しい Cursor、Grok Bot デスクトップ版など）も費用は 0 になります。
- これは **API の定価に基づく推定** であり、実際の請求額ではありません。サブスクリプション（Claude Max、ChatGPT Pro、Cursor Pro など）を利用している場合、実際の支出は通常これよりはるかに少なくなります。人民元は固定レート 7.1 で換算しています。

## 集計の定義

- **セッション**：各 harness における 1 つの会話です。サブエージェント（subagent / sidechain）は別のセッションとして数えますが、タスク分類、キーワード、「最長セッション」には含めません。
- **質問**：人間が送ったメッセージです。ツールの結果、システムによる挿入、コマンドのエコー、他の agent が代わりに送ったメッセージは除外します。
- **AI の応答回数**：モデル呼び出し 1 回を 1 回と数えます（1 回の呼び出しが複数行に分けて書かれていても 1 回）。
- **token**：入力 + 出力 + 推論 + キャッシュ読み取り + キャッシュ書き込み。通常はキャッシュ読み取りが大半を占めますが、これは agent がコンテキストを繰り返し読み込むためで、正常な現象です。
- **一緒に過ごした時間**：同じセッション内で、隣り合うイベントの間隔が 30 分以内の部分を合計したものです。
- **タスクの種類**：セッションのタイトル・要約と、セッション内で AI が呼び出したツールの種類（ツール名はメタデータであり会話内容ではありません）をもとに、内蔵ルールで分類します。モデルは呼び出しません。AI が 3 つ以上のファイルを変更したセッションは「コーディング」とします（タイトルが明確にバグ修正、テスト、コードレビューなどの場合は細分類を維持）。タイトルに情報がない場合、Web 検索が多いものは「リサーチ」、コマンドを実行するだけのものは「デプロイ・運用」とします。「万能问答」「侧边对话」のように開きっぱなしで何でも放り込むウィンドウは、タイトルを分類に使わずツールだけで判断します。人間の質問がないセッション（定期タスク、他の agent が開始したもの）は「自動タスク」に分類します。ランキングはセッション数ではなく AI の応答回数で決めるので、ひと言の小さな質問と午後いっぱいかかった大仕事が同じ扱いになることはありません。
- **今年のキーワード**：セッションタイトルから頻出語を集計します。
- **具体的なタスク（「くり返していたこと」カードと深夜カード）**：セッションタイトルをそのまま表示します。マスクスイッチがオンのとき（デフォルト）は次のように処理します：プロジェクト名、あなたのユーザー名、一般的でない英単語（多くは人名、会社名、社内システム名）、4 桁以上の番号、リンク、メールアドレス、@メンション、バッククォート内の内容はすべて「××」に置き換えます。退職、給与、健康、身分証や口座、アダルトなどプライバシーに関わる話題のタイトルは丸ごと非表示にし、「ちょっと言えない話題」と表示します。「万能问答」「侧边对话」のようにウィンドウ名にすぎないタイトルはタスクとして数えません。マスクスイッチをオフにすると元のタイトルが表示され、`--strict` では元のタイトルはページに書き込まれません。中国語の人名は確実には判別できないので、シェアする前にご自身でもう一度確認してください。
- **深夜**：0 時から 5 時までの人間による質問です。定期タスクや他の agent が開始したセッションは含めず、「深夜に自動で動いたタスク」をあなたの夜更かしと誤認しないようにしています。深夜カードにはそのときのセッションタイトルを表示します。マスクがオンのときはタスク分類だけを表示し、`--strict` ではタイトルはページに書き込まれません。
- **アクティブ日数 / 連続日数 / はじめての会話**：人間の質問があった日だけを数えます。
- **このマシン基準**：一部のアプリはクラウド上の全履歴をローカルに同期します（現在は Grok Bot デスクトップ版で、スマホなど他のデバイスでの会話を含む場合があります）。デフォルトでは、このパソコンにローカル記録が残り始めた以降の分だけを集計し、それ以前のクラウド履歴は含めません。その旨はページに明記されます。`--include-cloud` を付けるとすべて集計します。
- **年間パーソナリティ**：深夜の割合、ツール呼び出しの密度、使ったアプリの数、最長セッションの時間、週末の割合、連続日数、token 量、主なタスクの種類などでスコアを付け、最も高いものを採用し、サブタグを最大 3 つ付けます。

## 既知の制限

- 各アプリのローカル記録に依存します。アプリ自身が削除した履歴（Codex が削除・圧縮した古いセッション、Grok CLI の 30 日自動削除など）は集計できません。
- Codex の古いセッションの一部は `.jsonl.zst` に圧縮されています。Python 3.14 未満には標準ライブラリの zstd がないため、これらのファイルはスキップします（3.14 以降は自動で読み込みます）。
- 新しい Cursor はローカルに token を書き込まず、Grok Bot デスクトップ版はローカルにモデルと token の情報がないため、この 2 つはセッション、メッセージ、時間だけを集計します。
- 実機サンプルのない adapter はソースコードやドキュメントだけに基づいて実装しているため、形式が変わると読み取れなくなる可能性があります。実行時には harness ごとに読み取ったセッション数が表示され、異常があれば通知しますが、処理は中断しません。
- キーワードとタスク分類はタイトルに対するルールマッチングなので、タイトルが短すぎたり適当すぎたりすると「その他」に分類されます。タイトルのマスクもルールベースのため、中国語の人名を見落とすことがあります。

## ディレクトリ構成

```
ai_wrapped/
  __main__.py      コマンドラインのエントリポイント（python3 -m ai_wrapped）
  export.py        ローカルのブラウザでシェア画像をオフラインレンダリング
  demo.py          サンプルデータ
  runner.py        サブプロセスで個々の adapter を実行し、ネットワークを無効化
  adapters/        harness ごとに 1 モジュール（先頭がアンダースコアのものは共通の解析コード）
  model.py         共通データ構造 Session / Event
  util.py          読み取り専用ユーティリティ：認証情報のスキップ、SQLite の読み取り専用スナップショット、時刻の解析
  stats.py         集計
  classify.py      ローカルでのタスク分類とキーワード
  persona.py       年間パーソナリティとツッコミ文
  pricing.py       費用の推定
  icons.py         ローカルのアプリバンドルからアイコンをオフライン抽出
  render.py        単一ファイル HTML の生成
  template.html    ページテンプレート（スタイルとスクリプトはすべてインライン）
scripts/wrapped.py agent 用エントリポイント：シェア素材を一括生成し、出力は簡潔
bin/cli.js         npx 用エントリポイント：ローカルの Python を探して scripts/wrapped.py を呼び出す
data/pricing.json  モデルの価格表
research/          各 harness の調査メモ
docs/              README 用のプレビュー画像（サンプルデータ、中・日・英各 1 セット）
SKILL.md           Agent Skill のエントリポイント
```
