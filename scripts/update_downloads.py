#!/usr/bin/env python3
"""Update cumulative CRAN download totals in stats.json and packages.html.

Fetches per-day counts (last 30 days) from cranlogs and merges every day
later than `counted_through` into the stored totals. Idempotent: re-running
with the same data changes nothing. Exits 0 with no changes on API trouble.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS = ROOT / "stats.json"
PAGE = ROOT / "packages.html"
API = "https://cranlogs.r-pkg.org/downloads/daily/last-month/{pkgs}"


def fetch(packages):
    url = API.format(pkgs=",".join(packages))
    req = urllib.request.Request(url, headers={"User-Agent": "suyusung.com-stats/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if isinstance(data, dict) and "error" in data:
        raise RuntimeError(f"cranlogs error: {data}")
    return data


def main():
    stats = json.loads(STATS.read_text())
    before = {k: v for k, v in stats["totals"].items()}
    through = stats["counted_through"]

    try:
        data = fetch(stats["packages"])
    except Exception as e:  # transient API failure: keep old numbers
        print(f"warning: cranlogs fetch failed ({e}); leaving page unchanged")
        return 0

    max_day = through
    for entry in data:
        pkg = entry["package"]
        for day in entry["downloads"]:
            if day["day"] > through:
                stats["totals"][pkg] = stats["totals"].get(pkg, 0) + day["downloads"]
                max_day = max(max_day, day["day"])
    stats["counted_through"] = max_day

    if stats["totals"] == before and max_day == through:
        print("no new days; nothing to update")
        return 0

    STATS.write_text(json.dumps(stats, indent=2) + "\n")

    html = PAGE.read_text()
    for pkg, total in stats["totals"].items():
        pattern = rf'(<span class="num" id="dl-{re.escape(pkg)}">)[\d,]+(</span>)'
        html, n = re.subn(pattern, rf"\g<1>{total:,}\g<2>", html)
        if n != 1:
            print(f"error: expected 1 match for dl-{pkg}, got {n}", file=sys.stderr)
            return 1
    html, n = re.subn(
        r'(<span id="stats-through">)[^<]*(</span>)',
        rf"\g<1>{max_day}\g<2>",
        html,
    )
    if n != 1:
        print(f"error: stats-through matches: {n}", file=sys.stderr)
        return 1
    PAGE.write_text(html)
    changed = [p for p in stats["totals"] if stats["totals"][p] != before.get(p)]
    print(f"updated totals: {', '.join(changed) or 'none'}; through {max_day}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
