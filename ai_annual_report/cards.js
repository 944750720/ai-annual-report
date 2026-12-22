(() => {
"use strict";
const W = 1080, M = 80, IN = W - M * 2;
const INK = "#1b1230", RED = "#f0394b", PINK = "#ffb3cb", YELLOW = "#ffc92b", BLUE = "#2a4bf2", LILAC = "#c7b5ff", NIGHT = "#15123f", WHITE = "#ffffff";
const LEADS = {claude: "#e8693f", codex: "#16a582", cursor: "#dfe0e6", gemini: "#5b8cff", grok: "#d9d6e2", copilot: "#9a7bff", default: RED};
const LATIN = '"Avenir Next Condensed","Bahnschrift","Roboto Condensed","Arial Narrow",';
const FAMILY = {
  zh: {d: LATIN + '"Songti SC","Source Han Serif SC","Noto Serif CJK SC","Noto Serif SC","PingFang SC","Microsoft YaHei",serif', b: '-apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC",sans-serif'},
  ja: {d: LATIN + '"Hiragino Sans","Source Han Sans","Noto Sans CJK JP","Noto Sans JP","Yu Gothic",sans-serif', b: '-apple-system,"Hiragino Sans","Yu Gothic","Noto Sans CJK JP","Noto Sans JP",sans-serif'},
  en: {d: LATIN + 'sans-serif', b: '-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif'}
};
const WORDS = {
  zh: {run: "AI 年度报告", dot: k => k > 1 ? `一个点是 ${k} 次对话` : "一个点就是一次对话", days: "唱片上每一道纹，是这一年里的一天", grid: "一行是一个月，圆点越大那天聊得越多", hair: "头发的长短，是你 24 小时的作息", total: "合计"},
  ja: {run: "AI 年間レポート", dot: k => k > 1 ? `点ひとつが会話 ${k} 回` : "点ひとつが会話 1 回", days: "レコードの溝は、一本が一日", grid: "一行がひと月。点が大きいほどよく話した日", hair: "髪の長さは、24 時間の活動量", total: "合計"},
  en: {run: "AI Annual Report", dot: k => k > 1 ? `One dot is ${k} conversations` : "One dot is one conversation", days: "Every groove on the record is one day of your year", grid: "One row per month. Bigger dots, busier days", hair: "Each lock of hair is an hour of your day", total: "Total"}
};

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const plain = s => String(s ?? "").replace(/([\u3040-\u9fff]) (?=\[\[[\u3040-\u9fff])/g, "$1").replace(/([\u3040-\u9fff]\]\]) (?=[\u3040-\u9fff])/g, "$1").replace(/\[\[(.+?)\]\]/g, "$1");
const list = v => Array.isArray(v) ? v : [];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const f1 = n => +n.toFixed(1);
const pen = document.createElement("canvas").getContext("2d");
let L = "zh";

const MARKS = /[—…“”‘’·]+/g, CJK = {zh: '"Songti SC","PingFang SC","Microsoft YaHei",serif', ja: '"Hiragino Sans","Yu Gothic",sans-serif'};
const width = (s, size, fam = "d", wt = 900) => {
  let w = 0;
  if (fam === "d" && L !== "en") s = s.replace(MARKS, m => { pen.font = `${wt} 100px ${CJK[L]}`; w += pen.measureText(m).width; return ""; });
  pen.font = `${wt} 100px ${FAMILY[L][fam]}`;
  return (w + pen.measureText(s).width) * size / 100;
};
const fit = (s, w, max, fam = "d", wt = 900) => Math.min(max, w / (width(s, 1, fam, wt) || 1));

const OPEN = /^[「『（(《〈【“‘]$/, CLOSE = /^[，。、；：！？）)」』》〉】”’…,.;:!?%～~ー·—]+$/, KANA = /^[\u3040-\u309f]{1,3}$/, KATA = /[\u30a0-\u30ff]$/;
function pieces(s) {
  let raw;
  if (L !== "en" && window.Intl && Intl.Segmenter) raw = [...new Intl.Segmenter(L, {granularity: "word"}).segment(s)].map(x => x.segment);
  else raw = s.match(/[A-Za-z0-9$.,:%+\-_/'’&]+|\s+|./gu) || [];
  const out = [];
  let hold = "";
  for (const t of raw) {
    if (OPEN.test(t)) { hold += t; continue; }
    const last = out[out.length - 1];
    if (t === "·" && last) { if (!last.trim() && out.length > 1) { out.pop(); out[out.length - 1] += last; } out[out.length - 1] += t; continue; }
    const joins = last && !hold && !/\s$/.test(last) && (CLOSE.test(t) || (L === "ja" && (KANA.test(t) && last.length < 9 || KATA.test(last) && /^[\u30a0-\u30ff]/.test(t))) || (/[A-Za-z0-9.\-_/$'’]$/.test(last) && /^[A-Za-z0-9.\-_/$'’%]/.test(t)));
    if (joins) out[out.length - 1] += t; else out.push(hold + t);
    hold = "";
  }
  if (hold) out.push(hold);
  return out;
}
function wrap(s, w, size, fam, wt) {
  const out = [];
  let line = "";
  const queue = pieces(s);
  while (queue.length) {
    const t = queue.shift();
    if (width((line + t).trimEnd(), size, fam, wt) <= w) { line += t; continue; }
    if (line.trim()) { out.push(line.trim()); line = ""; queue.unshift(t.trimStart()); continue; }
    const chars = [...t];
    let n = chars.length;
    while (n > 1 && width(chars.slice(0, n).join(""), size, fam, wt) > w) n--;
    out.push(chars.slice(0, n).join(""));
    if (n < chars.length) queue.unshift(chars.slice(n).join(""));
  }
  if (line.trim()) out.push(line.trim());
  return out;
}
function balance(s, w, size, fam, wt) {
  const n = wrap(s, w, size, fam, wt).length;
  if (n < 2) return wrap(s, w, size, fam, wt);
  let lo = Math.min(w, Math.max(w / 2, ...pieces(s).map(t => width(t.trim(), size, fam, wt) + 1))), hi = w;
  for (let i = 0; i < 7; i++) { const mid = (lo + hi) / 2; if (wrap(s, mid, size, fam, wt).length > n) lo = mid; else hi = mid; }
  return wrap(s, hi, size, fam, wt);
}
const line = (s, x, y, size, fill, o = {}) => `<text x="${f1(x)}" y="${f1(y)}" font-size="${f1(size)}" font-family="${esc(FAMILY[L][o.fam || "d"])}" font-weight="${o.wt || 900}" fill="${fill}"${o.end ? ' text-anchor="end"' : o.mid ? ' text-anchor="middle"' : ""}${o.op ? ` opacity="${o.op}"` : ""}${o.cls ? ` class="${o.cls}"` : ""}${o.tr ? ` transform="${o.tr}"` : ""}>${(o.fam || "d") === "d" && L !== "en" ? esc(s).replace(MARKS, m => `<tspan font-family="${esc(CJK[L])}">${m}</tspan>`) : esc(s)}</text>`;
function para(s, x, y, w, size, fill, o = {}) {
  s = plain(s).trim();
  if (!s) return {s: "", h: 0, n: 0};
  const wt = o.wt || 900, fam = o.fam || "d", lh = size * (o.lh || 1.3);
  let lines = balance(s, w, size, fam, wt);
  while (o.lines && lines.length > o.lines && size > (o.min || 24)) return para(s, x, y, w, size * .92, fill, o);
  const h = lines.length * lh, top = o.up ? y - h : y;
  return {s: lines.map((t, i) => line(t, o.end ? x + w : o.mid ? x + w / 2 : x, top + i * lh + (lh - size) / 2 + size * .86, size, fill, o)).join(""), h, n: lines.length};
}
const small = (s, x, y, w, fill, o = {}) => para(s, x, y, w, 30, fill, {fam: "b", wt: 500, lh: 1.55, ...o});
const quote = (s, x, y, w, fill, o = {}) => para(s, x, y, w, 50, fill, {wt: 700, lh: 1.45, lines: 4, ...o});
const head = (s, fill, w = IN) => para(s, M, 178, w, 62, fill, {lh: 1.25, lines: 2});
const rect = (x, y, w, h, fill, extra = "") => `<rect x="${f1(x)}" y="${f1(y)}" width="${f1(w)}" height="${f1(h)}" fill="${fill}" ${extra}/>`;
const disc = (x, y, r, fill, extra = "") => `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(r)}" fill="${fill}" ${extra}/>`;
const polar = (x, y, r, a) => [f1(x + Math.sin(a) * r), f1(y - Math.cos(a) * r)];
const lum = c => { const v = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16) / 255).map(x => x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const on = c => lum(c) > .2 ? INK : WHITE;

let uid = 0;
function iconAt(src, x, y, z, round) {
  const id = "ic" + (++uid), r = round ? z / 2 : z * .23, grow = round ? 1.5 : 1.24, g = z * grow;
  return `<clipPath id="${id}"><rect x="${f1(x)}" y="${f1(y)}" width="${f1(z)}" height="${f1(z)}" rx="${f1(r)}"/></clipPath><image clip-path="url(#${id})" href="${esc(src)}" x="${f1(x - (g - z) / 2)}" y="${f1(y - (g - z) / 2)}" width="${f1(g)}" height="${f1(g)}"/>`;
}
function record(cx, cy, R, env, o = {}) {
  const r0 = R * .46, groove = lum(env.lead) > .6 ? "#7a7196" : env.lead, label = o.label || YELLOW;
  let s = disc(cx, cy, R, INK);
  if (env.days) {
    const n = env.days.length;
    let quiet = "", busy = "";
    for (let i = 0; i < n; i++) {
      const v = +env.days[i], a = i / n * Math.PI * 2, [x1, y1] = polar(cx, cy, r0, a), [x2, y2] = polar(cx, cy, r0 + (v ? R * (.05 + .43 * v / 9) : R * .008), a);
      if (v) busy += `M${x1} ${y1}L${x2} ${y2}`; else quiet += `M${x1} ${y1}L${x2} ${y2}`;
    }
    s += `<path d="${quiet}" stroke="${groove}" stroke-opacity=".45" stroke-width="${f1(R * .007)}"/><path d="${busy}" stroke="${groove}" stroke-width="${f1(R * .0085)}" stroke-linecap="round"/>`;
  } else {
    for (let k = 0; k < 17; k++) s += `<circle cx="${cx}" cy="${cy}" r="${f1(R * (.5 + k * .028))}" fill="none" stroke="${groove}" stroke-opacity="${k % 6 === 3 ? .5 : .16}" stroke-width="${f1(R * .005)}"/>`;
    const [a, b] = polar(cx, cy, R * .97, .5), [c, d] = polar(cx, cy, R * .97, .95), [e, f] = polar(cx, cy, R * .5, .95), [g, h] = polar(cx, cy, R * .5, .5);
    const [a2, b2] = polar(cx, cy, R * .97, 3.64), [c2, d2] = polar(cx, cy, R * .97, 4.09), [e2, g2] = polar(cx, cy, R * .5, 4.09), [h2, i2] = polar(cx, cy, R * .5, 3.64);
    s += `<path fill="${groove}" fill-opacity=".13" d="M${a} ${b}A${f1(R * .97)} ${f1(R * .97)} 0 0 1 ${c} ${d}L${e} ${f}A${f1(R * .5)} ${f1(R * .5)} 0 0 0 ${g} ${h}ZM${a2} ${b2}A${f1(R * .97)} ${f1(R * .97)} 0 0 1 ${c2} ${d2}L${e2} ${g2}A${f1(R * .5)} ${f1(R * .5)} 0 0 0 ${h2} ${i2}Z"/>`;
  }
  const rl = R * .34;
  s += disc(cx, cy, rl, label);
  if (env.icon) s += iconAt(env.icon, cx - rl * .97, cy - rl * .97, rl * 1.94, true);
  else if (env.app) { const z = fit(env.app, rl * 1.5, rl * .42); s += line(env.app, cx, cy - rl * .3, z, on(label), {mid: true}) + line(String(env.year), cx, cy + rl * .55, rl * .26, on(label), {mid: true}); }
  s += disc(cx, cy, R * .022, o.bg || env.lead);
  return `<g class="spin" style="transform-origin:${f1(cx)}px ${f1(cy)}px">${s}</g>`;
}

const DRAW = {
  cover(c, e, H) {
    const bg = e.lead, fg = on(bg);
    const lift = c.quote ? quote(c.quote, M, H - 100, IN, fg, {up: true}) : {s: "", h: 0};
    let y = H - 100 - lift.h - (lift.h ? 24 : 0);
    const sub = para(c.sub, M, y, IN, 34, fg, {up: true, fam: "b", wt: 500, lh: 1.5, lines: 4}); y -= sub.h + (sub.h ? 18 : 0);
    const cap = e.days ? small(WORDS[L].days, M, y, IN, fg, {up: true, wt: 700}) : {s: "", h: 0}; y -= cap.h + (cap.h ? 14 : 0);
    const title = c.title ? para(c.title, M, y, IN, 86, fg, {up: true, lh: 1.2, lines: 2}) : para(c.head, M, y, IN, 62, fg, {up: true, lh: 1.25, lines: 2}); const z = fit(c.big, IN, 520); y -= title.h + 26 + (/[\u3040-\u9fff]/.test(c.big) ? z * .1 : 0);
    const s = record(690, Math.min(H * .4, y - 620), 600, e, {bg}) + line(c.big, M - z * .02, y, z, e.hi) + title.s + cap.s + sub.s + lift.s;
    return {bg, s};
  },
  first(c, e, H) {
    const bg = PINK, h = head(c.head, INK), z = fit(c.big, IN, 330);
    let y = 178 + h.h + z * .98, s = h.s + line(c.big, M, y, z, RED);
    const t = para(c.title, M, y + 44, IN, 54, INK, {lh: 1.35, lines: 3}); s += t.s; y += 44 + t.h + 36;
    list(c.stats).forEach(([v, l], i) => { const w = IN / 3; const vz = fit(v, w - 50, 74); s += line(v, M + i * w, y + 74, vz, INK) + small(l, M + i * w, y + 90, w - 20, INK).s; });
    if (list(c.stats).length) y += 190;
    const n = small(c.note, M, H - 96, IN, INK, {up: true}), q = quote(c.quote, M, H - 96 - n.h - (n.h ? 20 : 0), IN, INK, {up: true}); s += n.s + q.s;
    const end = H - 96 - n.h - q.h - 60;
    if (e.days) {
      const cap = small(WORDS[L].grid, M, y, IN, INK, {wt: 700}); s += cap.s; y += cap.h + 26;
      const px = IN / 31, py = Math.min((end - y) / 12, 52), first = [...e.days].findIndex(x => +x);
      let d = 0, dots = "";
      for (let m = 0; m < 12; m++) for (let k = 0; k < new Date(e.year, m + 1, 0).getDate(); k++, d++) { const v = +e.days[d] || 0; dots += disc(M + px * (k + .5), y + py * (m + .5), v ? 4.5 + v * Math.min(px, py) * .044 : 2.5, d === first ? RED : INK, v ? "" : 'opacity=".35"'); }
      s += `<g class="wipe">${dots}</g>`;
    }
    return {bg, s};
  },
  dots(c, e, H) {
    const bg = YELLOW, h = head(c.head, INK), num = String(c.big), z = fit(num, c.unit ? IN * .74 : IN, 440);
    let y = 178 + h.h + z * .86, s = h.s + line(num, M - z * .02, y, z, INK, {cls: "count"});
    if (c.unit) s += line(c.unit, M + width(num, z) + 22, y, 62, INK);
    const t = para(c.sub, M, y + 40, IN, 42, INK, {fam: "b", wt: 600, lh: 1.5, lines: 4}); s += t.s; y += 40 + t.h + 26;
    list(c.stats).forEach(([v, l], i) => { const w = IN / 3; s += line(v, M + i * w, y + 74, fit(v, w - 50, 74), INK) + small(l, M + i * w, y + 90, w - 20, INK).s; });
    if (list(c.stats).length) y += 180;
    const q = quote(c.quote, M, y, IN, INK); s += q.s; y += q.h + (q.h ? 24 : 0);
    const total = Math.max(1, Math.round(c.n || 0)), step = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000].find(k => total / k <= 900) || Math.ceil(total / 900), n = Math.max(1, Math.round(total / step));
    const cap = small(WORDS[L].dot(step), M, y, IN, INK, {wt: 700}); s += cap.s; y += cap.h + 34;
    const area = H - 90 - y;
    let cols = 1;
    while (cols < 60 && Math.ceil(n / cols) * IN / cols > area) cols++;
    const p = IN / cols;
    let dots = "";
    for (let i = 0; i < n; i++) dots += disc(M + p * (i % cols + .5), y + p * (Math.floor(i / cols) + .5), p * .37, i % 7 === 3 ? RED : INK);
    return {bg, s: s + `<g class="wipe">${dots}</g>`};
  },
  discs(c, e, H) {
    const bg = PINK, h = head(c.head, INK), num = String(c.big), z = fit(num, IN, 440);
    let y = 178 + h.h + z * .9, s = h.s + line(num, M - z * .02, y, z, INK, {cls: "count"});
    if (c.unit) s += line(c.unit, M, y + 88, 62, INK);
    y += 118;
    const q = quote(c.quote, M, y, IN, INK); s += q.s; y += q.h + 20;
    const it = list(c.parts).filter(p => p[2] > 0).sort((a, b) => b[2] - a[2]);
    if (!it.length) return {bg, s};
    const rel = it.map(p => Math.sqrt(p[2] / it[0][2])), tilt = i => i === 1 ? -.72 : .62;
    let R = W * .42;
    const cyOf = () => Math.min(H - R - 60, y + (H - y) * .56 + 60), topOf = i => cyOf() - (i ? Math.cos(tilt(i)) * (R + R * rel[i] + 6) : 0) - R * rel[i] - (i ? 140 : 0);
    while (R > 200 && Math.min(...it.map((p, i) => topOf(i))) < y + 16) R -= 8;
    const cx = W / 2 + 40, cy = cyOf(), col = [INK, e.lead === "#dfe0e6" || e.lead === "#d9d6e2" ? BLUE : e.lead, YELLOW], put = [];
    it.forEach((p, i) => {
      const r = Math.max(12, R * Math.sqrt(p[2] / it[0][2]));
      const a = tilt(i), [x, yy] = i ? polar(cx, cy, R + r + 6, a) : [cx, cy];
      put.push(disc(x, yy, r, col[i % 3], `class="pop" style="--d:${i * .16}s"`));
      const ins = r > 170, tc = ins ? on(col[i % 3]) : INK, vz = ins ? Math.max(58, r * .3) : 66, ty = ins ? yy - r * .12 : yy - r - 62, tx = clamp(x, M + 110, W - M - 110);
      put.push(line(p[0], tx, ty, vz, tc, {mid: true}) + line(p[1], tx, ty + (ins ? Math.max(56, r * .19) : 40), ins ? 38 : 30, tc, {mid: true, fam: "b", wt: 600}));
    });
    return {bg, s: s + put.join("")};
  },
  columns(c, e, H) {
    const bg = c.kind === "month" ? BLUE : INK, h = head(c.head, WHITE), t = para(c.title, M, 178 + h.h + 8, IN, 120, WHITE, {lh: 1.12, lines: 2, min: 70});
    let y = 178 + h.h + t.h + 30, s = h.s + t.s;
    if (c.sub) { const p = para(c.sub, M, y, IN, 38, WHITE, {fam: "b", wt: 500, lh: 1.5, lines: 3}); s += p.s; y += p.h + 18; }
    const q = quote(c.quote, M, y, IN, c.kind === "month" ? YELLOW : PINK); s += q.s; y += q.h + 14;
    if (c.note) { const n = small(c.note, M, y, IN, WHITE, {op: .75}); s += n.s; y += n.h; }
    const rows = list(c.rows), max = Math.max(...rows.map(r => r.n), 1), cw = W / rows.length, month = c.kind === "month", capH = month ? 60 : 300, room = H - y - capH - 40;
    const col = [e.lead, YELLOW, PINK, BLUE, LILAC, RED];
    rows.forEach((r, i) => {
      const bh = Math.max(16, room * r.n / max), x = i * cw, top = H - bh, hi = i === c.hi;
      s += rect(x, top, cw + 1, bh + 2, month ? (hi ? YELLOW : i % 2 ? "#6f86ff" : "#8a9dff") : col[i % 6], `class="rise" style="--d:${f1(i * .05)}s"`);
      if (month) { s += line(r.name, x + cw / 2, H - 34, hi ? 46 : 34, INK, {mid: true}); return; }
      const nz = Math.min(38, fit(r.name, cw - 18, 38, "b", 700)), two = nz < 26 && /[ ]/.test(r.name);
      const names = two ? [r.name.slice(0, r.name.lastIndexOf(" ")), r.name.slice(r.name.lastIndexOf(" ") + 1)] : [r.name], sz = two ? Math.min(32, ...names.map(k => fit(k, cw - 18, 32, "b", 700))) : nz;
      names.reverse().forEach((k, j) => { s += line(k, x + cw / 2, top - 28 - j * sz * 1.2, sz, WHITE, {mid: true, fam: "b", wt: 700}); });
      const up = top - 28 - names.length * sz * 1.2;
      s += line(r.val, x + cw / 2, up - 8, fit(r.val, cw - 24, 58), WHITE, {mid: true});
      if (r.icon) { const g = Math.min(110, cw * .56); s += iconAt(r.icon, x + cw / 2 - g / 2, up - 76 - g, g); }
    });
    return {bg, s};
  },
  names(c, e, H) {
    const bg = YELLOW, h = head(c.head, INK), rows = list(c.rows), max = Math.max(...rows.map(r => r.n), 1);
    const q = quote(c.quote, M, H - 100, IN, INK, {up: true}), t = c.sub ? para(c.sub, M, 178 + h.h + 14, IN, 38, INK, {fam: "b", wt: 500, lh: 1.5, lines: 3}) : {s: "", h: 0};
    const top = 178 + h.h + t.h + 60, room = H - 100 - q.h - 70 - top;
    let z = rows.map((r, i) => Math.min(fit(r.name, i ? IN * .74 : IN, 260), Math.max(60, 250 * Math.sqrt(r.n / max))));
    for (let i = 1; i < z.length; i++) z[i] = Math.min(z[i], z[i - 1] * .97);
    const tall = a => a.reduce((x, v, i) => x + v * 1.02 + (i ? 18 : 88), 0);
    const k = Math.min(1.25, room / tall(z));
    if (k < 1) z = z.map(v => v * k);
    const slack = Math.max(0, room - tall(z)) / Math.max(1, rows.length);
    let y = top, s = h.s + t.s + q.s;
    rows.forEach((r, i) => {
      y += z[i] * .86;
      s += line(r.name, M - z[i] * .03, y, z[i], i ? INK : (e.lead === YELLOW ? RED : on(e.lead) === INK && lum(e.lead) > .5 ? BLUE : RED));
      if (i) s += line(r.val, W - M, y, 40, INK, {end: true, fam: "b", wt: 600}); else { s += line(r.val, M, y + 74, 46, INK, {fam: "b", wt: 700}); y += 70; }
      y += z[i] * .16 + 18 + Math.min(slack, 150);
    });
    return {bg, s};
  },
  receipt(c, e, H) {
    const bg = lum(e.lead) < .35 && e.lead !== "#e8693f" && e.lead !== RED ? RED : BLUE, h = head(c.head, WHITE);
    const x = 120, w = W - 240, top = 178 + h.h + 90, P = 60;
    const inner = w - P * 2, z = fit(c.big, inner, 270), rows = list(c.rows), n = small(c.note, M, H - 80, IN, WHITE, {up: true});
    const need = 90 + para(c.sub, 0, 0, inner, 40, INK, {fam: "b", wt: 600, lh: 1.4}).h + 36 + rows.length * 74 + 100 + z * .86 + 60 + quote(c.quote, 0, 0, inner, INK, {lines: 3}).h + 60;
    const slack = Math.max(0, H - 150 - n.h - top - need), pitch = 74 + Math.min(34, slack * .55 / Math.max(1, rows.length)), air = Math.min(46, slack * .15);
    let y = top + 90, g = "";
    const sub = para(c.sub, x + P, y, w - P * 2, 40, INK, {fam: "b", wt: 600, lh: 1.4}); g += sub.s; y += sub.h + 36;
    rows.forEach(r => {
      const nz = Math.min(44, fit(r.name, w - P * 2 - width(r.val, 46) - 60, 44, "b", 600)), a = x + P + width(r.name, nz, "b", 600) + 16, b = x + w - P - width(r.val, 48) - 16;
      g += line(r.name, x + P, y + 40, nz, INK, {fam: "b", wt: 600}) + line(r.val, x + w - P, y + 40, 48, INK, {end: true});
      if (b - a > 20) g += `<path d="M${f1(a)} ${f1(y + 38)}H${f1(b)}" stroke="${INK}" stroke-width="4" stroke-dasharray="0 13" stroke-linecap="round" opacity=".45"/>`;
      y += pitch;
    });
    y += 16 + air / 2; g += `<path d="M${x + P} ${y}H${x + w - P}" stroke="${INK}" stroke-width="5"/>`; y += 26;
    g += line(WORDS[L].total, x + P, y + 46, 44, INK, {fam: "b", wt: 700}) + (c.unit ? line(c.unit, x + w - P, y + 46, 44, INK, {end: true, fam: "b", wt: 600}) : "");
    y += 66 + z * .86; g += line(c.big, x + P - z * .02, y, z, RED === bg ? BLUE : RED, {cls: "count"}); y += 44 + air;
    const q = quote(c.quote, x + P, y, w - P * 2, INK, {lines: 3}); g += q.s; y += q.h + 44 + air;
    const t = 40, k = Math.round(w / t);
    y = Math.min(y, H - 130 - n.h);
    let edge = `M${x} ${top}H${x + w}V${f1(y)}`;
    for (let i = 0; i < k; i++) edge += `l${-w / k / 2} 26l${-w / k / 2} -26`;
    const id = "rc" + (++uid);
    return {bg, s: h.s + rect(x - 40, top - 34, w + 80, 68, INK, 'rx="34"') + `<clipPath id="${id}"><rect x="0" y="${top}" width="${W}" height="${H}"/></clipPath><g clip-path="url(#${id})"><g class="print"><path d="${edge}Z" fill="${WHITE}"/>${rect(x, top, w, 34, INK, 'opacity=".16"')}${g}</g></g>` + n.s, fg: WHITE};
  },
  bands(c, e, H) {
    const bg = WHITE, h = head(c.head, INK);
    let y = 178 + h.h + 16, s = h.s;
    if (c.sub) { const p = para(c.sub, M, y, IN, 38, INK, {fam: "b", wt: 500, lh: 1.5, lines: 3}); s += p.s; y += p.h + 14; }
    const q = quote(c.quote, M, y, IN, INK); s += q.s; y += q.h + 14;
    if (c.note) { const n = para(c.note, M, y, IN, 27, INK, {fam: "b", wt: 400, lh: 1.5, op: .72}); s += n.s; y += n.h + 6; }
    y += 34;
    const rows = list(c.rows), sum = rows.reduce((a, r) => a + r.n, 0) || 1, room = H - y, min = 92;
    let hs = rows.map(r => Math.max(min, room * r.n / sum));
    const over = hs.reduce((a, b) => a + b, 0) - room, big = hs.filter(v => v > min).reduce((a, b) => a + b - min, 0);
    hs = hs.map(v => v > min && big ? v - over * (v - min) / big : v);
    const col = [lum(e.lead) > .6 ? RED : e.lead, YELLOW, INK, PINK, BLUE, LILAC];
    rows.forEach((r, i) => {
      const b = hs[i], f = on(col[i % 6]), vz = clamp(b * .3, 42, 84), vw = width(r.val, vz), z = Math.min(fit(r.name, IN - vw - 50, 230), clamp(b * .62, 50, 230)), mid = y + b / 2;
      s += rect(0, y, W, b + 1, col[i % 6], `class="sweep" style="--d:${f1(i * .07)}s"`);
      if (b > 330) { const g = Math.min(fit(r.name, IN, 280), b * .5), all = g * .84 + 112, t0 = y + (b - all) / 2; s += line(r.name, M - g * .02, t0 + g * .8, g, f) + line(r.val, M, t0 + all, 76, f); y += b; return; }
      s += line(r.name, M - z * .02, mid + z * .34, z, f) + line(r.val, W - M, mid + vz * .34, vz, f, {end: true});
      y += b;
    });
    return {bg, s};
  },
  setlist(c, e, H) {
    const bg = LILAC, h = head(c.head, INK), t = para(c.title, M, 178 + h.h + 8, IN, 92, INK, {lh: 1.2, lines: 3}), n = small(c.note, M, H - 90, IN, INK, {up: true}), q = quote(c.quote, M, H - 90 - n.h - (n.h ? 18 : 0), IN, INK, {up: true});
    let y = 178 + h.h + t.h + 56, s = h.s + t.s + n.s + q.s;
    const rows = list(c.rows), step = Math.min(200, (H - 90 - n.h - q.h - 80 - y) / Math.max(1, rows.length));
    rows.forEach((r, i) => {
      const vw = width(r.val, 56), z = fit(r.name, IN - vw - 40, 60);
      s += rect(M, y, IN, 4, INK);
      if (z >= 44) s += line(r.name, M, y + step / 2 + z * .36, z, INK, {wt: 800}); else { const p = para(r.name, M, 0, IN - vw - 40, 44, INK, {wt: 800, lh: 1.2, lines: 2, min: 34}); s += `<g transform="translate(0 ${f1(y + (step - p.h) / 2 + 2)})">${p.s}</g>`; }
      s += line(r.val, W - M, y + step / 2 + 20, 56, lum(e.lead) > .6 ? BLUE : RED, {end: true}); y += step;
    });
    return {bg, s: s + rect(M, y, IN, 4, INK)};
  },
  clock(c, e, H) {
    const bg = lum(e.lead) > .6 ? YELLOW : e.lead, h = head(c.head, INK), z = fit(c.big, IN, 420);
    let y = 178 + h.h + z * .84, s = h.s + line(c.big, M - z * .02, y, z, bg === YELLOW ? INK : WHITE); y += 34;
    const t = para(c.sub, M, y, IN, 42, INK, {fam: "b", wt: 600, lh: 1.5, lines: 2}); s += t.s; y += t.h + 10;
    const q = quote(c.quote, M, H - 96, IN, INK, {up: true}); s += q.s;
    const end = H - 96 - q.h - 50, R = Math.min((end - y) / 2, IN / 2 + 30), cx = W / 2, cy = (y + end) / 2, max = Math.max(...e.hours, 1), r0 = R * .34;
    s += disc(cx, cy, R, INK);
    e.hours.forEach((v, i) => { const a = i / 24 * Math.PI * 2, len = Math.max(6, (R * .84 - r0) * v / max), [x1, y1] = polar(cx, cy, r0, a), [x2, y2] = polar(cx, cy, r0 + len, a); s += `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="${i === c.hi ? YELLOW : PINK}" stroke-width="${f1(R * .068)}" stroke-linecap="round" class="ray" pathLength="1" style="--d:${f1(i * .02)}s"/>`; });
    [0, 6, 12, 18].forEach(k => { const [x, yy] = polar(cx, cy, r0 * .66, k / 24 * Math.PI * 2); s += line(String(k), x, yy + 13, 36, WHITE, {mid: true}); });
    return {bg, s};
  },
  night(c, e, H) {
    const bg = NIGHT, moon = "#ffe6a0", h = head(c.head, WHITE, 560), base = H - 420;
    let s = "";
    [[120, 420], [330, 520], [505, 390], [905, 860], [1010, 700], [90, 700], [420, 690]].forEach(([x, y], i) => { s += disc(x, y, i % 3 ? 4 : 7, moon, 'opacity=".8"'); });
    s += `<g class="moon">${disc(850, 420, 270, moon)}${disc(760, 340, 44, "#f3d27c")}${disc(900, 520, 66, "#f3d27c")}${disc(950, 330, 28, "#f3d27c")}</g>` + h.s;
    if (c.date) s += para(c.date, M, 178 + h.h + 6, 480, 46, moon, {wt: 800}).s;
    const z = fit(c.big, IN, 470);
    let y = 690 + z * .74 + (H - 1920) * .3; s += line(c.big, M - z * .02, y, z, WHITE);
    y += 46; const t = para(c.title || c.sub, M, y, IN, 58, WHITE, {lh: 1.35, lines: 3}); s += t.s; y += t.h + 20;
    const q = quote(c.quote, M, y, IN, moon, {lines: 2}); s += q.s; y += q.h + 10;
    if (c.note) s += small(c.note, M, y, IN, "#b9b4ea").s;
    const far = "#2b2772", near = "#0b0926", win = "#39348a";
    [[0, 150, 190], [150, 60, 150], [290, 190, 170], [650, 40, 140], [770, 130, 180], [940, 20, 160]].forEach(([x, dy, w]) => { s += rect(x, base + 80 + dy, w, 420, far); });
    s += rect(60, base + 230, 230, 420, near) + rect(400, base + 60, 400, 460, near) + rect(850, base + 260, 260, 400, near) + rect(470, base + 20, 60, 50, near) + `<path d="M700 ${base + 62}V${base - 30}" stroke="${near}" stroke-width="8"/>`;
    const wins = [];
    for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) wins.push([430 + k * 88, base + 96 + r * 92, 66, 62]);
    for (let r = 0; r < 3; r++) for (let k = 0; k < 3; k++) wins.push([84 + k * 66, base + 262 + r * 74, 46, 44], [876 + k * 74, base + 294 + r * 78, 52, 46]);
    wins.forEach(w => { if (!(w[0] >= 518 && w[0] <= 606 && w[1] <= base + 188 && w[1] >= base + 96)) s += rect(...w, win, 'opacity=".55"'); });
    const X = 518, Y = base + 96, ww = 154, hh = 154;
    s += `<g class="lamp">${rect(X, Y, ww, hh, "#ffc94d")}</g>` + disc(X + 60, Y + 72, 25, INK) + `<path d="M${X + 18} ${Y + hh}q0 -56 42 -56t42 56z" fill="${INK}"/>` + `<path d="M${X + 96} ${Y + hh - 14}l14 -48h40v48z" fill="${WHITE}"/>` + rect(X, Y + hh - 14, ww, 14, "#8a4b16");
    return {bg, s};
  },
  leaf(c, e, H) {
    const bg = lum(e.lead) > .6 || e.lead === RED ? BLUE : "#dc2b3d", h = head(c.head, WHITE), parts = String(c.big).match(/^(\D*?)\s*(\d+)\s*(\D*)$/) || [];
    let s = h.s;
    const q = quote(c.quote, M, H - 100, IN, WHITE, {up: true}), t = para(c.sub, M, H - 100 - q.h - 20, IN, 42, WHITE, {up: true, fam: "b", wt: 500, lh: 1.5, lines: 3});
    let bot = H - 100 - q.h - t.h - 50; s += q.s + t.s;
    if (list(c.stats).length) { bot -= 160; list(c.stats).forEach(([v, l], i) => { const w = IN / 3; s += line(v, M + i * w, bot + 74, fit(v, w - 50, 80), YELLOW) + small(l, M + i * w, bot + 90, w - 20, WHITE).s; }); bot -= 40; }
    const room = bot - 178 - h.h - 110, x = 150, w = W - 300, hh = Math.min(room, /\d/.test(c.big) ? 1040 : 760), top = 178 + h.h + 70 + (room - hh) / 2, md = c.month ? [c.month, c.day, c.unit] : parts[2] ? [parts[1], parts[2], parts[3]] : ["", String(c.big), ""];
    const paper = k => `<rect x="${x}" y="${f1(top)}" width="${w}" height="${f1(hh)}" rx="22" fill="${k}"/>`;
    s += `<g transform="rotate(5 540 ${f1(top + hh / 2)})">${paper(PINK)}</g><g transform="rotate(1.5 540 ${f1(top + hh / 2)})">${paper("#ffe1ea")}</g>`;
    let g = paper(WHITE) + `<path d="M${x} ${f1(top + 150)}V${f1(top + 22)}q0 -22 22 -22H${x + w - 22}q22 0 22 22V${f1(top + 150)}z" fill="${INK}"/>`;
    for (const k of [.22, .78]) g += disc(x + w * k, top + 36, 17, bg);
    g += line(md[0] || String(e.year), W / 2, top + 122, 82, WHITE, {mid: true});
    const foot = md[2] ? 110 : 30, z = Math.min(fit(md[1], w - 120, 900), (hh - 210 - foot) / .74);
    g += line(md[1], W / 2, top + 150 + (hh - 150 - foot) / 2 + z * .36, z, bg, {mid: true});
    if (md[2]) g += line(md[2], W / 2, top + hh - 46, 72, INK, {mid: true});
    return {bg, s: s + `<g transform="rotate(-3 540 ${f1(top + hh / 2)})"><g class="tear">${g}</g></g>`, fg: WHITE};
  },
  facts(c, e, H) {
    const bg = PINK, h = head(c.head, INK), q = quote(c.quote, M, H - 100, IN, INK, {up: true}), it = list(c.stats), top = 178 + h.h + 50, step = (H - 100 - q.h - 70 - top) / Math.max(1, it.length);
    let s = h.s + q.s;
    it.forEach(([v, l], i) => {
      const y = top + i * step, z = Math.min(fit(v, IN * .62, 190), step * .78);
      s += rect(M, y, IN, 4, INK) + line(v, M - z * .02, y + step / 2 + z * .36, z, i % 2 ? INK : RED);
      const p = para(l, M + IN * .66, 0, IN * .34, 34, INK, {fam: "b", wt: 600, lh: 1.35, end: true}); s += `<g transform="translate(0 ${f1(y + (step - p.h) / 2 + 2)})">${p.s}</g>`;
    });
    return {bg, s};
  },
  words(c, e, H) {
    const bg = lum(e.lead) > .6 ? LILAC : e.lead, ink = INK, h = head(c.head, ink), n = small(c.note, M, H - 90, IN, ink, {up: true}), q = quote(c.quote, M, H - 90 - n.h - (n.h ? 18 : 0), IN, ink, {up: true});
    const tags = list(c.tags).map(plain).filter(Boolean), top = 178 + h.h + 50, room = H - 90 - n.h - q.h - 70 - top, plan = tags.length <= 6 ? [1, 1, 1, 1, 1, 1] : [1, 1, 2, 2, 3, 3, 4, 4];
    let rows = [], k = 0;
    for (const p of plan) { if (k >= tags.length) break; rows.push(tags.slice(k, k + p)); k += p; }
    let z = rows.map((r, i) => fit(r.join("  "), IN, 330 - i * 34));
    for (let i = 1; i < z.length; i++) z[i] = Math.min(z[i], z[i - 1]);
    while (rows.length > 3 && z.reduce((a, b) => a + b * 1.12, 0) > room * 1.2) { rows.pop(); z.pop(); }
    const sum = z.reduce((a, b) => a + b * 1.12, 0), sc = Math.min(1, room / sum), gap = Math.min(40, Math.max(0, room - sum * sc) / Math.max(1, rows.length));
    let y = top, s = h.s + n.s + q.s;
    rows.forEach((r, i) => {
      const size = z[i] * sc, free = IN - r.reduce((a, t) => a + width(t, size), 0), g = r.length > 1 ? free / (r.length - 1) : 0;
      let x = r.length === 1 && i % 2 && free > 60 ? M + free : M; y += size * .92;
      r.forEach((t, j) => { s += line(t, x, y, size, (i + j) % 2 ? ink : bg === LILAC ? BLUE : WHITE); x += width(t, size) + g; });
      y += size * .2 + gap;
    });
    return {bg, s};
  },
  persona(c, e, H) {
    const bg = LILAC, h = head(c.head, INK), t = title(c.big, 178 + h.h + 20, INK, 330, 640);
    let y = 178 + h.h + 20 + t.h + 26, s = h.s + t.s;
    const d = para(c.sub, M, y, IN, 44, INK, {fam: "b", wt: 500, lh: 1.5, lines: 4}); s += d.s; y += d.h + 34;
    if (list(c.tags).length) {
      let x = M; const rows = [[]];
      c.tags.forEach(t => { const w = width(t, 42) + 56; if (x + w > W - M && x > M) { x = M; rows.push([]); } rows[rows.length - 1].push([t, x, w]); x += w + 16; });
      rows.forEach(r => { r.forEach(([t, x, w]) => { s += rect(x, y, w, 74, INK, 'rx="37"') + line(t, x + w / 2, y + 52, 42, WHITE, {mid: true, wt: 800}); }); y += 90; });
      y += 6;
    }
    if (c.quote) { const q = quote(c.quote, M, y, IN, INK); s += q.s; y += q.h + 10; }
    if (e.hours) { const p = small(WORDS[L].hair, M, y, IN, INK, {wt: 700}); s += p.s; y += p.h; }
    const spike = e.hours ? 1.62 : 1.24, R = clamp((H - y - 30) / (spike + .42), 180, 420), cx = W / 2, cy = H - R * .42, max = Math.max(...(e.hours || [1]), 1), lead = lum(e.lead) > .6 ? RED : e.lead;
    if (e.hours) e.hours.forEach((v, i) => { const a = (i - 11.5) / 23 * 3.5, [x1, y1] = polar(cx, cy, R * .9, a), [x2, y2] = polar(cx, cy, R * (1.04 + .56 * v / max), a); s += `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="${v === max ? lead : INK}" stroke-width="${f1(R * .115)}" stroke-linecap="round" class="ray" pathLength="1" style="--d:${f1(i * .02)}s"/>`; });
    else { const [ax, ay] = polar(cx, cy, R * 1.12, -1.45), [bx, by] = polar(cx, cy, R * 1.12, 1.45); s += `<path d="M${ax} ${ay}A${f1(R * 1.12)} ${f1(R * 1.12)} 0 0 1 ${bx} ${by}" fill="none" stroke="${lead}" stroke-width="${f1(R * .13)}"/>`; }
    s += disc(cx, cy, R, INK);
    if (!e.hours) for (const k of [-1, 1]) s += rect(cx + k * R * 1.06 - R * .17, cy - R * .32, R * .34, R * .66, lead, `rx="${f1(R * .16)}"`);
    for (const k of [-1, 1]) s += `<g class="blink">${disc(cx + k * R * .36, cy - R * .22, R * .19, WHITE)}${disc(cx + k * R * .36 + R * .03, cy - R * .29, R * .095, INK)}</g>` + disc(cx + k * R * .62, cy + R * .1, R * .1, PINK);
    s += `<path d="M${f1(cx - R * .14)} ${f1(cy + R * .06)}q${f1(R * .14)} ${f1(R * .16)} ${f1(R * .28)} 0" fill="none" stroke="${WHITE}" stroke-width="${f1(R * .045)}" stroke-linecap="round"/>`;
    return {bg, s};
  },
  summary(c, e, H) {
    const bg = e.lead, fg = on(bg);
    let s = "";
    const n = small(c.note, M, H - 78, IN, fg, {up: true, wt: 500}), q = quote(c.quote || c.sub, M, H - 78 - n.h - (n.h ? 14 : 0), IN, fg, {up: true, lines: 3});
    const it = list(c.stats), step = 84, end = H - 78 - n.h - q.h - 50, y0 = end - it.length * step;
    s += record(860, Math.min(480, y0 - 490), 470, e, {bg}) + n.s + q.s;
    it.forEach(([v, l], i) => { const y = y0 + i * step; s += rect(M, y, IN, 4, fg) + line(l, M, y + 56, 38, fg, {fam: "b", wt: 600}) + line(v, W - M, y + 61, fit(v, IN * .62, 62), fg, {end: true}); });
    s += rect(M, end, IN, 4, fg);
    const t = title(c.big, 0, e.hi, 300, y0 - 640), ty = y0 - 34 - t.h; s += `<g transform="translate(0 ${f1(ty)})">${t.s}</g>`;
    return {bg, s, run: c.head};
  },
  plain(c, e, H) {
    const bg = e.lead, fg = on(bg), h = head(c.head, fg), z = fit(c.big, IN, 420);
    let y = 178 + h.h + 30, s = h.s;
    if (z > 150) { y += z * .84; s += line(c.big, M - z * .02, y, z, e.hi, {cls: "count"}); if (c.unit) s += line(c.unit, M, y + 76, 60, fg); y += c.unit ? 100 : 40; }
    else { const t = para(c.big, M, y, IN, 130, e.hi, {lh: 1.15, lines: 4}); s += t.s; y += t.h + 30; }
    const p = para(c.sub, M, y, IN, 44, fg, {fam: "b", wt: 500, lh: 1.5}); s += p.s; y += p.h + 30;
    list(c.stats).forEach(([v, l]) => { s += line(l, M, y + 56, 38, fg, {fam: "b", wt: 600}) + line(v, W - M, y + 60, fit(v, IN * .6, 60), fg, {end: true}); y += 84; });
    s += quote(c.quote, M, y + 10, IN, fg).s;
    return {bg, s: record(760, H - 160, 520, e, {bg}) + s};
  }
};
DRAW.month = DRAW.columns;

function title(text, y, fill, max, room) {
  text = plain(text).trim();
  let best = null;
  const p = pieces(text);
  const count = text.length;
  for (let n = 1; n <= 4; n++) {
    let lo = 1, hi = max;
    for (let i = 0; i < 9; i++) { const mid = (lo + hi) / 2, w = wrap(text, IN, mid); if (w.length <= n && w.every(l => width(l, mid) <= IN) && !broken(w, p, count)) lo = mid; else hi = mid; }
    const size = Math.min(lo, room / (n * 1.12)), ws = balance(text, IN, size, "d", 900).map(l => width(l, size));
    if (best && ws.length > 1 && ws[ws.length - 1] < Math.max(...ws) * .5) continue;
    if (!best || size > best.size * 1.08) best = {size, n};
  }
  const lines = balance(text, IN, best.size, "d", 900), lh = best.size * 1.12;
  return {s: lines.map((t, i) => line(t, M - best.size * .02, y + i * lh + best.size * .9, best.size, fill)).join(""), h: lines.length * lh};
}
function broken(lines, p) {
  const ends = new Set();
  let acc = "";
  for (const t of p) { acc += t; ends.add(acc.replace(/\s/g, "").length); }
  let n = 0;
  return lines.some(l => { n += l.replace(/\s/g, "").length; return !ends.has(n); });
}

function draw(card, env, H = 1920) {
  L = FAMILY[env.lang] ? env.lang : "zh";
  const lead = LEADS[env.brand] || LEADS.default, e = {...env, lead, hi: lum(lead) > .6 ? RED : WHITE}, fn = DRAW[card.kind] || DRAW.plain;
  const made = fn(card, e, H), {bg, s} = made, fg = made.fg || on(bg);
  const run = made.run || `${WORDS[L].run} ${env.year}`;
  return {bg, fg, svg: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc([card.head, card.big, card.unit, card.sub].filter(Boolean).map(plain).join(" "))}">${rect(0, 0, W, H, bg)}${s}${line(run, M, 112, fit(run, made.run ? 480 : IN, 34, "b", 700), fg, {fam: "b", wt: 700})}</svg>`};
}

const CSS = `*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;overflow:hidden;background:#1b1230}
.stage{position:relative;width:100vw;height:100vh;height:100dvh;overflow:hidden;transition:background .5s}
.frame{position:absolute;inset:0;margin:auto;overflow:hidden}
.deck{height:100%;overflow-y:auto;overflow-x:hidden;scroll-snap-type:y mandatory;scrollbar-width:none;overscroll-behavior:contain;outline:0}
.deck::-webkit-scrollbar{display:none}
.card{height:100%;scroll-snap-align:start;scroll-snap-stop:always;overflow:hidden}
.card svg{display:block;width:100%;height:100%}
.bars{position:absolute;z-index:3;top:calc(8px + env(safe-area-inset-top));left:7.4%;right:7.4%;display:flex;gap:4px;pointer-events:none;color:#fff;transition:color .3s}
.bars i{flex:1;height:3px;border-radius:3px;background:currentColor;opacity:.28;transition:opacity .3s}
.bars i.on{opacity:1}
.next{position:absolute;z-index:3;left:50%;bottom:calc(10px + env(safe-area-inset-bottom));width:44px;height:26px;margin-left:-22px;border:0;background:none;color:inherit;cursor:pointer;transition:opacity .3s}
.next svg{width:26px;height:14px}
.stage.wide .frame{border-radius:20px;box-shadow:0 24px 70px rgba(0,0,0,.28)}
.anim .spin{animation:aiar-spin 60s linear infinite;animation-play-state:paused}
.anim .on .spin{animation-play-state:running}
@media (prefers-reduced-motion:no-preference){
.anim .rise,.anim .pop,.anim .blink{transform-box:fill-box}
.anim .rise{transform-origin:50% 100%;transform:scaleY(0);transition:transform .9s cubic-bezier(.16,1,.3,1) var(--d)}
.anim .sweep{transform-box:fill-box;transform-origin:0 50%;transform:scaleX(.02);transition:transform .8s cubic-bezier(.16,1,.3,1) var(--d)}
.anim .pop{transform-origin:50% 50%;transform:scale(.2);transition:transform .9s cubic-bezier(.16,1,.3,1) var(--d)}
.anim .wipe{clip-path:inset(0 0 100% 0);transition:clip-path 1.4s cubic-bezier(.3,.7,.2,1)}
.anim .ray{stroke-dasharray:1 1.2;stroke-dashoffset:.96;transition:stroke-dashoffset .9s cubic-bezier(.16,1,.3,1) var(--d)}
.anim .print{transform:translateY(-1200px);transition:transform 1.5s cubic-bezier(.25,.8,.3,1)}
.anim .moon{transform:translateY(420px);transition:transform 1.6s cubic-bezier(.16,1,.3,1)}
.anim .lamp{opacity:0;transition:opacity .15s 1.2s}
.anim .tear{transform:translateY(-140px) rotate(-7deg);transform-origin:540px 500px;transition:transform .9s cubic-bezier(.16,1,.3,1)}
.anim .on .rise,.anim .on .sweep,.anim .on .pop,.anim .on .print,.anim .on .moon,.anim .on .tear{transform:none}
.anim .on .wipe{clip-path:inset(0)}
.anim .on .ray{stroke-dashoffset:0}
.anim .on .lamp{opacity:1}
.anim .on .blink{animation:aiar-blink 4.6s 1.4s infinite;transform-origin:50% 60%}
}
@media (prefers-reduced-motion:reduce){.anim .spin{animation:none}}
@keyframes aiar-spin{to{transform:rotate(360deg)}}
@keyframes aiar-blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.08)}}`;

function countUp(el) {
  const full = el.textContent, m = full.match(/^(\D*)([\d,]+(?:\.\d+)?)(.*)$/);
  if (!m || matchMedia("(prefers-reduced-motion:reduce)").matches) return;
  const to = parseFloat(m[2].replace(/,/g, "")), dec = (m[2].split(".")[1] || "").length, comma = m[2].includes(","), t0 = performance.now();
  const step = t => {
    const p = clamp((t - t0) / 1300, 0, 1), v = to * (1 - (1 - p) ** 4);
    el.textContent = p < 1 ? m[1] + (comma ? Math.round(v).toLocaleString("en-US") : v.toFixed(dec)) + m[3] : full;
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

const NEXT = {zh: "下一张", ja: "次のカード", en: "Next card"};
function mount(root, cards, env, o = {}) {
  if (!document.getElementById("aiar-css")) { const st = document.createElement("style"); st.id = "aiar-css"; st.textContent = CSS; document.head.prepend(st); }
  root.classList.add("stage");
  root.innerHTML = `<div class="frame"><div class="deck anim" id="deck" tabindex="0"></div><div class="bars">${"<i></i>".repeat(cards.length)}</div><button class="next" type="button" aria-label="${NEXT[env.lang] || NEXT.zh}"><svg viewBox="0 0 26 14" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 2l11 10L24 2"/></svg></button></div>`;
  const frame = root.firstChild, deck = frame.firstChild, bars = deck.nextSibling, next = bars.nextSibling;
  let cur = -1, art = [], size = "";
  const layout = () => {
    const w = root.clientWidth || innerWidth, h = root.clientHeight || innerHeight, wide = w / h > .66;
    const fh = wide ? h - 40 : h, fw = wide ? fh * 9 / 16 : w, key = fw + "x" + fh;
    if (key === size) return;
    size = key;
    root.classList.toggle("wide", wide);
    frame.style.width = fw + "px"; frame.style.height = fh + "px";
    const H = clamp(Math.round(W * fh / fw), 1720, 2500), keep = Math.max(cur, 0);
    art = cards.map(c => draw(c, env, H));
    deck.innerHTML = art.map(a => `<section class="card" style="background:${a.bg}">${a.svg}</section>`).join("");
    cur = -1;
    deck.scrollTop = keep * fh;
    show(keep);
  };
  const show = i => {
    const el = deck.children[i];
    if (!el || i === cur) return;
    cur = i;
    [...bars.children].forEach((b, k) => b.classList.toggle("on", k <= i));
    bars.style.color = next.style.color = art[i].fg;
    next.style.opacity = i ? 0 : 1; next.style.pointerEvents = i ? "none" : "";
    root.style.background = root.classList.contains("wide") ? art[i].bg + "33" : art[i].bg;
    if (o.onchange) o.onchange(i, art[i]);
    if (el.classList.contains("on")) return;
    requestAnimationFrame(() => el.classList.add("on"));
    setTimeout(() => el.classList.add("on"), 80);
    el.querySelectorAll(".count").forEach(countUp);
  };
  const near = () => { const h = deck.clientHeight || 1, i = Math.round(deck.scrollTop / h); if (Math.abs(deck.scrollTop - i * h) < h * .4) show(i); };
  const go = (i, now) => { i = clamp(i, 0, cards.length - 1); deck.scrollTo({top: i * deck.clientHeight, behavior: now ? "auto" : "smooth"}); if (now) show(i); };
  const keys = ev => {
    if (!deck.isConnected || /^(INPUT|TEXTAREA|BUTTON|A)$/.test(ev.target.tagName)) return;
    if (["ArrowDown", "PageDown", " ", "ArrowRight"].includes(ev.key)) { ev.preventDefault(); go(cur + 1); }
    if (["ArrowUp", "PageUp", "ArrowLeft"].includes(ev.key)) { ev.preventDefault(); go(cur - 1); }
  };
  next.onclick = () => go(cur + 1);
  deck.addEventListener("scroll", near, {passive: true});
  addEventListener("keydown", keys);
  addEventListener("resize", layout);
  layout();
  return {go, frame, current: () => cur, destroy: () => { removeEventListener("keydown", keys); removeEventListener("resize", layout); }};
}

const KIND = {HELLO: "cover", CHATS: "dots", TASKS: "bands", AGAIN: "names", NIGHT: "night", BUSY: "leaf", WORDS: "words", YOU: "persona"};
const TITLES = {zh: "我的 AI 年度报告", ja: "わたしの AI 年間レポート", en: "My AI Annual Report"};
function normal(c, i, total, lang) {
  const rows = list(c.rows).filter(Array.isArray).map(([a, b, p]) => ({name: plain(a), val: plain(b), n: clamp(parseFloat(p) || 0, 0, 100)}));
  const stats = list(c.grid).filter(Array.isArray).map(x => [plain(x[0]), plain(x[1])]);
  let kind = KIND[String(c.wm || "").toUpperCase()];
  if (c.cover) kind = "cover"; else if (stats.length && i === total - 1) kind = "summary";
  const big = plain(c.big), m = String(big).match(/^(约|約|~|≈|about)?\s*([\d,]+)$/i), n = m ? Number(m[2].replace(/,/g, "")) : NaN;
  if (!kind) kind = rows.length ? "bands" : list(c.tags).length ? "words" : "plain";
  if ((kind === "bands" || kind === "names") && !rows.length || kind === "dots" && !(n > 0) || kind === "words" && !list(c.tags).length) kind = "plain";
  const o = {kind, head: plain(c.kicker), big: kind === "dots" ? (m[1] ? {zh: "约", ja: "約", en: "~"}[lang] : "") + n.toLocaleString("en-US") : big, n, unit: plain(c.unit), sub: plain(c.sub), quote: plain(c.quote), rows, stats, tags: list(c.tags).map(plain)};
  return o;
}
const APP_BRAND = [[/claude/i, "claude"], [/chatgpt|openai|codex/i, "codex"], [/gemini|google/i, "gemini"], [/grok/i, "grok"], [/copilot/i, "copilot"]];
function render(report) {
  const cards = list(report && report.cards).filter(c => c && typeof c === "object");
  if (!cards.length) throw new Error("no cards");
  const lang = FAMILY[report.lang] ? report.lang : "zh", app = plain(report.app), hit = APP_BRAND.find(([re]) => re.test(app));
  document.documentElement.lang = lang;
  document.title = TITLES[lang];
  document.body.innerHTML = '<div id="aiar"></div>';
  const env = {lang, year: parseInt(report.year, 10) || new Date().getFullYear(), app: app || "AI", brand: hit ? hit[1] : "default"};
  return mount(document.getElementById("aiar"), cards.map((c, i) => normal(c, i, cards.length, lang)), env);
}

const LINES = {
  zh: {keys: ["初遇", "对话", "常做", "话题", "最晚", "最忙", "关键词", "人格"], heads: ["初遇", "这一年，翻到了", "你最常找我做的事", "反复出现的话题", "最晚的一次", "最忙的时候", "年度关键词", "你的年度 AI 人格"], unit: "段对话", part: "App 只能翻到一部分，实际可能更多", found: " 段", grid: ["初遇", "翻到的对话", "最常做的事", "聊得最多", "最晚的一次", "最忙的时候", "年度关键词"], times: " 次", end: "明年，也请多指教。"},
  ja: {keys: ["出会い", "会話", "用事", "話題", "深夜", "繁忙", "キーワード", "人格"], heads: ["はじめまして", "この一年、見つかった会話は", "いちばん頼まれたこと", "何度も出てきた話題", "いちばん遅い時間", "いちばん忙しかった頃", "今年のキーワード", "あなたの AI パーソナリティ"], unit: "件", part: "アプリが見つけられたのは一部だけ。実際はもっと多いかも", found: " 件", grid: ["はじめまして", "見つかった会話", "いちばん多い用事", "いちばん多い話題", "いちばん遅い時間", "いちばん忙しい頃", "今年のキーワード"], times: " 回", end: "来年も、よろしくね。"},
  en: {keys: ["first", "chats", "tasks", "topics", "latest", "busiest", "words", "persona"], heads: ["First hello", "From this year, I found", "What you asked me most", "Topics that kept coming back", "Latest night", "Busiest stretch", "Words of the year", "Your AI persona"], unit: "chats", part: "The app can only find some of them. The real number may be higher", found: "", grid: ["First hello", "Chats found", "Top task", "Top topic", "Latest night", "Busiest stretch", "Word of the year"], times: "", end: "See you next year."}
};
const WMS = ["HELLO", "CHATS", "TASKS", "AGAIN", "NIGHT", "BUSY", "WORDS", "YOU"];
function parse(text) {
  const rows = String(text || "").replace(/<br\s*\/?>/gi, "\n").split(/\r?\n/).map(l => l.replace(/｜/g, "|").replace(/^[\s>*`-]*(?:\d+[.、)]\s*)?/, "").replace(/^\|/, "").replace(/\|?\s*`*\s*$/, "").split("|").map(x => x.replace(/\*\*/g, "").trim())).filter(r => r.length > 1);
  const score = k => rows.filter(r => LINES[k].keys.includes(r[0].toLowerCase())).length;
  const lang = Object.keys(LINES).sort((a, b) => score(b) - score(a))[0], T = LINES[lang];
  if (score(lang) < 2) return null;
  const known = r => APP_BRAND.some(([re]) => re.test(r[0])), found = rows.find(r => /^(app|ai)$/i.test(r[0]) || known(r)) || [], app = known(found.length ? found : [""]) ? ["App", ...found] : found, none = /^(?:|[-—–/]+|无|未知|不详|なし|不明|n\/?a|none|unknown)$/i, cards = [], grid = [];
  const prose = x => /[，。！？、,.!?…]/.test(x) || (lang === "en" ? x.split(/\s+/).length > 3 : [...x].length > 8);
  T.keys.forEach((key, i) => {
    const r = rows.find(x => x[0].toLowerCase() === key);
    if (!r || none.test(r[1])) return;
    const v = r.slice(1), c = {wm: WMS[i], kicker: T.heads[i]};
    if (i === 2 || i === 3) {
      const hit = x => { const m = x.match(/^(.*?)[\s:：(（]*((?:约|約|~|≈)?\s*(\d+(?:\.\d+)?)\s*(%|％|次|回|段|个|個|条|件|轮|遍|篇|场|x|×|times|chats)?)[)）]*$/i); return m && m[1] ? m : null; }, last = v[v.length - 1];
      if (v.length > 1 && !hit(last) && (v.length > 3 || prose(last) || v.slice(0, -1).every(hit))) c.quote = v.pop();
      const items = v.filter(x => !none.test(x)).slice(0, 5), got = items.map(hit);
      if (!items.length) return;
      if (got.every(Boolean)) {
        got.sort((x, y) => y[3] - x[3]);
        const top = Math.max(+got[0][3], 1);
        c.rows = got.map(m => [m[1], m[2].trim() + (m[4] ? "" : T.times), /[%％]/.test(m[4] || "") ? +m[3] : m[3] / top * 100]);
      } else c.rows = items.map((x, k) => { const m = got[k]; return [m && m[4] ? m[1] : x, i === 2 ? String(k + 1) : "", i === 2 ? 50 : 100 / (k + 1)]; });
      c.big = c.rows[0][0];
    } else if (i > 5) {
      c.big = v[0];
      const rest = v.slice(1);
      if (i === 7) c.sub = rest.shift();
      if (rest.length && (rest.length > (i === 7 ? 3 : 4) || prose(rest[rest.length - 1]))) c.quote = rest.pop();
      c.tags = (i === 6 ? [v[0], ...rest] : rest).filter(x => !none.test(x)).slice(0, 6); if (i === 7) c.title = true;
    } else {
      c.big = v[0]; c.sub = v[1]; c.quote = v[2];
      if (i === 0) c.cover = true;
      if (i === 1) { const m = v[0].match(/^(?:翻到了?|至少|共|少なくとも|at least|found)?\s*(约|約|~|≈|about)?\s*([\d,]+)/i); if (m) { c.big = (m[1] || "") + m[2]; c.unit = T.unit; c.sub = [none.test(v[1] || "") ? "" : v[1], T.part].filter(Boolean).join(lang === "en" ? ". " : "。"); } }
    }
    cards.push(c);
    if (i < 7) grid.push([i === 1 && c.unit ? c.big + T.found : c.big, T.grid[i]]);
  });
  const me = cards.find(c => c.wm === "YOU"), year = parseInt((app.join(" ").match(/20\d\d/) || [])[0], 10) || new Date().getFullYear();
  if (grid.length) cards.push({wm: String(year), kicker: TITLES[lang], big: me ? me.big : String(year), grid, quote: T.end});
  return {lang, year, app: (app[1] || "").replace(/\s*[（(].*$/, "").replace(/^[×xX*\s]+$/, "") || "AI", cards};
}

window.AIAR = {render, draw, mount, plain, parse};
const start = () => {
  const pre = window.REPORT ? null : document.querySelector("pre"), report = window.REPORT || (pre && parse(pre.textContent));
  if (!report) return;
  try { render(report); } catch (e) { console.error("ai-annual-report:", e.message); }
};
if (document.body) start(); else addEventListener("DOMContentLoaded", start);
})();
