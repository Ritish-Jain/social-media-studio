#!/usr/bin/env python3
"""Decide whether an idea rests on videos that are trending now. next_step.py asks this before a script may be written.
  python3 trends.py "<channel folder>"         which videos in trends.csv count, which do not and why, and the reasons they share
  python3 trends.py "<channel folder>" c001    the same for one idea: does its research.md hold?

trends.csv in the channel folder has one row per video that was looked at, also those that failed:
link, channel, platform, title, posted (YYYY-MM-DD), read_on (YYYY-MM-DD), views, usual_views, length_s, first_picture, first_words, reason, why, difference
reason = a short tag, written the same way for every video that shares it. why = one sentence on what made people watch.
difference = what this video has that the same channel's ordinary videos have not. If the flops do the same, it is not the reason.
For a reel only reels and Shorts count (up to 180 seconds), for the format "long" any length.
"""
import csv, datetime as D, json, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

COLUMNS = ["link", "channel", "platform", "title", "posted", "read_on", "views", "usual_views", "length_s", "first_picture", "first_words", "reason", "why", "difference"]
MAX_AGE, MAX_READ, MIN_TIMES, MIN_VIEWS, MIN_CHANNELS, REEL = 30, 7, 5, 10_000, 3, 180
FREE = {"story", "carousel", "picture", "series"}            # these do not start from a trend

def num(x):
    try: return float((x or "").replace(",", "").strip())
    except ValueError: return 0.0

def day(x):
    try: return D.date.fromisoformat((x or "").strip()[:10])
    except ValueError: return None

def key(link):
    """The video itself, however the link is written."""
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:shorts/|watch\?(?:[^\s)]*&)?v=|embed/))([\w-]{11})", link or "")
    if m: return "yt:" + m[1]
    m = re.search(r"instagram\.com/(?:[\w.]+/)?(?:reels?|p)/([\w-]+)", link or "")
    if m: return "ig:" + m[1]
    m = re.search(r"facebook\.com/(?:reel/|watch/?\?v=|[\w.]+/videos/)(\d+)", link or "")
    return "fb:" + m[1] if m else None

def fault(r, today, long=False):
    """Why this video does not count, or nothing."""
    p, seen, v, u = day(r.get("posted")), day(r.get("read_on")), num(r.get("views")), num(r.get("usual_views"))
    if not key(r.get("link")): return "no link to one video"
    if not p or not seen: return "no clear date"
    if p > today or seen > today: return "date in the future"
    if (seen - p).days > MAX_AGE: return f"{(seen - p).days} days old, more than {MAX_AGE}"
    if (today - seen).days > MAX_READ: return f"numbers were read {(today - seen).days} days ago, read them again"
    if not v or not u: return "views or the channel's usual views are missing"
    if v < MIN_VIEWS: return f"only {v:,.0f} views"
    if v < MIN_TIMES * u: return f"{v / u:.1f} times the usual, less than {MIN_TIMES}"
    if not long and "/shorts/" not in r["link"] and "/reel" not in r["link"] and not 0 < num(r.get("length_s")) <= REEL: return "a long video, or its length is missing: a reel is proven by reels"
    if (r.get("first_picture") or "").strip().lower() in ("", "not seen"): return "nobody looked at its first picture or cover"
    if not (r.get("reason") or "").strip() or not (r.get("why") or "").strip(): return "no reason written"
    if (r.get("difference") or "").strip().lower()[:3] in ("", "not", "unk"): return "not compared with the channel's ordinary videos"

def load(root):
    f = Path(root) / "trends.csv"
    if not f.is_file(): return []
    with f.open(encoding="utf-8-sig", newline="") as fh: return [r for r in csv.DictReader(fh) if (r.get("link") or "").strip()]

def good(root, today, long=False):
    out = {}
    for r in load(root):
        if fault(r, today, long): out.pop(key(r["link"]), None)      # the newest row about a video wins
        else: out[key(r["link"])] = r
    return list(out.values())

