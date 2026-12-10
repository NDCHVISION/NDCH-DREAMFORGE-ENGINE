#!/usr/bin/env python3
# NDCH hub (hook-lab section 8). Written for the hub, no upstream code. Run with `python3 -I`.
"""Pick the outliers out of a niche before tearing anything down.

Method from an Instagram reel the owner shared (@nostro_ai, Gump "Viral Map", 2026-12-09):
most videos land in the middle of the view curve; study only the ones on the far edge,
and judge each against its own channel, not against the whole niche.

Input: a CSV with at least `channel` and `views` columns (any case; extra columns like
url, hook, platform, posted are carried through). Rows come from the platform itself:
read in the owner's browser or from the official YouTube Data API. Never from scrapers.

  python3 -I outlier_scan.py peers.csv                 # outliers -> peers.outliers.csv + summary
  python3 -I outlier_scan.py peers.csv --min-ratio 5   # stricter: 5x the channel median
  python3 -I outlier_scan.py --selftest

A row is an outlier when:
  ratio  = views / median views of that channel's other rows  >= --min-ratio (default 3)
and, if you set --min-pctile, its rank in the whole sheet is at least that percentile
(e.g. --min-pctile 90 keeps only outliers that also sit in the niche's top 10%).
Channels with fewer than --min-rows rows (default 5) get no ratio: their median means little.
"""
import csv, statistics, sys
from pathlib import Path


def _num(s):
    s = (s or "").strip().lower().replace(",", "").replace(" ", "")
    if not s:
        return None
    mult = 1
    if s[-1] in "km":
        mult = 1_000 if s[-1] == "k" else 1_000_000
        s = s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return None


def scan(rows, min_ratio=3.0, min_pctile=0.0, min_rows=5):
    rows = [dict(r) for r in rows if _num(r.get("views")) is not None]
    for r in rows:
        r["_v"] = _num(r["views"])
    allv = sorted(r["_v"] for r in rows)
    n = len(allv)
    by_ch = {}
    for r in rows:
        by_ch.setdefault((r.get("channel") or "").strip().lower(), []).append(r)
    out = []
    for ch, rs in by_ch.items():
        for r in rs:
            below = sum(1 for v in allv if v < r["_v"])
            r["pctile"] = round(100.0 * below / max(n - 1, 1), 1)
            others = [x["_v"] for x in rs if x is not r]
            if len(rs) >= min_rows and others:
                med = statistics.median(others)
                r["channel_median"] = int(med)
                r["ratio"] = round(r["_v"] / med, 2) if med > 0 else None
            else:
                r["channel_median"], r["ratio"] = None, None
            r["outlier"] = bool(r["ratio"] and r["ratio"] >= min_ratio and r["pctile"] >= min_pctile)
            out.append(r)
    out.sort(key=lambda r: (not r["outlier"], -(r["ratio"] or 0), -r["_v"]))
    return out


def _load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        return [{(k or "").strip().lower(): v for k, v in row.items()} for row in rd]


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    path = Path(argv[0])
    opt = {"--min-ratio": 3.0, "--min-pctile": 0.0, "--min-rows": 5}
    for k in opt:
        if k in argv:
            opt[k] = float(argv[argv.index(k) + 1])
    rows = _load(path)
    if not rows or "views" not in rows[0] or "channel" not in rows[0]:
        print("CSV needs `channel` and `views` columns.")
        return 2
    res = scan(rows, opt["--min-ratio"], opt["--min-pctile"], int(opt["--min-rows"]))
    hits = [r for r in res if r["outlier"]]
    keys = [k for k in res[0] if not k.startswith("_")] if res else []
    dest = path.with_suffix(".outliers.csv")
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(hits)
    no_ratio = len({(r.get("channel") or "").lower() for r in res if r["ratio"] is None})
    print(f"{len(res)} videos, {len(hits)} outliers (>= {opt['--min-ratio']}x channel median, pctile >= {opt['--min-pctile']:.0f}).")
    if no_ratio:
        print(f"{no_ratio} channel(s) had too few rows for a median; add more of their recent uploads.")
    for r in hits[:15]:
        print(f"  {r['ratio']:>6}x  {int(r['_v']):>12,}  {r.get('channel','')}  {r.get('hook') or r.get('url') or ''}"[:140])
    print(f"-> {dest}  (tear each one down with hook-lab section 5)")
    return 0


def selftest():
    rows = [{"channel": "a", "views": v} for v in ["1k", "1.2k", "900", "1,100", "1000", "50k"]]
    rows += [{"channel": "b", "views": v} for v in ["100k", "120k", "90k", "110k", "105k", "130k"]]
    rows += [{"channel": "c", "views": "2m"}]
    res = {(r["channel"], r["views"]): r for r in scan(rows)}
    assert res[("a", "50k")]["outlier"], "a 50x jump on a small channel is an outlier"
    assert not res[("b", "130k")]["outlier"], "a big channel's normal video is not"
    assert res[("c", "2m")]["ratio"] is None and not res[("c", "2m")]["outlier"], "one-row channel gets no ratio"
    strict = {(r["channel"], r["views"]): r for r in scan(rows, min_pctile=90)}
    assert not strict[("a", "50k")]["outlier"], "--min-pctile drops a small channel's spike"
    assert _num("1.5M") == 1_500_000 and _num("") is None
    print("selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
