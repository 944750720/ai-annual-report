"""Pull the app icon of each harness from locally installed macOS app bundles, offline and read-only."""

from __future__ import annotations

import base64
import plistlib
import struct
from pathlib import Path

APP_DIRS = [Path("/Applications"), Path.home() / "Applications"]

APPS: dict[str, list[str]] = {
    "claude-code": ["Claude"],
    "claude-desktop": ["Claude"],
    "openclaude": ["Claude"],
    "codex": ["Codex", "ChatGPT"],
    "chatgpt-desktop": ["ChatGPT"],
    "cursor": ["Cursor"],
    "antigravity": ["Antigravity"],
    "gemini-cli": ["Gemini", "Antigravity"],
    "grok": ["Grok Bot", "Grok", "Grok Build"],
    "orca": ["Orca"],
    "windsurf": ["Windsurf"],
    "kiro": ["Kiro"],
    "trae": ["Trae", "Trae CN"],
    "qoder": ["Qoder"],
    "zed": ["Zed"],
    "codebuddy": ["CodeBuddy", "CodeBuddy CN"],
    "copilot-cli": ["GitHub Copilot"],
    "vscode-copilot": ["GitHub Copilot"],
    "kimi-cli": ["Kimi"],
    "deepseek": ["DeepSeek"],
    "amp": ["Amp"],
    "goose": ["Goose"],
    "factory-droid": ["Factory"],
    "augment": ["Augment"],
    "devin": ["Devin"],
    "warp": ["Warp"],
}

PREFERRED = {"big": ("ic09", "ic14", "ic10", "ic08", "ic13", "ic07"), "small": ("ic08", "ic13", "ic09", "ic14", "ic07", "ic10")}
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def _icns_pngs(path: Path) -> dict[str, bytes]:
    """Return the PNG-encoded image entries of an .icns file keyed by their OSType."""
    out: dict[str, bytes] = {}
    try:
        data = path.read_bytes()
    except OSError:
        return out
    if data[:4] != b"icns":
        return out
    pos = 8
    while pos + 8 <= len(data):
        kind = data[pos:pos + 4].decode("latin-1")
        (size,) = struct.unpack(">I", data[pos + 4:pos + 8])
        if size < 8:
            break
        body = data[pos + 8:pos + size]
        if body.startswith(PNG_SIG):
            out[kind] = body
        pos += size
    return out


def _icon_file(app: Path) -> Path | None:
    res = app / "Contents" / "Resources"
    try:
        info = plistlib.loads((app / "Contents" / "Info.plist").read_bytes())
    except (OSError, plistlib.InvalidFileException, ValueError):
        info = {}
    name = info.get("CFBundleIconFile") or ""
    if name:
        cand = res / (name if name.endswith(".icns") else name + ".icns")
        if cand.is_file():
            return cand
    for cand in ("AppIcon.icns", "icon.icns", "electron.icns"):
        if (res / cand).is_file():
            return res / cand
    return None


def find_icon(harness: str, size: str = "small") -> str | None:
    """Return a PNG data URI for the harness's installed app icon, or None."""
    for app_name in APPS.get(harness, []):
        for d in APP_DIRS:
            app = d / f"{app_name}.app"
            if not app.is_dir():
                continue
            icns = _icon_file(app)
            if icns is None:
                continue
            pngs = _icns_pngs(icns)
            for kind in PREFERRED[size]:
                if kind in pngs:
                    return "data:image/png;base64," + base64.b64encode(pngs[kind]).decode("ascii")
    return None


def icons_for(harness_ids: list[str]) -> dict[str, str]:
    """Collect icons for the given harnesses; the first one gets a larger image for the cover."""
    out: dict[str, str] = {}
    for i, h in enumerate(harness_ids):
        uri = find_icon(h, "big" if i == 0 else "small")
        if uri:
            out[h] = uri
    return out
