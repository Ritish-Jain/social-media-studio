#!/usr/bin/env python3
"""Decide which agent works next, from the channel folder alone. Run it after every step.
Usage:
  python3 next_step.py "<channel folder>"                                   who works next
  python3 next_step.py "<channel folder>" --add "Title" "Topic" "Format" [date=YYYY-MM-DD]   new idea, one row per platform; prints its id
  python3 next_step.py "<channel folder>" --set c001 made [platform] [column=value ...]   save a status, then who works next
  python3 next_step.py "<channel folder>" --work trend-scout "Looking at 5 channels"      say on the dashboard what is happening right now

A status is refused while its file is missing: script needs script.md and research that trends.py accepts, made needs the
finished file in 1-coming, checked needs check.md. An idea the owner asked for is added with source=owner and needs no trend.

Status of a row in tracker.csv, in order:
idea, script, made, checked, approved, posting, scheduled, live.   Also: fix, stopped.
"""
import csv, datetime as D, json, re, sys
from pathlib import Path
import trends

KNOWN = {"idea", "script", "made", "checked", "approved", "posting", "scheduled", "live", "fix", "stopped"}
DAYS_AHEAD = 3
MAX_TRIES = 3      # the third failed check ends it: two repairs are allowed

def save(path, fields, rows):
    tmp = path.with_name("tracker.csv.part")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    tmp.replace(path)                                            # a stopped write never damages the tracker

def change(rows, fields, vid, status, rest):
    """Set the status (and other columns) of one video on all platforms, or on the one that is named."""
    if status not in KNOWN: sys.exit(f"Unknown status {status}. Use: {', '.join(sorted(KNOWN))}")
    new = dict(x.split("=", 1) for x in rest if "=" in x); only = [x.lower() for x in rest if "=" not in x]
    bad = set(new) - set(fields)
    if bad: sys.exit(f"Unknown column: {', '.join(sorted(bad))}")
    hit = [r for r in rows if r["id"].strip() == vid and (not only or (r.get("platform") or "").lower() in only)]
    if not hit: sys.exit(f"No row for {vid} {' '.join(only)}")
    for r in hit:
        if status == "fix": r["tries"] = str(int(r.get("tries") or 0) + 1)
        r.update(new); r["status"] = status

def clock(channel=""):
    """Now in the channel's own time zone, because a run in the cloud has another clock. Posting slots are written in that zone."""
    m = re.search(r"^- *Time zone:[^\n]*?\b([A-Z][A-Za-z]+/[A-Za-z_/]+)", channel, re.M)
    try:
        from zoneinfo import ZoneInfo
        if m: return D.datetime.now(ZoneInfo(m[1])).replace(tzinfo=None)
    except Exception: print(f"(time zone {m[1]} not known here, using this computer's clock)")
    return D.datetime.now()

def when(text):
    try: return D.datetime.fromisoformat((text or "").strip()).replace(tzinfo=None)
    except ValueError: return None

def slot(r):
    return when(f"{(r.get('date') or '').strip()} {(r.get('time') or '').strip().zfill(5)}")

def proof(r):
    """Does this video have to rest on current trends?"""
    return (r.get("source") or "").strip().lower() != "owner" and (r.get("format") or "").strip().lower() not in trends.FREE

def is_long(r): return (r.get("format") or "").strip().lower() == "long"

def missing(root, r, status, today):
    """What has to exist before this status is true, or nothing."""
    vid = r["id"].strip(); work = root / "6-working-files" / vid
    if status == "script":
        if not (work / "script.md").is_file(): return f"6-working-files/{vid}/script.md is missing"
        if proof(r):
            p = trends.problem(root, vid, today, is_long(r))
            if p: return p
            text = (work / "script.md").read_text(encoding="utf-8", errors="replace"); links = {trends.key(x) for x in re.findall(r"https?://[^\s)>\]|]+", text)}
            if not links & {trends.key(x["link"]) for x in trends.good(root, today, is_long(r))}: return "script.md has no 'Built on' part that links a trending video from research.md"
    if status == "made" and not any(p.suffix.lower() in (".mp4", ".mov", ".png", ".jpg", ".jpeg") for p in (root / "1-coming").glob(f"{vid} *")): return f"no finished file in 1-coming begins with '{vid} '"
    if status == "checked" and not (work / "check.md").is_file(): return f"6-working-files/{vid}/check.md is missing: the quality-checker has not reported"

