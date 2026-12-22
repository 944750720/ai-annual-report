(() => {
"use strict";
const TEXT = {
  zh: {h: "AI 年度报告", p: "把 AI 给你的那几行内容（或整段代码）粘贴到这里，就能看到动画卡片。", go: "生成卡片", err: "没认出数据。请完整复制 AI 给的内容，再粘贴一次。", n: "数据只在你的浏览器里处理，不会上传。"},
  ja: {h: "AI 年間レポート", p: "AI が出力した行（またはコード全体）をここに貼り付けると、アニメーション付きカードが表示されます。", go: "カードを作る", err: "データを読み取れませんでした。AI の出力を全部コピーして、もう一度貼り付けてください。", n: "データはブラウザの中だけで処理され、送信されません。"},
  en: {h: "AI Year in Review", p: "Paste the lines (or the whole code) your AI gave you to see the animated cards.", go: "Make my cards", err: "Couldn't read that. Copy everything the AI gave you and paste it again.", n: "Your data stays in this browser and is never uploaded."}
};
const nav = (navigator.language || "en").slice(0, 2);
const t = TEXT[nav] || TEXT.en;
document.documentElement.lang = TEXT[nav] ? nav : "en";
document.title = t.h;
const $ = id => document.getElementById(id);
$("h").textContent = t.h; $("p").textContent = t.p; $("go").textContent = t.go; $("n").textContent = t.n;

function extract(text) {
  const at = text.search(/"cards"\s*:/);
  const from = at < 0 ? -1 : text.lastIndexOf("{", at);
  if (from < 0) return null;
  let depth = 0, str = false;
  for (let i = from; i < text.length; i++) {
    const c = text[i];
    if (str) { if (c === "\\") i++; else if (c === '"') str = false; continue; }
    if (c === '"') str = true;
    else if (c === "{") depth++;
    else if (c === "}" && --depth === 0) {
      const raw = text.slice(from, i + 1);
      for (const s of [raw, raw.replace(/,(\s*[}\]])/g, "$1")]) {
        try { return JSON.parse(s); } catch (e) { continue; }
      }
      return null;
    }
  }
  return null;
}

function show(text) {
  const report = extract(text) || window.AIAR.parse(text);
  try { if (report) { window.AIAR.render(report); return true; } } catch (e) { return false; }
  return false;
}

$("go").onclick = () => { if (!show($("src").value)) $("err").textContent = t.err; };
if (location.hash.length > 1) {
  let data = "";
  const raw = location.hash.slice(1).replace(/%(?![0-9a-f]{2})/gi, "%25");
  try { data = decodeURIComponent(raw); } catch (e) { data = location.hash.slice(1); }
  if (!data.includes("{")) data = data.replace(/_/g, " ").replace(/[;；]\s*(?=[^|｜;；]{1,12}[|｜])/g, "\n");
  if (!show(data)) { $("src").value = data; $("err").textContent = t.err; }
}
})();
