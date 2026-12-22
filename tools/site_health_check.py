#!/usr/bin/env python3
"""Verify the live site matches rates.json: date, JSON-LD dateModified, numbers, no stale hosts.

Read-only. Prints one line per check and exits non-zero if any check fails, so it can be
run by hand or from a cron-like step without touching the publisher's files.

    python3 tools/site_health_check.py
"""
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

SITE = "https://riyalkum.github.io/"
ROOT = Path(__file__).resolve().parent.parent


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def load_rates() -> dict:
    """Prefer the pushed rates.json: a local working copy can lag behind the live site."""
    try:
        raw = subprocess.run(
            ["git", "show", "origin/main:rates.json"],
            cwd=ROOT, capture_output=True, text=True, timeout=20, check=True,
        ).stdout
        return json.loads(raw)
    except Exception:
        return json.loads((ROOT / "rates.json").read_text(encoding="utf-8"))


def main() -> int:
    rates = load_rates()
    html = fetch(SITE)
    smap = fetch(SITE + "sitemap.xml")
    fails = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        print(("ok   " if ok else "FAIL ") + name + (" — " + detail if detail else ""))
        if not ok:
            fails.append(name)

    check("title carries today's date", rates["date"] in html, rates["date"])
    m = re.search(r'"dateModified":"([^"]+)"', html)
    check("JSON-LD dateModified matches rates.json",
          bool(m) and m.group(1) == rates.get("updated_at"), m.group(1) if m else "missing")
    for city in ("sanaa", "aden"):
        usd = rates.get(city, {}).get("usd") or {}
        for side in ("buy", "sell"):
            v = usd.get(side)
            if v is None:
                continue
            check(f"{city} usd {side} {v} on the page", f"{v:,}" in html or str(v) in html)
    check("sitemap lastmod is today", rates["date"] in smap)
    check("no stale netlify link", "netlify" not in html.lower())
    print("RESULT:", "healthy" if not fails else f"{len(fails)} failed: {', '.join(fails)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
