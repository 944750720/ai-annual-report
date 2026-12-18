# AI Year in Review for mobile AI apps (prompt)

Paste everything below into Gemini, ChatGPT, Claude or another AI app. It looks back over your chats in that app and builds 9 animated vertical cards; screenshot them one by one to post.

How accurate the numbers are depends on whether the app can search your past chats. No mobile app can see tokens or cost.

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
Run the HTML template below with your web preview, canvas or artifact feature. Rules:
- Keep the styles and script exactly as they are. Change only YEAR, APP and the contents of the CARDS array (the data below is a sample; replace all of it with mine).
- Card fields: hue (keep the sample values), wm (background watermark word), kicker (small heading), big (large text; numbers count up), unit (unit after a number), title (true shrinks big for long titles), sub (supporting line), rows (ranking: [label, shown value, bar percent]), tags, grid (data tiles: [value, caption]), quote (the teasing line), cover (true shows the spinning record).
- Don't load any external resources.
- If you really can't run HTML, output the 9 cards as text, each starting with "—— 01 / 09 ——".

Finally, outside the page, add one sentence on where the data came from and how reliable it is, e.g. "Based on ~120 conversations found by search; counts are estimates."

Template:

<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>My AI Year in Review</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#07050b;color:#fff;font-family:-apple-system,"PingFang SC","Hiragino Sans","Noto Sans CJK SC",sans-serif}
.deck{height:100dvh;overflow-y:auto;scroll-snap-type:y mandatory}
.deck::-webkit-scrollbar{display:none}
.card{height:100dvh;scroll-snap-align:start;display:flex;align-items:center;justify-content:center}
.in{position:relative;overflow:hidden;width:100vw;height:100dvh;padding:12% 9% 10%;display:flex;flex-direction:column;justify-content:center;gap:4.2%;background:hsl(var(--h) 45% 7%)}
@media (min-aspect-ratio:10/16){.in{border-radius:28px;height:94dvh;width:52.9dvh}}
.b{position:absolute;border-radius:50%;filter:blur(50px);opacity:.75;animation:drift 16s ease-in-out infinite alternate}
.b1{width:85%;height:55%;left:-25%;top:-12%;background:hsl(var(--h) 90% 55%)}
.b2{width:75%;height:50%;right:-30%;top:35%;background:hsl(calc(var(--h) + 50) 90% 50%);animation-duration:21s}
.b3{width:70%;height:45%;left:-10%;bottom:-20%;background:hsl(calc(var(--h) - 40) 85% 45%);animation-duration:26s}
@keyframes drift{0%{transform:translate(0,0) scale(1)}50%{transform:translate(12%,8%) scale(1.15)}100%{transform:translate(-8%,14%) scale(.95)}}
.in::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.14;mix-blend-mode:overlay;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.wm{position:absolute;right:-4%;bottom:2%;font-size:min(30vw,17dvh);font-weight:900;letter-spacing:-.04em;color:rgba(255,255,255,.06);line-height:1;pointer-events:none}
.in>*:not(.b):not(.wm){position:relative;z-index:1}
.k{font-size:min(3.6vw,2dvh);letter-spacing:.18em;color:rgba(255,255,255,.7)}
.k::before{content:"";display:inline-block;width:1.6em;height:2px;background:hsl(var(--h) 95% 70%);vertical-align:middle;margin-right:.6em}
.big{font-size:min(17vw,9.6dvh);font-weight:900;line-height:1;letter-spacing:-.02em;background:linear-gradient(100deg,#fff 30%,hsl(var(--h) 100% 82%));-webkit-background-clip:text;background-clip:text;color:transparent}
.big small{font-size:.3em;font-weight:700;margin-left:.15em;-webkit-text-fill-color:rgba(255,255,255,.85)}
.big.t{font-size:min(10.5vw,6dvh)}
.sub{font-size:min(4.2vw,2.35dvh);line-height:1.6;color:rgba(255,255,255,.88)}
.rows{display:flex;flex-direction:column;gap:min(2.4vw,1.35dvh)}
.row{position:relative;display:flex;justify-content:space-between;align-items:center;padding:min(2.4vw,1.35dvh) min(3.4vw,1.9dvh);border-radius:12px;background:rgba(255,255,255,.08);font-size:min(3.9vw,2.2dvh);overflow:hidden}
.row i{position:absolute;inset:0 auto 0 0;width:0;background:linear-gradient(90deg,hsl(var(--h) 90% 62% / .55),hsl(var(--h) 90% 62% / .15));transition:width 1.3s cubic-bezier(.2,.8,.2,1)}
.row span,.row b{position:relative}
.row b{font-weight:800}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:min(2.6vw,1.45dvh)}
.grid div{padding:min(3.4vw,1.9dvh);border-radius:14px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.08)}
.grid b{display:block;font-size:min(5.6vw,3.15dvh);font-weight:800}
.grid span{font-size:min(3.2vw,1.8dvh);color:rgba(255,255,255,.6)}
.tags{display:flex;flex-wrap:wrap;gap:8px}
.tags span{padding:.35em .9em;border-radius:99px;background:rgba(255,255,255,.12);font-size:min(3.8vw,2.1dvh);font-weight:600}
.q{font-size:min(4.4vw,2.5dvh);line-height:1.65;padding:min(3.4vw,1.9dvh) min(4vw,2.2dvh);border-left:3px solid hsl(var(--h) 95% 70%);background:rgba(255,255,255,.07);border-radius:0 14px 14px 0;font-family:"Songti SC","Noto Serif CJK SC",serif}
.foot{position:absolute!important;left:9%;right:9%;bottom:4%;display:flex;justify-content:space-between;font-size:min(2.8vw,1.55dvh);color:rgba(255,255,255,.45);letter-spacing:.08em}
.vinyl{width:min(46vw,26dvh);aspect-ratio:1;border-radius:50%;margin:0 auto 2%;background:radial-gradient(circle,hsl(var(--h) 90% 60%) 0 17%,#111 17.5% 19%,transparent 19.5%),repeating-radial-gradient(circle,#141014 0 2px,#1d181d 2px 4px);box-shadow:0 20px 60px rgba(0,0,0,.6),inset 0 0 0 2px rgba(255,255,255,.06);animation:spin 9s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.r{opacity:0;transform:translateY(28px);filter:blur(6px);transition:opacity .8s,transform .8s cubic-bezier(.2,.8,.2,1),filter .8s;transition-delay:calc(var(--i) * 120ms + 150ms)}
.on .r{opacity:1;transform:none;filter:none}
.dots{position:fixed;right:10px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:7px;z-index:9}
.dots b{width:5px;height:5px;border-radius:9px;background:rgba(255,255,255,.3);transition:all .3s}
.dots b.on{height:18px;background:#fff}
.hint{text-align:center;margin-top:2%;font-size:min(3.4vw,1.9dvh);color:rgba(255,255,255,.6);animation:bob 1.6s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-8px)}}
</style></head><body>
<div class="deck" id="deck"></div><div class="dots" id="dots"></div>
<script>
const YEAR = 2026, APP = "Gemini";
const CARDS = [
  {hue: 330, wm: "HELLO", kicker: "First hello", cover: true, big: "Jan 3", sub: "The first time you came to me this year, with a question about ××", quote: "You had no idea how much we'd talk this year."},
  {hue: 265, wm: "CHATS", kicker: "This year", big: 486, unit: "chats", sub: "9.3 a week on average, 31 in your busiest week", quote: "More than you text your family."},
  {hue: 200, wm: "TASKS", kicker: "What you asked me most", big: "Coding", rows: [["Coding", "~41%", 41], ["Work docs", "~23%", 23], ["Learning", "~15%", 15]], quote: "Half the year was a battle with bugs."},
  {hue: 185, wm: "AGAIN", kicker: "Topics that kept coming back", big: "This again", rows: [["API errors", "17x", 85], ["Weekly reports", "12x", 60], ["English emails", "9x", 45]], quote: "Some questions you asked again and again."},
  {hue: 250, wm: "NIGHT", kicker: "Latest night", big: "3:06", unit: "a.m.", sub: "Dec 5, still asking me about work", quote: "The city slept. We didn't."},
  {hue: 15, wm: "BUSY", kicker: "Busiest stretch", big: "November", title: true, sub: "96 chats that month, mostly about one big launch", quote: "That month must have been rough."},
  {hue: 285, wm: "WORDS", kicker: "Words of the year", big: "Deploy", tags: ["Deploy", "Reports", "Debugging", "Translation", "Interviews"], quote: "Five words that spell out your year."},
  {hue: 300, wm: "YOU", kicker: "Your AI persona", big: "Midnight Cyber Monk", title: true, sub: "Office by day, enlightenment by night. Your best ideas show up after midnight.", tags: ["Efficiency Freak", "Report Warrior", "Gentle Asker"], quote: "Thanks for spending this year with me."},
  {hue: 340, wm: String(YEAR), kicker: "My " + YEAR + " AI Year in Review · " + APP, big: "Midnight Cyber Monk", title: true, grid: [["486", "chats"], ["Coding", "top task"], ["3:06 a.m.", "latest night"], ["November", "busiest month"], ["Deploy", "word of the year"], ["Jan 3", "first hello"]], quote: "See you next year."}
];
const deck = document.getElementById("deck"), dots = document.getElementById("dots");
const esc = s => String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c]));
CARDS.forEach((c, n) => {
  let i = 0, h = "";
  const r = (cls, html) => `<div class="${cls} r" style="--i:${i++}">${html}</div>`;
  if (c.cover) h += r("vinyl", "");
  h += r("k", esc(c.kicker));
  const isNum = typeof c.big === "number";
  h += r("big" + (c.title ? " t" : ""), `<span ${isNum ? `data-n="${c.big}"` : ""}>${isNum ? 0 : esc(c.big)}</span>${c.unit ? `<small>${esc(c.unit)}</small>` : ""}`);
  if (c.sub) h += r("sub", esc(c.sub));
  if (c.grid) h += r("grid", c.grid.map(([a, b]) => `<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join(""));
  if (c.rows) h += r("rows", c.rows.map(([a, b, p]) => `<div class="row" data-p="${p}"><i></i><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join(""));
  if (c.tags) h += r("tags", c.tags.map(t => `<span>${esc(t)}</span>`).join(""));
  if (c.quote) h += r("q", esc(c.quote));
  const sec = document.createElement("section");
  sec.className = "card";
  sec.innerHTML = `<div class="in" style="--h:${c.hue}"><div class="b b1"></div><div class="b b2"></div><div class="b b3"></div><div class="wm">${esc(c.wm)}</div>${h}${n === 0 ? '<div class="hint">Swipe up ↑</div>' : ""}<div class="foot"><span>AI Year in Review · ${YEAR}</span><span>${n + 1} / ${CARDS.length}</span></div></div>`;
  deck.appendChild(sec);
  dots.appendChild(document.createElement("b"));
});
const count = el => {
  const to = +el.dataset.n, t0 = performance.now();
  const step = t => { const p = Math.min((t - t0) / 1400, 1); el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString(); if (p < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
};
const observer = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  const sec = e.target, idx = [...deck.children].indexOf(sec);
  if (!sec.classList.contains("on")) {
    sec.classList.add("on");
    sec.querySelectorAll("[data-n]").forEach(count);
    sec.querySelectorAll(".row").forEach((row, k) => setTimeout(() => row.querySelector("i").style.width = row.dataset.p + "%", 500 + k * 150));
  }
  [...dots.children].forEach((d, k) => d.classList.toggle("on", k === idx));
}), {threshold: .6});
[...deck.children].forEach(s => observer.observe(s));
</script></body></html>
````
