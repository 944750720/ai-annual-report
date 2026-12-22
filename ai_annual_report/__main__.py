"""Command line entry: python3 -m ai_annual_report."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from ._pyfind import ensure as _ensure_python

if __name__ == "__main__":
    _ensure_python(["-m", "ai_annual_report"] + sys.argv[1:])

from .adapters import load_adapters
from .runner import block_network as _block_network, run_adapter as _run_adapter
from .render import render_html, strip_sensitive
from .demo import demo_sessions
from .export import NAMES, render_pngs
from .icons import icons_for
from .stats import build_report


def _system_lang() -> str:
    """Pick zh, ja or en from the macOS preferred languages, then from the LANG variable."""
    prefs = []
    try:
        import plistlib
        data = plistlib.loads((Path.home() / "Library" / "Preferences" / ".GlobalPreferences.plist").read_bytes())
        prefs = [str(x) for x in data.get("AppleLanguages", [])]
    except Exception:
        prefs = []
    prefs.append(os.environ.get("LC_ALL") or os.environ.get("LANG") or "")
    for p in prefs:
        low = p.lower()
        if low.startswith("zh"):
            return "zh"
        if low.startswith("ja"):
            return "ja"
        if low.startswith("en"):
            return "en"
    return "en"


def _scan(args, adapters, labels):
    say = (lambda *a, **k: None) if args.brief else print
    say(f"AI Annual Report {args.year} · 本地只读扫描，网络已禁用，只取时间、模型、用量和标题\n")
    sessions = []
    detected = []
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4), initializer=_block_network) as pool:
        futures = {pool.submit(_run_adapter, a.NAME): a.NAME for a in adapters}
        results = {}
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                results[name] = fut.result()
            except Exception as e:
                results[name] = ("error", [], f"{type(e).__name__}", 0.0)
    for a in adapters:
        status, got, err, dt = results[a.NAME]
        label = labels[a.NAME]
        if status == "absent":
            say(f"  ·  {label:<22} 未检测到本地记录，跳过")
            continue
        if status == "error" and not got:
            print(f"  !  {label:<22} 读取失败：{err}"[:120])
            continue
        in_year = sum(1 for s in got if any(e.ts.year == args.year for e in s.events))
        if in_year:
            detected.append(a.NAME)
        sessions.extend(got)
        warn = f"  （部分读取中断：{err}）"[:60] if err else ""
        if err:
            print(f"  !  {label} 部分读取中断：{err}"[:120])
        say(f"  ✓  {label:<22} {len(got):>6} 个会话（{args.year} 年 {in_year} 个）  {dt:.1f}s{warn}")
    say(f"\n扫描用时 {time.time() - t0:.1f}s")
    args._scan_secs = time.time() - t0

    return sessions, detected


def main(argv: list[str] | None = None) -> int:
    """Collect every installed harness, aggregate one year and write the HTML report."""
    ap = argparse.ArgumentParser(prog="python3 -m ai_annual_report", description="本地生成 AI 年度报告（不联网，只读）")
    ap.add_argument("--year", type=int, default=datetime.now().year, help="统计年份，默认今年")
    ap.add_argument("--out", type=Path, default=None, help="输出 HTML 路径（不带 --share 时），默认 ~/AI-Annual-Report/<年份>/ai-annual-report-<年份>.html")
    ap.add_argument("--only", default="", help="只跑指定 harness，逗号分隔，如 claude-code,codex")
    ap.add_argument("--skip", default="", help="跳过指定 harness，逗号分隔")
    ap.add_argument("--strict", action="store_true", help="严格脱敏：HTML 里完全不写入项目名和非通用关键词")
    ap.add_argument("--json", type=Path, default=None, help="同时导出汇总 JSON（只含汇总指标）")
    ap.add_argument("--include-cloud", action="store_true", help="把云端同步回本机的全部历史（如 Grok Bot）都算进来；默认只算本机开始有记录之后的部分")
    ap.add_argument("--no-icons", action="store_true", help="不在页面里放 AI 软件的图标")
    ap.add_argument("--share", action="store_true", help="生成可直接分享的一整套素材：严格脱敏 HTML、总结卡、长图、九宫格 PNG")
    ap.add_argument("--out-dir", type=Path, default=None, help="输出目录，默认 ~/AI-Annual-Report/<年份>（示例数据为 ~/AI-Annual-Report/demo）")
    ap.add_argument("--demo", action="store_true", help="用内置示例数据生成（不读本机任何记录），用于预览和截图")
    ap.add_argument("--lang", choices=["auto", "zh", "ja", "en"], default="auto", help="页面和分享图的语言：zh 中文、ja 日本語、en English；默认跟随系统语言")
    ap.add_argument("--open", action="store_true", help="生成后用系统文件管理器打开输出目录")
    ap.add_argument("--brief", action="store_true", help="精简输出：只打印几行结果摘要，适合 agent 调用")
    ap.add_argument("--list", action="store_true", help="只列出支持的 harness 和检测结果")
    ap.add_argument("--print-prompt", action="store_true", help="只打印给 AI 写文案用的提示（只含汇总数字）然后退出，供 agent 自己写文案")
    ap.add_argument("--copy", type=Path, default=None, help="使用 agent 按 --print-prompt 写好的文案 JSON 文件")
    ap.add_argument("--copy-by", default="AI", help="配合 --copy：页面上署名的写文案的 AI")
    ap.add_argument("--ai", default=None, choices=["claude", "codex", "gemini"], help="让本机已登录的 AI 命令行按汇总数字写文案（会把汇总数字发给该 AI）；默认不联网，用内置文案")
    args = ap.parse_args(argv)

    _block_network()
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}
    adapters = [a for a in load_adapters() if (not only or a.NAME in only) and a.NAME not in skip]
    labels = {a.NAME: getattr(a, "LABEL", a.NAME) for a in load_adapters()}

    if args.list:
        for a in adapters:
            try:
                ok = a.detect()
            except Exception:
                ok = False
            print(f"{'✓' if ok else '·'} {a.NAME:<18} {getattr(a, 'LABEL', '')}  {', '.join(getattr(a, 'PATHS', []))}")
        return 0

    if args.demo:
        if not args.brief:
            print(f"AI Annual Report {args.year} · 示例数据模式，不读取本机任何记录\n")
        sessions = demo_sessions(args.year, lang=_system_lang() if args.lang == "auto" else args.lang)
        detected = sorted({s.harness for s in sessions})
    else:
        sessions, detected = _scan(args, adapters, labels)

    report = build_report(sessions, args.year, labels, detected, include_cloud=args.include_cloud)
    sc = report["scope"]
    say = (lambda *a, **k: None) if args.brief else print
    if sc["cloud_trimmed_days"]:
        say(f"本机口径：从 {sc['local_start']} 起统计，{'、'.join(sc['cloud_harnesses'])} 云端同步的更早 {sc['cloud_trimmed_days']} 天历史未计入（加 --include-cloud 可计入）")
    report["lang"] = _system_lang() if args.lang == "auto" else args.lang
    if args.print_prompt:
        from .writer import next_steps, prompt_for
        print(prompt_for(report) + next_steps(sys.argv[1:] if argv is None else argv))
        return 0
    if args.copy:
        from .writer import load_copy
        by = load_copy(report, args.copy.read_text(encoding="utf-8"), args.copy_by)
        say(f"文案由 {by} 撰写" if by else "文案 JSON 无法解析，改用内置文案")
    elif args.ai:
        from .writer import write_copy
        say(f"正在让本机 {args.ai} 根据汇总数字写文案（只发送统计数字，不含标题和对话）……")
        by = write_copy(report, args.ai)
        say(f"文案由 {by} 撰写" if by else "没有可用的 AI 命令行或调用失败，改用内置文案")
    report["icons"] = {} if args.no_icons else icons_for([h["id"] for h in report["harnesses"]])
    out_dir = args.out_dir or (Path.home() / "AI-Annual-Report" / ("demo" if args.demo else str(args.year)))
    t = report["totals"]
    say(f"\n{args.year} 年：{t['sessions']} 个会话 · {t['user_messages']} 条提问 · {t['tokens']:,} token · 估算 ${t['cost_usd']:,}")
    say(f"年度人格：{report['persona']['title']}\n")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({k: v for k, v in report.items() if k != "icons"}, ensure_ascii=False, indent=2), encoding="utf-8")
    pngs = []
    out = None
    if args.share:
        nm = NAMES.get(report["lang"], NAMES["en"])
        private = render_html(report, out_dir / f"{nm['private']}-ai-annual-report-{args.year}.html")
        public = render_html(strip_sensitive(report), out_dir / f"{nm['share']}-ai-annual-report-{args.year}.html")
        say(f"仅自己看（含原始标题，可切换脱敏）：{private.resolve()}")
        say(f"分享用（严格脱敏，可直接发给别人）：{public.resolve()}")
        say("正在用本机浏览器离线渲染分享图……")
        from .export import find_browser
        pngs = render_pngs(public, out_dir, report["lang"])
        if pngs:
            say(f"分享图 {len(pngs)} 张：{out_dir.resolve()}")
            for p in pngs:
                say(f"  {p.relative_to(out_dir)}")
        elif find_browser():
            print("浏览器渲染没有成功，跳过 PNG。打开「分享用」HTML，点右下角「导出分享图」也能保存图片。")
        else:
            print("没找到 Chrome / Edge / Chromium，跳过 PNG。打开「分享用」HTML，点右下角「导出分享图」也能保存图片。")
    else:
        if args.strict:
            report = strip_sensitive(report)
        out = args.out or out_dir / f"ai-annual-report-{args.year}.html"
        render_html(report, out)
        say(f"已生成：{out.resolve()}")
    if args.open:
        import subprocess
        target = str((out_dir if args.share else out.parent).resolve())
        opener = "open" if sys.platform == "darwin" else ("explorer" if os.name == "nt" else "xdg-open")
        try:
            subprocess.Popen([opener, target], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass
    if args.brief:
        top_h = report["harnesses"][0]["name"] if report["harnesses"] else "—"
        top_m = report["models"][0]["name"] if report["models"] else "—"
        night = report.get("latest_night") or {}
        print(f"AI Annual Report {args.year}{'（示例数据）' if args.demo else ''}：读到 {len(report['detected'])} 个 AI 软件")
        print(f"文案：{report.get('ai_by') or '内置模板（离线）'}")
        print(f"年度人格：{report['persona']['i18n'][report['lang']]['title']}；年度 AI：{top_h}；本命模型：{top_m}")
        print(f"会话 {t['sessions']} · 提问 {t['user_messages']} · token {t['tokens']:,} · 按 API 价估算 ${t['cost_usd']:,} · 活跃 {t['active_days']} 天 · 最晚 {night.get('time', '—')}")
        if args.share:
            imgs = f"{nm['summary']}、{nm['grid']}/01-09.png、{nm['long']}" if pngs else "（未生成 PNG：没有可用的 Chrome/Edge/Chromium，可在 HTML 里点「导出分享图」）"
            print(f"输出目录：{out_dir.resolve()}")
            print(f"  分享图：{imgs}")
            print(f"  {nm['share']}-ai-annual-report-{args.year}.html（严格脱敏，可外发）；{nm['private']}-ai-annual-report-{args.year}.html（勿外发）")
        else:
            print(f"输出：{out.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
