# AI 年間レポート · ai-annual-report

[中文](README.md) · **日本語** · [English](README.en.md)

NetEase Cloud Music の年間レポート風「AI 版」。コマンド一つで、Mac に入っている 50 以上の AI コーディング／チャットツール（Claude Code、Codex、Cursor、Gemini CLI、Copilot、Grok など）のローカル記録を読み、あなたの AI 年間レポートと SNS にそのまま投稿できる画像を作ります。

<p align="center"><img src="docs/ja/2026-summary.jpg" width="420" alt="サマリー"></p>

<table>
  <tr><td><img src="docs/ja/2026-card-01.jpg" width="100%"></td><td><img src="docs/ja/2026-card-02.jpg" width="100%"></td><td><img src="docs/ja/2026-card-03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/ja/2026-card-04.jpg" width="100%"></td><td><img src="docs/ja/2026-card-05.jpg" width="100%"></td><td><img src="docs/ja/2026-card-06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/ja/2026-card-07.jpg" width="100%"></td><td><img src="docs/ja/2026-card-08.jpg" width="100%"></td><td><img src="docs/ja/2026-card-09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>画像は <code>--demo</code> のサンプルデータで、文章は Claude が書いたものです。</sub></p>

## クイックスタート

スマホでは prompt をコピーするだけ。PC では Python 3.10+ が必要です（依存パッケージなし）。画像の書き出しにはローカルの Chrome / Edge / Chromium を使います。

### 方法 1：prompt をコピーする（おすすめ）

#### スマホの AI アプリ

[prompts/mobile-ja.md](prompts/mobile-ja.md) を開き、prompt を全文コピーして、Gemini、ChatGPT、Claude などのアプリに送るだけ。そのアプリでの会話を振り返って、アニメーション付きの縦長カードを 9 枚作ってくれます。1 枚ずつスクリーンショットすれば投稿できます。

スマホ版が集計するのはそのアプリだけです。アプリ自身の会話検索に頼るので、数字は推定値です。どこまで検索できるかはアプリと設定次第で、トークン数や費用は取得できません。

#### デスクトップの agent harness

この PC にある対応 AI ツールをまとめて、ローカルの記録から集計します。下の prompt を、ローカルでコマンドを実行できるエージェント（Claude Code、Codex、Cursor など）に送るだけ。インストール不要、Node が必要です：

```text
私の AI 年間レポート（NetEase Cloud Music の年間レポート風）を作ってください。使うのはこのオープンソースツールです：https://github.com/944750720/ai-annual-report

1. npx --yes github:944750720/ai-annual-report --lang ja --print-prompt を実行する。
   私が使った AI ツールをローカルで集計し、執筆ルールと集計値だけを出力します。会話、タイトル、プロジェクト名は含まれません。
2. 出力の指示どおりに中国語・日本語・英語の文章を JSON で書き、一時ファイルに保存する。出力にある数字だけを使い、作り話はしない。
3. npx --yes github:944750720/ai-annual-report --lang ja --copy <JSON ファイルのパス> --copy-by <あなたの名前> を実行する。
4. サマリー画像を見せて、いちばん面白い結果を 1〜2 文で伝え、出力先も教える。

私の会話記録は読まないでください。ファイルのアップロードや公開もしないでください。ファイル名に「自分用」と付く HTML には元のセッションタイトルが入っているので、共有しないよう私に伝えてください。
```

集計はローカルで行い、エージェントは集計値だけを見てパーソナリティと各カードの文章を書きます。人によって中身が変わり、内蔵の文章よりずっと面白くなります。

### 方法 2：Agent Skill としてインストール

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

繰り返し使う人向け。インストール後、エージェントに「AI 年間レポートを作って」と頼むだけで、方法 1 のデスクトップ版と同じ結果になります。

### 方法 3：インストールせずに実行

```bash
npx github:944750720/ai-annual-report
```

完全オフラインで、AI は呼び出さず内蔵の文章を使います。`--demo` を付けるとサンプルデータで試せます。

### 方法 4：クローンして実行

```bash
git clone https://github.com/944750720/ai-annual-report && python3 ai-annual-report/scripts/run.py
```

## 出力

PC 版の既定の出力先は `~/AI-Annual-Report/<年>/`：

- `サマリー.png`：1080×1920、1 年を 1 枚に
- `グリッド/01-09.png`：順番に投稿する 9 枚
- `縦長.jpg`：全カードをつないだ 1 枚
- `シェア用-….html`：厳格にマスキングしたページ、人に送って OK
- `自分用-….html`：元のセッションタイトル入り、共有しないこと

## 主なオプション

| オプション | 内容 |
|---|---|
| `--lang zh` / `ja` / `en` | 言語。既定はシステム言語、ページ内でも切替可 |
| `--year 2025` | 集計する年 |
| `--demo` | サンプルデータ。ローカル記録は読まない |
| `--out-dir パス` | 出力先 |
| `--no-icons` | 各アプリのアイコンを使わない |
| `--html-only` | マスキング済み HTML のみ、画像は作らない |
| `--ai claude` / `codex` / `gemini` | ターミナルから直接実行して AI の文章もほしいとき、ログイン済みの CLI に書かせる（通信あり、送るのは集計値のみ） |

## 対応ツール

- **実機で検証済み**：Claude Code, Codex, Cursor, Copilot CLI, Grok, Antigravity
- **ソース／ドキュメントに基づく実装**：Aider, Amp, Ante, Augment Code, Autohand Code, ChatGPT Desktop, Cline, CodeBuddy, Codebuff, Command Code, Continue, Crush, DeepSeek Harness, Devin CLI, Factory Droid, Gemini CLI, Goose, Hermes Agent, jcode, Kilo Code, Kimi CLI, Kiro, MiMo Code, MiniMax Code, Mistral Vibe, Oh My Pi, OpenClaude, OpenClaw, OpenCode, Pi, prime-agent, Qoder, Qwen Code, Reasonix, Roo Code, Rovo Dev CLI, Trae, VS Code Copilot Chat, Windsurf, ZCode, Zed Agent
- **登録のみ（集計なし）**：Claude デスクトップ（通常チャットはローカルに保存されず、Code タブは Claude Code で集計）、Orca（起動したエージェント側で集計）、Muse Code（ローカル形式が非公開）

未インストールのツールは自動でスキップ。`python3 -m ai_annual_report --list` でデータパスと検出結果を確認できます。調査メモは `research/` にあります。

## プライバシー

- 以下は PC 版の説明です。スマホ版は使っている AI アプリが処理し、そのアプリのプライバシーポリシーに従います。
- 集計はすべてローカル：ネットワークを無効化し、ページの CSP もすべての通信を禁止。
- AI に渡すのは集計値（回数、トークン、費用、ツール名・モデル名、タスク分類）だけで、セッションタイトル、プロジェクト名、会話は含みません。エージェントに文章を書かせず、`--ai` も付けなければ完全オフライン。
- 読み取り専用：元の記録は変更・削除せず、認証情報ファイルは読みません。
- 会話本文は読まない：時刻、モデル、トークン、ツール名、セッションタイトルのみ。
- 共有用はプロジェクト名・人名・社名などを自動マスキング。費用は API 定価での概算で、実際の請求額ではありません。

## License

[MIT](LICENSE)
