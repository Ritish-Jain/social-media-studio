#!/usr/bin/env python3
"""Find problems in tracker.csv before they cost a posting slot.
Usage: python3 check_schedule.py tracker.csv [--per-day 5] [--today YYYY-MM-DD]
One row in the tracker = one video on one platform. Looks only at rows that are scheduled or live.
"""
import argparse, csv, datetime as D, re, sys
from collections import defaultdict
from pathlib import Path
from next_step import clock

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tracker"); ap.add_argument("--per-day", type=int, default=5); ap.add_argument("--today")
    o = ap.parse_args(); f = Path(o.tracker)
    if f.is_dir(): f = f / "tracker.csv"
    if not f.is_file(): sys.exit(f"File not found: {f}")
    rows = list(csv.DictReader(f.open(encoding="utf-8-sig", newline=""))); ch = f.parent / "channel.md"
    today = D.date.fromisoformat(o.today) if o.today else clock(ch.read_text(encoding="utf-8") if ch.is_file() else "").date()
    need = {"id", "platform", "date", "time", "status"}
    if rows and need - set(rows[0]): sys.exit(f"Missing columns: {sorted(need - set(rows[0]))}")
    bad = []; slots = defaultdict(list); day = defaultdict(int); vid = defaultdict(dict); ahead = defaultdict(set)
    G = lambda r, k: (r.get(k) or "").strip()
    for n, r in enumerate(rows, 2):
        st, pl, who = G(r, "status").lower(), G(r, "platform").lower(), f"{G(r, 'id')} on {G(r, 'platform')}"
        if st not in ("scheduled", "live"): continue
        try: when = D.datetime.fromisoformat(f"{G(r, 'date')} {G(r, 'time').zfill(5)}")
        except ValueError: bad.append(f"row {n}: {who} has no clear date and time"); continue
        slots[pl, when].append(G(r, "id")); day[pl, when.date()] += 1; vid[G(r, "id")][pl] = when
        if st == "scheduled" and when.date() >= today: ahead[pl].add(when.date())
        if st == "scheduled" and when.date() < today: bad.append(f"{who}: date has passed but status is still scheduled. Check the platform")
        if st == "scheduled":
            c = G(r, "caption_file"); p = f.parent / c if c else None
            if not c or not p.is_file(): bad.append(f"{who}: caption file is missing")
            else:
                t = p.read_text(encoding="utf-8", errors="replace").strip()
                if not t: bad.append(f"{who}: caption file is empty")
                elif pl in ("instagram", "facebook") and re.search(r"https?://|www\.", t): bad.append(f"{who}: website link in the caption. Write 'link in profile'")
        if st == "live" and G(r, "realistic_ai").lower() == "yes" and G(r, "ai_label").lower() != "yes": bad.append(f"{who}: live, realistic AI, and no AI label recorded")
    for (pl, w), ids in sorted(slots.items()):
        if len(ids) > 1: bad.append(f"{pl} {w:%d %b %H:%M}: two posts in one slot ({', '.join(ids)})")
    for (pl, d), n in sorted(day.items()):
        if n > o.per_day and d >= today: bad.append(f"{pl} {d:%d %b}: {n} posts, more than {o.per_day}")
    for i, pls in vid.items():
        if len(set(pls.values())) > 1: bad.append(f"{i}: different times, " + ", ".join(f"{p} {t:%d %b %H:%M}" for p, t in sorted(pls.items())))
    for pl, ds in sorted(ahead.items()):
        last = max(ds); miss = [today + D.timedelta(x) for x in range((last - today).days + 1) if today + D.timedelta(x) not in ds and not day[pl, today + D.timedelta(x)]]
        print(f"{pl}: planned until {last:%d %b}" + (f", empty days: {', '.join(f'{m:%d %b}' for m in miss)}" if miss else ""))
    if not ahead: bad.insert(0, "nothing is scheduled from today on")
    print(f"\n{len(bad)} problem(s)"); [print(" -", b) for b in bad]
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
