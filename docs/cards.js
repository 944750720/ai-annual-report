(() => {
"use strict";
const CSS = `*{box-sizing:border-box;margin:0;padding:0}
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
@keyframes bob{50%{transform:translateY(-8px)}}`;
const UI = {
  zh: {title: "我的 AI 年度报告", foot: "AI 年度报告", hint: "上滑查看 ↑"},
  ja: {title: "わたしの AI 年間レポート", foot: "AI 年間レポート", hint: "上にスワイプ ↑"},
  en: {title: "My AI Year in Review", foot: "AI Year in Review", hint: "Swipe up ↑"}
};
const HUES = [330, 265, 200, 185, 250, 15, 285, 300, 340];
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const list = v => Array.isArray(v) ? v : [];
const pct = v => Math.max(0, Math.min(100, parseFloat(v) || 0));

function count(el) {
  const to = +el.dataset.n, t0 = performance.now();
  const step = t => {
    const p = Math.max(0, Math.min((t - t0) / 1400, 1));
    el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3))).toLocaleString("en-US");
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function cardHTML(c, n, total, ui, year) {
  let i = 0, h = "";
  const add = (cls, html) => { h += `<div class="${cls} r" style="--i:${i++}">${html}</div>`; };
  const num = typeof c.big === "number" || /^\d+$/.test(c.big);
  const hue = Number.isFinite(+c.hue) && c.hue !== "" && c.hue != null ? +c.hue : HUES[n % HUES.length];
  if (c.cover) add("vinyl", "");
  add("k", esc(c.kicker));
  add("big" + (c.title ? " t" : ""), `<span${num ? ` data-n="${+c.big}"` : ""}>${num ? 0 : esc(c.big)}</span>${c.unit ? `<small>${esc(c.unit)}</small>` : ""}`);
  if (c.sub) add("sub", esc(c.sub));
  if (list(c.grid).length) add("grid", c.grid.map(([a, b]) => `<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join(""));
  if (list(c.rows).length) add("rows", c.rows.map(([a, b, p]) => `<div class="row" data-p="${pct(p)}"><i></i><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join(""));
  if (list(c.tags).length) add("tags", c.tags.map(t => `<span>${esc(t)}</span>`).join(""));
  if (c.quote) add("q", esc(c.quote));
  return `<section class="card"><div class="in" style="--h:${hue}"><div class="b b1"></div><div class="b b2"></div><div class="b b3"></div><div class="wm">${esc(c.wm)}</div>${h}${n === 0 ? `<div class="hint">${ui.hint}</div>` : ""}<div class="foot"><span>${ui.foot} · ${esc(year)}</span><span>${n + 1} / ${total}</span></div></div></section>`;
}

function render(report) {
  const cards = list(report && report.cards);
  if (!cards.length) throw new Error("no cards");
  const lang = UI[report.lang] ? report.lang : "zh", ui = UI[lang], year = report.year || new Date().getFullYear();
  const body = cards.map((c, n) => cardHTML(c, n, cards.length, ui, year)).join("");
  document.documentElement.lang = lang;
  document.title = ui.title;
  if (!document.getElementById("aiar-css")) {
    const st = document.createElement("style");
    st.id = "aiar-css";
    st.textContent = CSS;
    document.head.appendChild(st);
  }
  document.body.innerHTML = `<div class="deck" id="deck">${body}</div><div class="dots" id="dots">${"<b></b>".repeat(cards.length)}</div>`;
  const deck = document.getElementById("deck"), dots = document.getElementById("dots");
  const activate = sec => {
    const idx = [...deck.children].indexOf(sec);
    [...dots.children].forEach((d, k) => d.classList.toggle("on", k === idx));
    if (sec.classList.contains("on")) return;
    sec.classList.add("on");
    sec.querySelectorAll("[data-n]").forEach(count);
    sec.querySelectorAll(".row").forEach((row, k) => setTimeout(() => { row.querySelector("i").style.width = row.dataset.p + "%"; }, 500 + k * 150));
  };
  const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) activate(e.target); }), {threshold: .6});
  [...deck.children].forEach(s => seen.observe(s));
  setTimeout(() => { if (deck.isConnected && !deck.querySelector(".on")) activate(deck.firstElementChild); }, 60);
}

window.AIAR = {render};
const start = () => {
  if (!window.REPORT) return;
  try { render(window.REPORT); } catch (e) { console.error("ai-annual-report:", e.message); }
};
if (document.body) start(); else addEventListener("DOMContentLoaded", start);
})();