def reasons(root, vid, today, long=False):
    """The reasons behind the trending videos that research.md links: {reason: channels}. None without the file."""
    f = Path(root) / "6-working-files" / vid / "research.md"
    if not f.is_file(): return None
    text = f.read_text(encoding="utf-8", errors="replace"); named = {key(x) for x in re.findall(r"https?://[^\s)>\]|]+", text)}
    by = {}
    for r in good(root, today, long):
        if key(r["link"]) in named: by.setdefault(r["reason"].strip().lower(), set()).add((r.get("channel") or "").strip().lower())
    return by

def problem(root, vid, today, long=False):
    """What is missing before this idea may become a script, or nothing."""
    by = reasons(root, vid, today, long)
    if by is None: return f"6-working-files/{vid}/research.md is missing"
    n = len(set().union(*by.values())) if by else 0
    if n < MIN_CHANNELS: return f"research.md must link videos that are trending now from {MIN_CHANNELS} channels (rows in trends.csv that count; now {n})"

def strength(root, vid, today, long=False):
    """Is the reason itself proven (3 channels share it), or still a guess?"""
    by = reasons(root, vid, today, long) or {}; best = max(by, key=lambda k: len(by[k]), default="")
    return (best, len(by[best]) >= MIN_CHANNELS) if best else ("", False)

def exists(link):
    """Ask YouTube's public oEmbed service whether the video is real. None = could not ask."""
    if not (key(link) or "").startswith("yt:"): return None
    url = "https://www.youtube.com/oembed?" + urllib.parse.urlencode({"format": "json", "url": "https://www.youtube.com/watch?v=" + key(link)[3:]})
    try:
        with urllib.request.urlopen(url, timeout=10) as r: return json.load(r).get("author_name") or ""
    except urllib.error.HTTPError as e: return False if e.code in (400, 404) else None
    except (OSError, ValueError): return None

def main():
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    from next_step import clock
    root = Path(sys.argv[1]).expanduser(); c = root / "channel.md"; today = clock(c.read_text(encoding="utf-8") if c.is_file() else "").date()
    if len(sys.argv) == 3:
        t = root / "tracker.csv"; rows = list(csv.DictReader(t.open(encoding="utf-8-sig", newline=""))) if t.is_file() else []
        lg = any(r.get("id") == sys.argv[2] and (r.get("format") or "").lower() == "long" for r in rows); p = problem(root, sys.argv[2], today, lg); why, sure = strength(root, sys.argv[2], today, lg)
        print(f"NOT PROVEN: {p}" if p else f"PROVEN: {sys.argv[2]} rests on videos that are trending now, and {MIN_CHANNELS} channels share the reason '{why}'" if sure
              else f"TRENDING: {sys.argv[2]} rests on videos that are trending now, but why they work is a GUESS: no reason is shared by {MIN_CHANNELS} channels. Say so in research.md and script.md"); sys.exit(1 if p else 0)
    rows = load(root); by = {}
    if not rows: sys.exit("trends.csv is empty")
    for r in rows:
        f = fault(r, today); real = None if f else exists(r["link"])
        if real is False: f = "YouTube does not know this video"
        print(f"{'NO ' if f else 'YES'} {r.get('channel')}: {r.get('title')}" + (f"  ({f})" if f else f"  {num(r['views']):,.0f} views, {num(r['views']) / num(r['usual_views']):.0f} times the usual, {(today - day(r['posted'])).days} days old"))
        if real and real.strip().lower() != (r.get("channel") or "").strip().lower(): print(f"    check the channel: YouTube calls it {real}")
        if not f: by.setdefault(r["reason"].strip().lower(), set()).add(r["channel"].strip().lower())
    for k, v in sorted(by.items(), key=lambda x: -len(x[1])): print(f"REASON {k}: {len(v)} channel(s), " + ("proven" if len(v) >= MIN_CHANNELS else "a guess"))

if __name__ == "__main__":
    main()
