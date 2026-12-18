# AI 年間レポート · ai-annual-report

[中文](README.md) · **日本語** · [English](README.en.md)

NetEase Cloud Music の年間レポート風「AI 版」。コマンド一つで、Mac に入っている 50 以上の AI コーディング／チャットツール（Claude Code、Codex、Cursor、Gemini CLI、Copilot、Grok など）のローカル記録を読み、あなたの AI 年間レポートと SNS にそのまま投稿できる画像を作ります。

<p align="center"><img src="docs/ja/summary.jpg" width="420" alt="サマリー"></p>

<table>
  <tr><td><img src="docs/ja/01.jpg" width="100%"></td><td><img src="docs/ja/02.jpg" width="100%"></td><td><img src="docs/ja/03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/ja/04.jpg" width="100%"></td><td><img src="docs/ja/05.jpg" width="100%"></td><td><img src="docs/ja/06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/ja/07.jpg" width="100%"></td><td><img src="docs/ja/08.jpg" width="100%"></td><td><img src="docs/ja/09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>画像は <code>--demo</code> のサンプルデータです。</sub></p>

## クイックスタート

Python 3.10+ が必要です（依存パッケージなし）。画像の書き出しにはローカルの Chrome / Edge / Chromium を使います。

**インストールせずに実行**（ローカルで集計するだけで、AI は呼び出しません。エージェントの指定も不要）：

```bash
npx github:944750720/ai-annual-report
```

`--demo` を付けるとサンプルデータで試せます。

**Agent Skill としてインストール**し、エージェントに「AI 年間レポートを作って」と頼む：

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

**クローンして実行**：

```bash
git clone https://github.com/944750720/ai-annual-report && python3 ai-annual-report/scripts/run.py
```

## 出力

既定の出力先は `~/AI-Annual-Report/<年>/`：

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

## 対応ツール

- **実機で検証済み**：Claude Code, Codex, Cursor, Copilot CLI, Grok, Antigravity
- **ソース／ドキュメントに基づく実装**：Aider, Amp, Ante, Augment Code, Autohand Code, ChatGPT Desktop, Cline, CodeBuddy, Codebuff, Command Code, Continue, Crush, DeepSeek Harness, Devin CLI, Factory Droid, Gemini CLI, Goose, Hermes Agent, jcode, Kilo Code, Kimi CLI, Kiro, MiMo Code, MiniMax Code, Mistral Vibe, Oh My Pi, OpenClaude, OpenClaw, OpenCode, Pi, prime-agent, Qoder, Qwen Code, Reasonix, Roo Code, Rovo Dev CLI, Trae, VS Code Copilot Chat, Windsurf, ZCode, Zed Agent
- **登録のみ（集計なし）**：Claude デスクトップ（通常チャットはローカルに保存されず、Code タブは Claude Code で集計）、Orca（起動したエージェント側で集計）、Muse Code（ローカル形式が非公開）

未インストールのツールは自動でスキップ。`python3 -m ai_annual_report --list` でデータパスと検出結果を確認できます。調査メモは `research/` にあります。

## プライバシー

- 完全オフライン：ネットワークを無効化し、ページの CSP もすべての通信を禁止。
- 読み取り専用：元の記録は変更・削除せず、認証情報ファイルは読みません。
- 会話本文は読まない：時刻、モデル、トークン、ツール名、セッションタイトルのみ。
- 共有用はプロジェクト名・人名・社名などを自動マスキング。費用は API 定価での概算で、実際の請求額ではありません。

## License

[MIT](LICENSE)