def decide(rows, channel, now, unproven=(), reviewed=()):
    """Return (agent, task, ids, waiting for the owner)."""
    G = lambda r, k: (r.get(k) or "").strip().lower()
    standing = bool(re.search(r"^- *Schedule or publish: *yes\b", channel, re.I | re.M))
    free = [r for r in rows if not (when(r.get("wait_until")) and when(r.get("wait_until")) > now)]
    names = lambda rs: sorted({r["id"].strip() for r in rs})
    has = lambda s: [r for r in free if G(r, "status") == s]
    tries = lambda r: int(G(r, "tries")) if G(r, "tries").isdigit() else 0
    owner = []; first_one = not standing and not any(G(r, "status") in ("approved", "posting", "scheduled", "live") for r in rows)
    if first_one:
        # the owner has not seen anything yet: finish and show one video before making the rest
        open_ = sorted({r["id"].strip() for r in free if G(r, "status") in ("idea", "script", "made", "checked", "fix")})
        free = [r for r in free if G(r, "status") not in KNOWN or r["id"].strip() in open_[:1]]
    stuck = [r for r in has("fix") if tries(r) >= MAX_TRIES]
    if stuck and not standing: owner.append(("failed the check three times, needs a decision", names(stuck)))
    if has("checked") and not standing: owner.append(("ready, needs a yes to be posted", names(has("checked"))))
    odd = [r for r in rows if G(r, "status") not in KNOWN]
    plans = bool(re.search(r"^- *Make videos and captions: *no\b", channel, re.I | re.M)); script = has("script")
    idea = [r for r in has("idea") if r["id"].strip() not in unproven]; open_idea = [r for r in has("idea") if r["id"].strip() in unproven]
    parked = [r for r in rows if r not in free and G(r, "status") == "idea" and G(r, "note")]
    if plans:
        done = [r for r in script if r["id"].strip() in reviewed and slot(r)]
        if done: owner.append(("plan is ready and checked. Say 'make the video' to go on", names(done)))
    label = [r for r in has("live") if G(r, "realistic_ai") == "yes" and G(r, "ai_label") != "yes"]
    late = [r for r in has("scheduled") if slot(r) and slot(r) < now]
    fixes = [r for r in has("fix") if tries(r) < MAX_TRIES]
    ready = has("approved") + (has("checked") if standing else [])
    noslot = [r for r in ready if not slot(r)]
    day = lambda r: slot(r) or (when(r.get("date")) and when(r.get("date")) + D.timedelta(days=1))      # a date without a time counts until midnight
    missed = [r for r in free if G(r, "status") in ("idea", "script", "made", "fix", "checked", "approved") and day(r) and day(r) < now]
    held = [r for r in rows if r not in free and G(r, "status") in ("idea", "approved") and G(r, "note")]
    for note in sorted({r["note"].strip() for r in held}): owner.append((f"waiting: {note.rstrip(chr(46))}", names([r for r in held if r["note"].strip() == note])))
    live = [r for r in rows if G(r, "status") == "live"]
    read = max((t for t in (when(r.get("read_at")) for r in live) if t), default=None)
    ahead = {slot(r).date() for r in rows if G(r, "status") == "scheduled" and slot(r) and slot(r) >= now}
    for agent, task, rs in (
        ("main session", "correct the unknown status in tracker.csv", odd),
        ("main session", "failed the check too often: stopped, with the reason in note", stuck if standing else []),
        ("publisher", "an upload was interrupted: look on the platform first, upload only if it is not there", has("posting")),
        ("publisher", "add the AI label on the live post and reopen it to confirm", label),
        ("publisher", "the time has passed: check that it is live, its caption and label, then set live", late),
        ("main session", "the planned day has passed: give a new date, or stopped if the video only made sense on that day", missed),
        ("video-producer", "fix what check.md says, then made", fixes),
        ("main session", "give each a date and time with the schedule-posts skill: --set <id> <same status> date=YYYY-MM-DD time=HH:MM", noslot),
        ("publisher", "posting before each upload, scheduled after reading it back", ready),
        ("quality-checker", "check it, then checked or fix", has("made")),
        ("main session", "give the plan a date and time with the schedule-posts skill: --set <id> script date=YYYY-MM-DD time=HH:MM", [r for r in script if not slot(r)] if plans else []),
        ("quality-checker", "check the plan (script.md against research.md), save its report as plan-check.md, then run the router again", [r for r in script if r["id"].strip() not in reviewed] if plans else []),
        ("video-producer", "make the video from script.md, then made", [] if plans else script),
        ("script-writer", "write the script from research.md (a series: series-plan.md), then script", idea),
        ("trend-scout", "these ideas have no proof yet: find videos that are trending now, fill trends.csv and research.md until trends.py says PROVEN or TRENDING. If that is impossible: --set <id> idea wait_until=<tomorrow> \"note=<what is missing>\"", open_idea),
    ):
        if rs: return agent, task, names(rs), owner
    if live and (read is None or now - read >= D.timedelta(hours=20)):
        return "growth-analyst", "daily review, and name one change to test", [], owner
    if len(ahead) < DAYS_AHEAD and not (first_one and owner) and not parked:
        # videos that are not out yet count as stock, so new work does not pile up
        stock = len(names([r for r in rows if G(r, "status") in ("idea", "script", "made", "checked", "fix", "approved")]))
        if len(ahead) + stock < DAYS_AHEAD: return "trend-scout", f"only {len(ahead)} day(s) planned: find what is trending on the topic now, fill trends.csv, add 3 to 5 ideas with --add, save a research.md for each", [], owner
    return "nobody", "nothing to do now", [], owner

