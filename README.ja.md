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

コードブロック右上のコピーボタンを押して、Gemini、ChatGPT、Claude などのアプリに貼り付けて送るだけ。そのアプリでの会話を振り返って、アニメーション付きの縦長カードを 9 枚作ってくれます。1 枚ずつスクリーンショットすれば投稿できます。

````text
NetEase Cloud Music の年間レポート風に、「AI 年間レポート」を作ってください。対象は、このアプリでのあなたとの会話だけです。アニメーション付きの縦長カード 9 枚にしてください。

【ステップ 1：何が見えるかを先に正直に教えて】
- 過去の会話を検索するツール（過去のチャット検索、最近の会話一覧など）があれば、今年の会話を月ごとに何度も検索して、全部見てから集計してください。
- 長期記憶しかない場合は、記憶だけをもとに書いてください。
- どちらもない場合は、できないとはっきり伝え、どの機能をオンにすればよいか教えてください。作り話はしないでください。

【ステップ 2：集計のルール】
- 実際に見えた情報だけを使ってください。取れない数字は無理に作らず、確かに分かる内容に置き換えてください。推定値には「約」を付けてください。
- 会話のタイトル、時刻、テーマだけを見て、会話の本文は引用しないでください。
- プロジェクト名、社名、人名、アカウント、住所はすべて「××」に置き換え、健康・恋愛・お金などのプライベートな話題は「ちょっと言えない話題」とだけ書いてください。

【ステップ 3：9 枚のカードの中身】
1. はじめまして：今年はじめて話しかけてくれた日と、そのテーマ
2. この一年：会話の総数と、週あたりの平均回数
3. いちばん頼まれたこと：カテゴリ別の上位 3 つと割合
4. 何度も出てきたテーマ：3 つの話題と回数
5. いちばん遅い時間：何時に、どんなカテゴリの話をしていたか
6. いちばん忙しかった頃：どの月で、何に追われていたか
7. 今年のキーワード：5 つ
8. AI パーソナリティ：ユーモアのある称号、2 文の説明、サブタグ 3 つ
9. まとめカード：称号と 6 つのデータ
各カードの最後に、NetEase 風のやさしいツッコミを 1 文（25 文字以内）。

【ステップ 4：出力】
Web プレビュー、canvas、artifact などの機能で、下の HTML テンプレートを実行してください。ルール：
- スタイルとスクリプトはそのまま残し、YEAR、APP、CARDS 配列の中身だけを変えてください（下のデータは例なので、すべて私のデータに置き換えてください）。
- カードの項目：hue 色相（例の値のままで OK）、wm 背景の英字透かし、kicker 小見出し、big 大きな文字（数値ならカウントアップ）、unit 数値の単位、title が true なら大きな文字を小さめに（長い称号向け）、sub 補足、rows ランキング [名前, 表示値, バーの割合]、tags タグ、grid データ枠 [値, 説明]、quote ツッコミ、cover が true ならレコードを表示。
- 外部リソースは一切読み込まないでください。
- どうしても HTML を実行できない場合は、9 枚のカードをテキストで出力し、それぞれ「—— 01 / 09 ——」で始めてください。

最後に、ページの外で 1 文だけ、データの出どころと信頼度を書いてください。例：「検索できた約 120 件の会話にもとづく。回数は推定値」。

テンプレート：

