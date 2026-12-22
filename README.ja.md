# AI 年間レポート · ai-annual-report

[中文](README.md) · **日本語** · [English](README.en.md)

NetEase Cloud Music の年間レポート風「AI 版」。コマンド一つで、Mac に入っている 50 以上の AI コーディング／チャットツール（Claude Code、Codex、Cursor、Gemini CLI、Copilot、Grok など）のローカル記録を読み、あなたの AI 年間レポートと SNS にそのまま投稿できる画像を作ります。

<p align="center"><img src="docs/ja/poster-summary.jpg" width="420" alt="サマリー"></p>

<table>
  <tr><td><img src="docs/ja/poster-01.jpg" width="100%"></td><td><img src="docs/ja/poster-02.jpg" width="100%"></td><td><img src="docs/ja/poster-03.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/ja/poster-04.jpg" width="100%"></td><td><img src="docs/ja/poster-05.jpg" width="100%"></td><td><img src="docs/ja/poster-06.jpg" width="100%"></td></tr>
  <tr><td><img src="docs/ja/poster-07.jpg" width="100%"></td><td><img src="docs/ja/poster-08.jpg" width="100%"></td><td><img src="docs/ja/poster-09.jpg" width="100%"></td></tr>
</table>
<p align="center"><sub>画像は <code>--demo</code> のサンプルデータで、文章は Claude が書いたものです。</sub></p>

## クイックスタート

スマホでは prompt をコピーするだけ。PC では Python 3.10+ が必要です（依存パッケージなし）。画像の書き出しにはローカルの Chrome / Edge / Chromium を使います。

### 方法 1：prompt をコピーする（おすすめ）

スマホでも PC でも、送るのはこの一文だけ。Gemini、ChatGPT、Claude などのアプリか、PC の Claude Code、Codex、Cursor へ：

```text
https://github.com/944750720/ai-annual-report を開いて、README の「AI への説明」に従って私の AI 年間レポートを作り、カードか、開けるカードのリンクをそのまま見せて。
```

- **スマホアプリや Web 版**：AI があなたとの会話履歴を検索し、カードを最大 9 枚作ります。集計するのはそのアプリだけで、数字は推定値です。どこまで検索できるかはアプリと設定次第で、トークン数や費用は取得できません。リンクで開く場合、内容はすべてリンクの中に入っているので、リンクを送るとレポートを見せることになります。
- **PC のエージェント**：このツールを実行して、対応する AI ツールをすべてローカルで集計し、集計値だけを見てパーソナリティと文章を書きます。会話の内容は渡りません。数字はローカルの記録に基づき、トークンや費用などのカードが増え、サマリー、9 枚の画像、縦長画像も書き出します。Node が必要です。

#### AI への説明

GitHub を開けない AI には、下の説明をまるごとコピーして送ってください。

````text
私の AI 年間レポートを作って。あなたの状況に合うほうを選んで：

A. PC でコマンドを実行できるエージェントの場合：npx --yes github:944750720/ai-annual-report --lang ja --print-prompt を実行し、その出力どおりに最後まで進めて。

B. スマホアプリや Web 版の場合：
1. 今年の私との会話履歴を何度か検索し、下の 9 行を私の内容に置き換えて。9 行はできるだけ全部埋める。割合や回数はタイトルと日時から推定し、「約」を付ける。手がかりがまったく無い行だけ消す。作り話はなし、個人情報は××に。形式はそのまま。ツッコミは 20 字以内の、やさしくて少し切ない一言：
App|Gemini（自分の名前に）|2026
出会い|1月3日|話した内容|ツッコミ
会話|約486回|週に何回|ツッコミ
用事|コード40%|文章20%|勉強10%|ツッコミ
話題|週報12回|エラー9回|英語5回|ツッコミ
深夜|03:06|話した内容|ツッコミ
繁忙|11月|忙しかった理由|ツッコミ
キーワード|語1|語2|語3|語4|語5|ツッコミ
人格|おもしろい称号|一言説明|タグ1|タグ2|タグ3|ツッコミ
2. コピーや貼り付けを頼まず、カードをそのまま見せて：
- Web ページをプレビューできる場合：この HTML を生成して実行し、9 行を pre に入れる：
<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body><pre>ここに 9 行を入れる</pre><script src="https://cdn.jsdelivr.net/gh/944750720/ai-annual-report@0.4.0/docs/cards.js"></script></body>
- できない場合：開けるリンクをひとつ渡す。内容は URL の # の後ろに入れる。ブラウザは # より後ろをサーバーに送らず、私のブラウザの中だけで読み取ってカードを描く。9 行を半角の ; でつないで 1 行にし、空白とかっこを取り除いて、# の後ろに付ける：
[AI 年間レポートを見る](https://944750720.github.io/ai-annual-report/#App|Gemini|2026;出会い|1月3日|話した内容|ツッコミ;会話|約486回|週に何回|ツッコミ)
````

### 方法 2：Agent Skill としてインストール

```bash
npx skills add 944750720/ai-annual-report -g -a claude-code
```

繰り返し使う人向け。インストール後、エージェントに「AI 年間レポートを作って」と頼むだけで、PC で方法 1 を使ったときと同じ結果になります。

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

- 以下は PC 版の説明です。スマホ版は使っている AI アプリが処理し、そのアプリのプライバシーポリシーに従います。カードのページは jsDelivr からテンプレートを読み込みますが、レポートのデータは jsDelivr にもカード表示ページのサーバーにも送信されません。
- 集計はすべてローカル：ネットワークを無効化し、ページの CSP もすべての通信を禁止。
- AI に渡すのは集計値（回数、トークン、費用、ツール名・モデル名、タスク分類）だけで、セッションタイトル、プロジェクト名、会話は含みません。エージェントに文章を書かせず、`--ai` も付けなければ完全オフライン。
- 読み取り専用：元の記録は変更・削除せず、認証情報ファイルは読みません。
- 会話本文は読まない：時刻、モデル、トークン、ツール名、セッションタイトルのみ。
- 共有用はプロジェクト名・人名・社名などを自動マスキング。費用は API 定価での概算で、実際の請求額ではありません。

## License

[MIT](LICENSE)
