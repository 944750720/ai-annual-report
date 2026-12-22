"""Inline the report payload into the single-file offline HTML template."""

from __future__ import annotations

import json
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "template.html"
CARDS = Path(__file__).resolve().parent / "cards.js"


def strip_sensitive(report: dict) -> dict:
    """Drop every free-form label that might name a project, company or person."""
    r = dict(report)
    r["keywords"] = [k for k in report.get("keywords", []) if k.get("generic")]
    r["projects"] = []
    if r.get("latest_night"):
        r["latest_night"] = {k: v for k, v in r["latest_night"].items() if k != "title"}
    r["task_examples"] = [{k: v for k, v in x.items() if k != "raw"} for x in report.get("task_examples", [])]
    r["strict"] = True
    return r


def render_html(report: dict, out: Path) -> Path:
    """Write the self-contained report page and return its path."""
    payload = json.dumps(report, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/").replace("<!--", "<\\!--")
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__CARDS__*/", CARDS.read_text(encoding="utf-8"))
    html = html.replace("/*__REPORT__*/null", payload)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out