<!DOCTYPE html> <html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"> <title>わたしの AI 年間レポート</title> 
<style>*{box-sizing:border-box;margin:0;padding:0} html,body{height:100%;background:#07050b;color:#fff;font-family:-apple-system,"PingFang SC","Hiragino Sans","Noto Sans CJK SC",sans-serif} .deck{height:100dvh;overflow-y:auto;scroll-snap-type:y mandatory} .deck::-webkit-scrollbar{display:none} .card{height:100dvh;scroll-snap-align:start;display:flex;align-items:center;justify-content:center} .in{position:relative;overflow:hidden;width:100vw;height:100dvh;padding:12% 9% 10%;display:flex;flex-direction:column;justify-content:center;gap:4.2%;background:hsl(var(--h) 45% 7%)} @media (min-aspect-ratio:10/16){.in{border-radius:28px;height:94dvh;width:52.9dvh}} .b{position:absolute;border-radius:50%;filter:blur(50px);opacity:.75;animation:drift 16s ease-in-out infinite alternate} .b1{width:85%;height:55%;left:-25%;top:-12%;background:hsl(var(--h) 90% 55%)} .b2{width:75%;height:50%;right:-30%;top:35%;background:hsl(calc(var(--h) + 50) 90% 50%);animation-duration:21s} .b3{width:70%;height:45%;left:-10%;bottom:-20%;background:hsl(calc(var(--h) - 40) 85% 45%);animation-duration:26s} @keyframes drift{0%{transform:translate(0,0) scale(1)}50%{transform:translate(12%,8%) scale(1.15)}100%{transform:translate(-8%,14%) scale(.95)}} .in::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.14;mix-blend-mode:overlay;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")} .wm{position:absolute;right:-4%;bottom:2%;font-size:min(30vw,17dvh);font-weight:900;letter-spacing:-.04em;color:rgba(255,255,255,.06);line-height:1;pointer-events:none} .in>*:not(.b):not(.wm){position:relative;z-index:1} .k{font-size:min(3.6vw,2dvh);letter-spacing:.18em;color:rgba(255,255,255,.7)} .k::before{content:"";display:inline-block;width:1.6em;height:2px;background:hsl(var(--h) 95% 70%);vertical-align:middle;margin-right:.6em} .big{font-size:min(17vw,9.6dvh);font-weight:900;line-height:1;letter-spacing:-.02em;background:linear-gradient(100deg,#fff 30%,hsl(var(--h) 100% 82%));-webkit-background-clip:text;background-clip:text;color:transparent} .big small{font-size:.3em;font-weight:700;margin-left:.15em;-webkit-text-fill-color:rgba(255,255,255,.85)} .big.t{font-size:min(10.5vw,6dvh)} .sub{font-size:min(4.2vw,2.35dvh);line-height:1.6;color:rgba(255,255,255,.88)} .rows{display:flex;flex-direction:column;gap:min(2.4vw,1.35dvh)} .row{position:relative;display:flex;justify-content:space-between;align-items:center;padding:min(2.4vw,1.35dvh) min(3.4vw,1.9dvh);border-radius:12px;background:rgba(255,255,255,.08);font-size:min(3.9vw,2.2dvh);overflow:hidden} .row i{position:absolute;inset:0 auto 0 0;width:0;background:linear-gradient(90deg,hsl(var(--h) 90% 62% / .55),hsl(var(--h) 90% 62% / .15));transition:width 1.3s cubic-bezier(.2,.8,.2,1)} .row span,.row b{position:relative} .row b{font-weight:800} .grid{display:grid;grid-template-columns:1fr 1fr;gap:min(2.6vw,1.45dvh)} .grid div{padding:min(3.4vw,1.9dvh);border-radius:14px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.08)} .grid b{display:block;font-size:min(5.6vw,3.15dvh);font-weight:800} .grid span{font-size:min(3.2vw,1.8dvh);color:rgba(255,255,255,.6)} .tags{display:flex;flex-wrap:wrap;gap:8px} .tags span{padding:.35em .9em;border-radius:99px;background:rgba(255,255,255,.12);font-size:min(3.8vw,2.1dvh);font-weight:600} .q{font-size:min(4.4vw,2.5dvh);line-height:1.65;padding:min(3.4vw,1.9dvh) min(4vw,2.2dvh);border-left:3px solid hsl(var(--h) 95% 70%);background:rgba(255,255,255,.07);border-radius:0 14px 14px 0;font-family:"Songti SC","Noto Serif CJK SC",serif} .foot{position:absolute!important;left:9%;right:9%;bottom:4%;display:flex;justify-content:space-between;font-size:min(2.8vw,1.55dvh);color:rgba(255,255,255,.45);letter-spacing:.08em} .vinyl{width:min(46vw,26dvh);aspect-ratio:1;border-radius:50%;margin:0 auto 2%;background:radial-gradient(circle,hsl(var(--h) 90% 60%) 0 17%,#111 17.5% 19%,transparent 19.5%),repeating-radial-gradient(circle,#141014 0 2px,#1d181d 2px 4px);box-shadow:0 20px 60px rgba(0,0,0,.6),inset 0 0 0 2px rgba(255,255,255,.06);animation:spin 9s linear infinite} @keyframes spin{to{transform:rotate(360deg)}} .r{opacity:0;transform:translateY(28px);filter:blur(6px);transition:opacity .8s,transform .8s cubic-bezier(.2,.8,.2,1),filter .8s;transition-delay:calc(var(--i) * 120ms + 150ms)} .on .r{opacity:1;transform:none;filter:none} .dots{position:fixed;right:10px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:7px;z-index:9} .dots b{width:5px;height:5px;border-radius:9px;background:rgba(255,255,255,.3);transition:all .3s} .dots b.on{height:18px;background:#fff} .hint{text-align:center;margin-top:2%;font-size:min(3.4vw,1.9dvh);color:rgba(255,255,255,.6);animation:bob 1.6s ease-in-out infinite} @keyframes bob{50%{transform:translateY(-8px)}} </style>
</head><body> <div class="deck" id="deck"></div><div class="dots" id="dots"></div> <script>
const YEAR = 2026, APP = "Gemini";
const CARDS = [
{hue: 330, wm: "HELLO", kicker: "はじめまして", cover: true, big: "1月3日", sub: "今年はじめて話しかけてくれた日。テーマは××についての質問だった", quote: "この一年でこんなに話すなんて、まだ知らなかったね。"},
{hue: 265, wm: "CHATS", kicker: "この一年", big: 486, unit: "回", sub: "週に平均 9.3 回、いちばん多い週は 31 回", quote: "家族への返信より、マメかもしれない。"},
{hue: 200, wm: "TASKS", kicker: "いちばん頼まれたこと", big: "コード", rows: [["コード", "約 41%", 41], ["仕事の文書", "約 23%", 23], ["新しい勉強", "約 15%", 15]], quote: "半分くらいは、バグと知恵比べ。"},
{hue: 185, wm: "AGAIN", kicker: "何度も出てきたテーマ", big: "またこれ", rows: [["API エラーの調査", "17 回", 85], ["週報の手直し", "12 回", 60], ["英文メール", "9 回", 45]], quote: "何度も聞いてくれた質問がある。"},
{hue: 250, wm: "NIGHT", kicker: "いちばん遅い時間", big: "03:06", sub: "12月5日の深夜、仕事の相談をしていた", quote: "街が眠っても、私たちは起きていた。"},
{hue: 15, wm: "BUSY", kicker: "いちばん忙しかった頃", big: "11月", sub: "この月は 96 回。ほとんどがあるリリースの話", quote: "あの月は、きっと大変だったよね。"},
{hue: 285, wm: "WORDS", kicker: "今年のキーワード", big: "デプロイ", tags: ["デプロイ", "週報", "デバッグ", "翻訳", "面接"], quote: "この五つの言葉が、あなたの一年。"},
{hue: 300, wm: "YOU", kicker: "あなたの AI パーソナリティ", big: "深夜のサイバー修行者", title: true, sub: "昼は仕事、夜は修行。ひらめきは決まって午前零時を過ぎてから。", tags: ["効率の鬼", "週報職人", "やさしい質問者"], quote: "この一年、一緒にいてくれてありがとう。"},
{hue: 340, wm: String(YEAR), kicker: "わたしの " + YEAR + " AI 年間レポート · " + APP, big: "深夜のサイバー修行者", title: true, grid: [["486 回", "おしゃべり"], ["コード", "いちばん多い用事"], ["03:06", "いちばん遅い時間"], ["11月", "いちばん忙しい月"], ["デプロイ", "今年のキーワード"], ["1月3日", "はじめまして"]], quote: "来年も、よろしくね。"}
];
const deck = document.getElementById("deck"), dots = document.getElementById("dots"); const esc = s => String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c])); CARDS.forEach((c, n) => { let i = 0, h = ""; const r = (cls, html) => `<div class="${cls} r" style="--i:${i++}">${html}</div>`; if (c.cover) h += r("vinyl", ""); h += r("k", esc(c.kicker)); const isNum = typeof c.big === "number"; h += r("big" + (c.title ? " t" : ""), `<span ${isNum ? `data-n="${c.big}"` : ""}>${isNum ? 0 : esc(c.big)}</span>${c.unit ? `<small>${esc(c.unit)}</small>` : ""}`); if (c.sub) h += r("sub", esc(c.sub)); if (c.grid) h += r("grid", c.grid.map(([a, b]) => `<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join("")); if (c.rows) h += r("rows", c.rows.map(([a, b, p]) => `<div class="row" data-p="${p}"><i></i><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join("")); if (c.tags) h += r("tags", c.tags.map(t => `<span>${esc(t)}</span>`).join("")); if (c.quote) h += r("q", esc(c.quote)); const sec = document.createElement("section"); sec.className = "card"; sec.innerHTML = `<div class="in" style="--h:${c.hue}"><div class="b b1"></div><div class="b b2"></div><div class="b b3"></div><div class="wm">${esc(c.wm)}</div>${h}${n === 0 ? '<div class="hint">上にスワイプ ↑</div>' : ""}<div class="foot"><span>AI 年間レポート · ${YEAR}</span><span>${n + 1} / ${CARDS.length}</span></div></div>`; deck.appendChild(sec); dots.appendChild(document.createElement("b")); }); const count = el => { const to = +el.dataset.n, t0 = performance.now(); const step = t => { const p = Math.min((t - t0) / 1400, 1); el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString(); if (p < 1) requestAnimationFrame(step); }; requestAnimationFrame(step); }; const observer = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; const sec = e.target, idx = [...deck.children].indexOf(sec); if (!sec.classList.contains("on")) { sec.classList.add("on"); sec.querySelectorAll("[data-n]").forEach(count); sec.querySelectorAll(".row").forEach((row, k) => setTimeout(() => row.querySelector("i").style.width = row.dataset.p + "%", 500 + k * 150)); } [...dots.children].forEach((d, k) => d.classList.toggle("on", k === idx)); }), {threshold: .6}); [...deck.children].forEach(s => observer.observe(s)); </script></body></html>
````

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
