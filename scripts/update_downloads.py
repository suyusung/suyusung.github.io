#!/usr/bin/env python3
"""Keep stats.json as a precise daily log of cumulative CRAN downloads.

The public page shows live cranlogs badges; this log preserves exact totals
(rounded away by the badges) in case the badge endpoints die — one already
has on r-pkg.org. Fetches per-day counts (last 30 days) from cranlogs and
merges every day later than `counted_through` into the stored totals.
Idempotent: re-running with the same data changes nothing. Exits 0 with no
changes on API trouble.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS = ROOT / "stats.json"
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
    changed = [p for p in stats["totals"] if stats["totals"][p] != before.get(p)]
    print(f"updated totals: {', '.join(changed) or 'none'}; through {max_day}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