def log(root, now, *row):
    f = root / "6-working-files" / "activity.csv"; f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8", newline="") as fh: csv.writer(fh).writerow([f"{now:%Y-%m-%d %H:%M}", *row])

def main():
    a = sys.argv[1:]
    if not a or (len(a) > 1 and (a[1] not in ("--add", "--set", "--work") or len(a) < 4)): sys.exit(__doc__)
    root = Path(a[0]).expanduser(); t = root / "tracker.csv"; c = root / "channel.md"
    if not t.is_file() or not c.is_file():
        print("NEXT: start skill\nTASK: this folder is not a channel yet"); return
    with t.open(encoding="utf-8-sig", newline="") as fh: rd = csv.DictReader(fh); rows = [r for r in rd if (r.get("id") or "").strip()]; fields = list(rd.fieldnames or [])
    fields += [x for x in ("tries", "wait_until", "source", "note") if x not in fields]; channel = c.read_text(encoding="utf-8"); now = clock(channel)
    live = root / "6-working-files" / "now.json"
    if a[1:2] == ["--work"]: live.parent.mkdir(parents=True, exist_ok=True); live.write_text(json.dumps({"agent": a[2], "text": a[3][:200], "at": f"{now:%Y-%m-%d %H:%M}"}, ensure_ascii=False), encoding="utf-8"); log(root, now, "", "work", a[2], a[3][:200])
    if a[1:2] == ["--set"]:
        for r in rows:
            gap = missing(root, r, a[3], now.date()) if r["id"].strip() == a[2] and (r.get("status") or "").strip() != a[3] else None
            if gap: sys.exit(f"NOT SAVED: {a[2]} is not '{a[3]}' yet. {gap}")
        live.unlink(missing_ok=True)
        change(rows, fields, a[2], a[3], a[4:]); cap = next(iter(sorted((root / "1-coming").glob(f"{a[2]} - *.txt"))), None)
        for r in rows:
            if cap and "caption_file" in fields and r["id"].strip() == a[2] and not (r.get("caption_file") or "").strip(): r["caption_file"] = f"1-coming/{cap.name}"
        save(t, fields, rows); log(root, now, a[2], a[3], *[x for x in a[4:] if "=" not in x])
    if a[1:2] == ["--add"]:
        m = re.search(r"^- *Platforms[^:]*:(.*)$", channel, re.M); pl = [p for p in ("instagram", "facebook", "youtube") if p in (m[1].lower() if m else "")] or ["instagram", "facebook", "youtube"]
        if {"story", "carousel", "picture"} & {x.lower() for x in a[4:]}: pl = [p for p in pl if p != "youtube"] or ["instagram"]      # YouTube has none of these
        vid = f"c{max([int(x[1:]) for x in (r['id'].strip() for r in rows) if re.fullmatch('c[0-9]+', x)], default=0) + 1:03d}"
        new = [{"id": vid, "title": a[2], "topic": a[3], "format": next((x for x in a[4:] if "=" not in x), "reel"), "platform": p} for p in pl]
        change(new, fields, vid, "idea", [x for x in a[4:] if "=" in x]); rows += new
        save(t, fields, rows); (root / "6-working-files" / vid).mkdir(parents=True, exist_ok=True); print(f"ADDED: {vid}, files go in 6-working-files/{vid}"); log(root, now, vid, "idea")
    ids = {r["id"].strip(): is_long(r) for r in rows if (r.get("status") or "").strip() == "idea" and proof(r)}
    agent, task, ids, owner = decide(rows, channel, now, {i for i, lg in ids.items() if trends.problem(root, i, now.date(), lg)}, {p.parent.name for p in (root / "6-working-files").glob("*/plan-check.md")})
    try:
        import dashboard; dashboard.build(root, rows, channel, now, (agent, task, ids, owner))
    except Exception as e: print(f"(dashboard not written: {e})")      # the page must never stop the work
    if a[1:2] == ["--work"]: print("Shown on the dashboard"); return
    if a[1:2] == ["--add"]: print(f"Next: save 6-working-files/{vid}/research.md. When all ideas are in, run next_step.py without --add"); return
    print(f"NEXT: {agent}\nTASK: {task}" + (f"\nVIDEOS: {', '.join(ids)}" if ids else ""))
    if agent == "trend-scout": print("RULE: only videos seen today with date and views count. No browser and no research tool here? Then offer no ideas, no script and no plan of your own, "
                                     "not even as a draft. Tell the owner: open this in the Claude desktop app, which has a browser, or connect vidIQ (free plan), then say: go on.")
    if ids and not re.search(r"^- *Schedule or publish: *yes\b", channel, re.I | re.M) and not any((r.get("status") or "") in ("approved", "posting", "scheduled", "live") for r in rows): print("(One video first. The other ideas wait until the owner has seen it.)")
    for why, who in owner: print(f"OWNER: {', '.join(who)}: {why}")

if __name__ == "__main__":
    main()
