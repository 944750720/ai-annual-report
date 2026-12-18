"""Render share images with a locally installed Chromium-family browser, fully offline."""

from __future__ import annotations

import base64
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
]
WHICH = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"]

NAMES = {
    "zh": {"summary": "总结卡.png", "long": "长图.jpg", "grid": "九宫格", "share": "分享用", "private": "仅自己看"},
    "ja": {"summary": "サマリー.png", "long": "縦長.jpg", "grid": "グリッド", "share": "シェア用", "private": "自分用"},
    "en": {"summary": "summary.png", "long": "long.jpg", "grid": "grid", "share": "share", "private": "private"},
}

GRID = ["cover", "tokens", "harness", "model", "cost", "task", "night", "persona", "summary"]


def find_browser() -> str | None:
    """Return the path of a headless-capable Chromium browser, or None."""
    for p in BROWSERS:
        if Path(p).is_file():
            return p
    for name in WHICH:
        found = shutil.which(name)
        if found:
            return found
    return None


def _run(browser: str, profile: str, url: str, extra: list[str], budget: int = 8000, timeout: int = 90) -> str:
    args = [
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
        "--no-default-browser-check", "--disable-background-networking", "--disable-component-update",
        "--disable-sync", "--disable-extensions", "--disable-default-apps", "--disable-domain-reliability",
        "--disable-client-side-phishing-detection", "--no-pings", "--force-device-scale-factor=1",
        f"--user-data-dir={profile}", "--allow-file-access-from-files", f"--virtual-time-budget={budget}",
        *extra, url,
    ]
    out = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    return out.stdout


def render_pngs(html: Path, out_dir: Path, lang: str = "zh", grid: bool = True) -> list[Path]:
    """Render the summary card, the long image and the 3x3 grid cards next to each other.

    Returns the written PNG paths; an empty list when no browser is available.
    """
    browser = find_browser()
    if not browser:
        return []
    url = html.resolve().as_uri()
    written: list[Path] = []
    profile = tempfile.mkdtemp(prefix="ai-annual-report-chrome-")
    try:
        n = NAMES.get(lang, NAMES["en"])
        jobs = [("summary", out_dir / n["summary"]), ("long", out_dir / n["long"])]
        if grid:
            jobs += [(f"card-{cid}", out_dir / n["grid"] / f"{i + 1:02d}.png") for i, cid in enumerate(GRID)]
        for key, dest in jobs:
            for budget in (8000, 15000, 30000):
                dom = _run(browser, profile, f"{url}#render-{key}", ["--window-size=1080,1920", "--dump-dom"], budget)
                m = re.search(r'<textarea id="png"[^>]*>data:image/(?:png|jpeg);base64,([A-Za-z0-9+/=]+)</textarea>', dom)
                if m:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(base64.b64decode(m.group(1)))
                    written.append(dest)
                    break
                if "<title>missing</title>" in dom:
                    break
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    return written
