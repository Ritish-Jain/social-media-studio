#!/usr/bin/env python3
"""Turn tracker.csv into an honest growth report.
Usage: python3 review_numbers.py tracker.csv [--min-age-hours 24]
Uses live posts with a views number. Posts younger than the minimum age at "read_at" are left out.
"""
import argparse, csv, datetime as D, statistics as S, sys
from collections import defaultdict
from pathlib import Path

def num(r, k):
    try: return float((r.get(k) or "").replace(",", "").replace("%", "").strip())
    except ValueError: return None

def rank(x):
    o = sorted(range(len(x)), key=x.__getitem__); r = [0.0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
        for q in range(i, j + 1): r[o[q]] = (i + j) / 2
        i = j + 1
    return r

def corr(a, b):
    a, b = rank(a), rank(b); ma, mb = S.mean(a), S.mean(b)
    n = sum((x - ma) * (y - mb) for x, y in zip(a, b)); d = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return n / d if d else None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tracker"); ap.add_argument("--min-age-hours", type=float, default=24); o = ap.parse_args()
    f = Path(o.tracker)
    if f.is_dir(): f = f / "tracker.csv"
    if not f.is_file(): sys.exit(f"File not found: {f}")
    by = defaultdict(list); young = nodate = 0
    for r in csv.DictReader(f.open(encoding="utf-8-sig", newline="")):
        if (r.get("status") or "").strip().lower() != "live" or num(r, "views") is None: continue
        try:
            at = D.datetime.fromisoformat(f"{r['date'].strip()} {r['time'].strip().zfill(5)}"); rd = D.datetime.fromisoformat(r["read_at"].strip()).replace(tzinfo=None)
        except (ValueError, KeyError, AttributeError): nodate += 1; continue
        if (rd - at).total_seconds() / 3600 < o.min_age_hours: young += 1; continue
        r["_h"] = f"{at.hour:02d}:00"; by[r["platform"].strip().lower()].append(r)
    print(f"Left out: {young} too young, {nodate} without a clear date or read_at.")
    if not by: print("No posts old enough to judge yet."); return
    for pl, R in sorted(by.items()):
        V = [num(r, "views") for r in R]; med = S.median(V); tot = sum(V)
        print(f"\n## {pl}: {len(R)} posts, {tot:,.0f} views, middle post {med:,.0f}, best {max(V):,.0f} ({max(V) / tot:.0%} of all views)" if tot else f"\n## {pl}: {len(R)} posts, no views")
        if not tot: continue
        def rate(top, base, per):
            p = [(sum(num(r, t) or 0 for t in top), num(r, base)) for r in R if num(r, base) and any(num(r, t) is not None for t in top)]
            return (sum(a for a, _ in p) / sum(b for _, b in p) * per, len(p)) if p else None
        for name, x in (("Saves + shares per 100 views", rate(["saves", "shares"], "views", 100)), ("Follows per 1,000 viewers", rate(["follows"], "viewers", 1000))):
            print(f"- {name}: {x[0]:.2f} (from {x[1]} posts)" if x else f"- {name}: not enough data")
        for k, name in (("watch_pct", "Middle % watched"), ("stayed_pct", "Middle % who stayed")):
            x = [num(r, k) for r in R if num(r, k) is not None]
            if x: print(f"- {name}: {S.median(x):.0f}% (from {len(x)} posts)")
        if len(R) >= 15:
            print("- Goes together with views (-1 to 1, a pattern and not proof):", end=" "); out = []
            for k, name in (("watch_pct", "% watched"), ("_ss", "saves+shares rate"), ("_lk", "like rate")):
                p = []
                for r in R:
                    v = num(r, "views")
                    if k == "watch_pct": y = num(r, k)
                    elif not v: y = None
                    elif k == "_ss": y = None if num(r, "saves") is None and num(r, "shares") is None else ((num(r, "saves") or 0) + (num(r, "shares") or 0)) / v
                    else: y = None if num(r, "likes") is None else num(r, "likes") / v
                    if y is not None: p.append((v, y))
                c = corr(*zip(*p)) if len(p) >= 15 else None
                if c is not None: out.append(f"{name} {c:+.2f}")
            print(", ".join(out) or "not enough data")
        for k, name in (("topic", "Topic"), ("format", "Format"), ("_h", "Hour")):
            g = defaultdict(list)
            for r in R: g[(r.get(k) or "not set").strip() or "not set"].append(r)
            if len(g) < 2: continue
            print(f"\n| {name} | Posts | Middle views | Best | Middle % stayed | Saves+shares per 100 | Trust |\n|---|---|---|---|---|---|---|")
            for key, rs in sorted(g.items(), key=lambda x: -S.median(num(r, "views") for r in x[1])):
                v = [num(r, "views") for r in rs]; known = [r for r in rs if (num(r, "saves") is not None or num(r, "shares") is not None) and num(r, "views")]
                ss = f"{sum((num(r, 'saves') or 0) + (num(r, 'shares') or 0) for r in known) / sum(num(r, 'views') for r in known) * 100:.1f}" if known else "-"
                sp = [num(r, "stayed_pct") for r in rs if num(r, "stayed_pct") is not None]; sp = f"{S.median(sp):.0f}%" if sp else "-"
                print(f"| {key} | {len(rs)} | {S.median(v):,.0f} | {max(v):,.0f} | {sp} | {ss} | {'hint only' if len(rs) < 5 else 'some' if len(rs) < 15 else 'fair'} |")
        hits = [r for r in R if num(r, "views") >= max(3 * med, 1)]
        print("\nBreakouts (3 times the middle post or more):", "; ".join(f"{r.get('title') or r['id']} ({num(r, 'views'):,.0f})" for r in sorted(hits, key=lambda r: -num(r, "views"))[:8]) or "none")

if __name__ == "__main__":
    main()
