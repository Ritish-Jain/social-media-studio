#!/usr/bin/env python3
"""Write dashboard.html in the channel folder: who works now, every video, the week, the results.
next_step.py calls this after every step, so the page is always current. By hand: python3 dashboard.py "<channel folder>"
One file, no internet, nothing is sent anywhere.
"""
import csv, datetime as D, json, re, statistics as S, sys
from html import escape as h
from pathlib import Path
from urllib.parse import quote
import trends

TEAM = [("trend-scout", "Trend scout", "Finds what is trending", '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>'),
        ("script-writer", "Script writer", "Writes the script", '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13 7 4 4"/>'),
        ("video-producer", "Video producer", "Makes the video", '<rect x="3" y="6" width="12" height="12" rx="2"/><path d="m15 10 6-3v10l-6-3"/>'),
        ("quality-checker", "Quality checker", "Checks it", '<path d="M4 12.5 9.5 18 20 6.5"/>'),
        ("publisher", "Publisher", "Posts it", '<path d="M21 3 10 14"/><path d="m21 3-7 18-4-7-7-4z"/>'),
        ("growth-analyst", "Growth analyst", "Reads the results", '<path d="M4 20V11M10 20V5M16 20v-7M21 20H3"/>')]
# status: plain words, step of 6, agent that has it
STAGE = {"idea": ("Idea found", 1, "script-writer"), "script": ("Script written", 2, "video-producer"), "made": ("Video made", 3, "quality-checker"),
         "fix": ("Being repaired", 3, "video-producer"), "checked": ("Passed the check", 4, "publisher"), "approved": ("Ready to post", 4, "publisher"),
         "posting": ("Being posted", 5, "publisher"), "scheduled": ("In the calendar", 5, "publisher"), "live": ("Live", 6, ""), "stopped": ("Dropped", 0, "")}
DOING = {"trend-scout": "Looking for what is trending on your topic", "script-writer": "Writing the script", "video-producer": "Making the video",
         "quality-checker": "Checking the video with fresh eyes", "publisher": "Posting, and checking that it arrived",
         "growth-analyst": "Reading the numbers and looking for the weak step", "main session": "Claude is arranging the next step"}

def brand(p): return {"youtube": "YouTube"}.get(p.lower(), p.capitalize())

def num(r, k):
    try: return float((r.get(k) or "").replace(",", "").replace("%", ""))
    except ValueError: return None

def slot(r):
    try: return D.datetime.fromisoformat(f"{r['date'].strip()} {r['time'].strip().zfill(5)}")
    except (ValueError, KeyError, AttributeError): return None

def icon(path): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{path}</svg>'
def many(n, word): return f"{n} {word}" + ("" if n == 1 else "s")

def build(root, rows, channel, now, decision):
    agent, _, ids, owner = decision
    G = lambda r, k: (r.get(k) or "").strip()
    line = lambda label: (re.search(rf"^- *{label}[^:\n]*:(.*)$", channel, re.M) or [0, ""])[1].strip()
    name = re.split(r"[(,]", line("Name"))[0].strip() or root.name
    auto = bool(re.search(r"^- *Schedule or publish: *yes\b", channel, re.I | re.M))
    videos = {}
    for r in rows: videos.setdefault(G(r, "id"), []).append(r)
    title = {i: G(rs[0], "title") or i for i, rs in videos.items()}
    step = lambda i: min((STAGE.get(G(r, "status"), ("", 0, ""))[1] for r in videos[i]), default=0)

    lit, said = agent, ""
    try:                                                    # what an agent last said about its own work, with next_step.py --work
        live = json.loads((root / "6-working-files" / "now.json").read_text(encoding="utf-8"))
        if now - D.datetime.fromisoformat(live["at"]) < D.timedelta(minutes=30): lit, said = live["agent"], live["text"]
    except (OSError, ValueError, KeyError): pass
    waiting = {a[0]: sum(any(STAGE.get(G(r, "status"), ("", 0, ""))[2] == a[0] and G(r, "status") != "scheduled" for r in rs) for rs in videos.values()) for a in TEAM}
    relay = "".join(f'<li class="{"on" if k == lit else ""}"{" aria-current=step" if k == lit else ""}><span class="lamp">{icon(p)}</span>'
                    f'<b>{n}</b><small>{many(waiting[k], "video") + " waiting" if waiting[k] else what}</small></li>' for k, n, what, p in TEAM)
    who = ", ".join(title.get(i, i) for i in ids[:3]) + (f" and {len(ids) - 3} more" if len(ids) > 3 else "")
    busy = agent != "nobody"
    headline = said or (DOING.get(agent, "Everything is done for now") if busy else "Waiting for you" if owner else "Everything is done for now")

    asks = "".join(f'<li><b>{h(", ".join(title.get(i, i) for i in who_))}</b><span>{h(why[0].upper() + why[1:])}.</span></li>' for why, who_ in owner)
    need = f'<section class="need" aria-labelledby="n"><h2 id="n">Needs you</h2><ul>{asks}</ul><p>Answer in your Claude chat, for example: <q>{"make the video" if any("plan is ready" in w for w, _ in owner) else "go on" if all(w.startswith("waiting") for w, _ in owner) else "yes, post it"}</q>.</p></section>' if owner else ""

    today = now.date()
    def papers(i):
        out = ""
        for f, words in (("research.md", "Why this idea"), ("script.md", "Script and video plan"), ("plan-check.md", "Check of the plan"), ("check.md", "Check of the video")):
            p = root / "6-working-files" / i / f
            if p.is_file(): out += f'<details id="{h(i)}-{f[:-3]}"><summary>{words}</summary><pre>{h(p.read_text(encoding="utf-8", errors="replace")[:12000])}</pre></details>'
            if p.is_file() and f == "research.md" and trends.reasons(root, i, today): out += f'<p class="note">{"Reason proven by 3 channels" if trends.strength(root, i, today)[1] else "Trending now. Why it works is still a guess"}</p>'
        return out
    hot = sorted(trends.good(root, today, any((r.get("format") or "").lower() == "long" for r in rows)), key=lambda r: -trends.num(r["views"]) / trends.num(r["usual_views"])); seen = len(trends.load(root))
    shared = {}
    for r in hot: shared.setdefault(r["reason"].strip().lower(), set()).add(r["channel"].strip().lower())
    trend = "".join(f'<li><a href="{h(r["link"])}" target="_blank" rel="noopener noreferrer">{h(r["title"] or r["link"])}</a><small>{h(r["channel"])}, {trends.num(r["views"]):,.0f} views, {trends.num(r["views"]) / trends.num(r["usual_views"]):.0f} times its usual, {many((today - trends.day(r["posted"])).days, "day")} old</small>'
                    f'<p><b>{h(r["reason"])}</b>{"" if len(shared[r["reason"].strip().lower()]) >= trends.MIN_CHANNELS else " (a guess so far)"}: {h(r["why"])}</p><p class="muted">Not in its ordinary videos: {h(r["difference"])}</p></li>' for r in hot[:8] if r["link"].startswith("http"))
    trend = (f'<ul class="hot">{trend}</ul>' if trend else '<p class="empty">Nothing yet. The trend scout fills this with videos from the last 30 days and the reason people watch them.</p>') + (f'<p class="muted">{many(seen, "video")} looked at, {len(hot)} counted.</p>' if seen else "")

    cards = []
    for i in sorted((i for i in videos if any(G(r, "status") not in ("live", "stopped") for r in videos[i])), key=lambda i: (-step(i), i))[:12]:
        r = min(videos[i], key=lambda r: STAGE.get(G(r, "status"), ("", 0, ""))[1]); words, n, _ = STAGE.get(G(r, "status"), (G(r, "status"), 0, ""))
        pic = next((p for d in ("1-coming", "2-posted") for p in sorted((root / d).glob(f"{i} *.jpg"))), None)
        img = f'<span class="pic"><img src="{quote(str(pic.relative_to(root)))}" alt="" loading="lazy" onerror="this.parentNode.remove()"></span>' if pic else ""
        note = f'<p class="note">{h(G(r, "note"))}</p>' if G(r, "note") and G(r, "status") in ("fix", "approved") else ""
        cards.append(f'<li>{img}<div><h3>{h(title[i])}</h3><p>{words}<span class="muted">, step {n} of 6{f", planned for {slot(r):%a} {slot(r).day} {slot(r):%b %H:%M}" if slot(r) else ""}</span></p>'
                     f'<span class="bar" aria-hidden="true">{"<i class=d></i>" * n + "<i></i>" * (6 - n)}</span>{note}{papers(i)}</div></li>')
    board = f'<ul class="cards">{"".join(cards)}</ul>' if cards else '<p class="empty">No videos yet. In your Claude chat say <q>run my channel</q>.</p>'

    days = []
    for n in range(7):
        d = (now + D.timedelta(n)).date(); posts = {}
        for r in rows:
            s = slot(r)
            if s and s.date() == d and G(r, "status") not in ("stopped", ""): posts.setdefault((s, G(r, "id"), G(r, "status")), []).append(brand(G(r, "platform")))
        items = "".join(f'<li><time>{s:%H:%M}</time> {h(title[i])}<small>{h(", ".join(p))}{"" if st in ("scheduled", "live") else ", planned, not in the calendar of the platform yet"}</small></li>' for (s, i, st), p in sorted(posts.items()))
        days.append(f'<li{" class=today" if n == 0 else ""}><b>{"Today" if n == 0 else f"{d:%a} {d.day} {d:%b}"}</b>{f"<ul>{items}</ul>" if items else "<span class=muted>Free</span>"}</li>')

    live = [r for r in rows if G(r, "status") == "live" and num(r, "views") is not None]; results = ""
    for p in ("instagram", "facebook", "youtube"):
        R = [r for r in live if G(r, "platform").lower() == p]
        if not R: continue
        v = [num(r, "views") for r in R]; seen = [r for r in R if num(r, "saves") is not None or num(r, "shares") is not None]; use = sum((num(r, "saves") or 0) + (num(r, "shares") or 0) for r in seen); of = sum(num(r, "views") for r in seen)
        results += f'<tr><th scope="row">{brand(p)}</th><td>{len(R)}</td><td>{sum(v):,.0f}</td><td>{S.median(v):,.0f}</td><td>{f"{use / of * 100:.1f}" if of else "not read"}</td></tr>'
    best = {}
    for r in live: best[G(r, "id")] = best.get(G(r, "id"), 0) + num(r, "views")
    top = sorted(best.items(), key=lambda x: -x[1])[:5]
    bars = "".join(f'<li><span>{h(title[i])}</span><b>{v:,.0f}</b><i style="width:{max(2, v / (top[0][1] or 1) * 100):.0f}%"></i></li>' for i, v in top)
    numbers = (f'<div class="scroll"><table><thead><tr><th scope="col">Platform</th><th scope="col">Posts</th><th scope="col">Views</th><th scope="col">Middle post</th><th scope="col">Saves and shares per 100 views</th></tr></thead><tbody>{results}</tbody></table></div>'
               f'<h3>Most watched</h3><ul class="top">{bars}</ul>') if results else '<p class="empty">Numbers appear about a day after the first post.</p>'

    log = root / "6-working-files" / "activity.csv"; events = []
    if log.is_file():
        with log.open(encoding="utf-8", newline="") as f: events = [e for e in csv.reader(f) if len(e) > 2 and e[2] != "work"]; events = [e for i, e in enumerate(events) if not i or e[1:] != events[i - 1][1:]][-8:][::-1]
    done = "".join(f'<li><time>{h(e[0][11:16] if e[0][:10] == f"{now:%Y-%m-%d}" else e[0][5:16])}</time><span><b>{h(title.get(e[1], e[1]))}</b> {h(STAGE.get(e[2], (e[2],))[0].lower())}{h(f" on {brand(e[3])}" if len(e) > 3 and e[3] else "")}</span></li>' for e in events)

    page = PAGE
    for k, v in {"NAME": h(name), "MODE": "Posts go out by themselves" if auto else "You see each batch before it is posted", "STAMP": D.datetime.now().astimezone().isoformat(timespec="seconds"),
                 "CLOCK": f"{now:%H:%M}, {now.day} {now:%b}", "BUSY": "1" if busy else "", "HEAD": h(headline), "WHO": h(who), "RELAY": relay, "NEED": need, "BOARD": board, "DAYS": "".join(days), "TREND": trend, "SAID": "1" if said else "",
                 "NUMBERS": numbers, "DONE": f'<ul class="log">{done}</ul>' if done else '<p class="empty">Nothing yet.</p>'}.items():
        page = page.replace("{{" + k + "}}", v)
    tmp = root / "dashboard.html.part"; tmp.write_text(page, encoding="utf-8"); tmp.replace(root / "dashboard.html")

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{NAME}}: studio</title>
<style>
:root{color-scheme:light dark;--bg:#f3f5f8;--card:#fff;--ink:#131a26;--soft:#566176;--line:#d9dfe8;--air:#d3173f;--air-bg:#fdebef;--done:#1d5fd1;--track:#dfe5ee;--need:#fff4d6;--need-line:#d99a00}
@media(prefers-color-scheme:dark){:root{--bg:#0e131b;--card:#171e29;--ink:#eef2f8;--soft:#a3afc2;--line:#2a3443;--air:#ff5c7c;--air-bg:#331722;--done:#7aaeff;--track:#2a3443;--need:#2e2610;--need-line:#e0a92c}}
*{box-sizing:border-box;margin:0}ul,ol{list-style:none;padding:0}
body{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Devanagari","Noto Sans Gurmukhi",sans-serif;padding:24px 16px 48px}
main,header{max-width:1120px;margin:0 auto}h1{font-size:1.5rem;line-height:1.25;text-wrap:balance}h2{font-size:1.0625rem;margin-bottom:12px}h3{font-size:1rem;font-weight:600;overflow-wrap:anywhere}
small,.muted,time{color:var(--soft)}small{font-size:.875rem;display:block}time{font-variant-numeric:tabular-nums}
header{display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:space-between;align-items:center;margin-bottom:20px}header p{color:var(--soft);font-size:.9375rem}
button{font:inherit;font-size:.9375rem;min-height:44px;padding:0 16px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);cursor:pointer}button:hover{border-color:var(--soft)}:focus-visible{outline:3px solid var(--done);outline-offset:2px}
section{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;min-width:0}
.now{margin-bottom:16px}.now .say{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline;margin-bottom:20px}.now .say strong{font-size:1.25rem}.now #state{font-size:.875rem;font-weight:600;padding:2px 10px;border-radius:99px;border:1px solid var(--line);color:var(--soft)}.air #state{background:var(--air-bg);color:var(--air);border-color:transparent}
.relay{display:grid;grid-template-columns:repeat(6,1fr);text-align:center}.relay li{position:relative;padding:0 6px}.relay li+li::before{content:"";position:absolute;top:25px;right:calc(50% + 32px);left:calc(-50% + 32px);height:2px;background:var(--line)}
.lamp{display:grid;place-items:center;width:52px;height:52px;margin:0 auto 8px;border-radius:50%;border:2px solid var(--line);color:var(--soft)}svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.relay b{display:block;font-size:.9375rem;line-height:1.3}.on .lamp{border-color:var(--air);color:var(--air)}.air .on .lamp{background:var(--air);color:var(--card);box-shadow:0 0 0 6px var(--air-bg)}
.need{background:var(--need);border-color:var(--need-line);margin-bottom:16px}.need li{display:flex;flex-wrap:wrap;gap:0 10px;margin-bottom:6px}
.grid{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:16px;align-items:start}.col{display:grid;gap:16px;min-width:0}
.cards{display:grid;gap:14px}.cards li{display:flex;gap:14px}.cards li>div{flex:1;min-width:0}.pic{flex:none;width:54px;height:96px;border-radius:8px;background:var(--track);overflow:hidden}.pic img{width:100%;height:100%;object-fit:cover;display:block}.bar{display:flex;gap:4px;margin-top:8px}.bar i{flex:1;height:6px;border-radius:3px;background:var(--track)}.bar .d{background:var(--done)}.note{font-size:.9375rem;color:var(--soft);margin-top:6px}
.week>li{display:grid;grid-template-columns:92px minmax(0,1fr);gap:12px;align-items:baseline;padding:9px 0;border-top:1px solid var(--line)}.week>li:first-child{border:0;padding-top:0}.week b{font-weight:600;font-size:.9375rem}.week ul li+li{margin-top:6px}.today b{color:var(--done)}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px 0 8px 16px;border-top:1px solid var(--line);vertical-align:bottom}thead th{border:0;color:var(--soft);font-weight:400;font-size:.875rem;line-height:1.3}th:first-child{text-align:left;padding-left:0}section h3+ul,.scroll+h3{margin-top:12px}
.top li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;margin-bottom:12px}.top span{overflow-wrap:anywhere}.top b{font-variant-numeric:tabular-nums}.top i{grid-column:1/-1;height:8px;border-radius:0 4px 4px 0;background:var(--done)}
.log li{display:grid;grid-template-columns:92px minmax(0,1fr);gap:12px;padding:5px 0}.log b{font-weight:600}.empty{color:var(--soft)}
.hot li{padding:10px 0;border-top:1px solid var(--line)}.hot li:first-child{border:0;padding-top:0}.hot a{color:var(--done);font-weight:600;overflow-wrap:anywhere}details{margin-top:6px}summary{cursor:pointer;color:var(--done);min-height:28px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:.9375rem/1.55 inherit;font-family:inherit;max-height:420px;overflow:auto;padding:12px;margin-top:6px;border-radius:8px;background:var(--bg)}
@media(max-width:800px){.grid{grid-template-columns:minmax(0,1fr)}.relay{grid-template-columns:1fr;text-align:left;gap:12px}.relay li{display:grid;grid-template-columns:52px 1fr;column-gap:14px;padding:0}.relay li+li::before{display:none}.lamp{grid-row:1/3;margin:0}.relay b{align-self:end}.relay small{align-self:start}}
@media(prefers-reduced-motion:no-preference){.air .on .lamp{animation:p 2s ease-in-out infinite}@keyframes p{50%{box-shadow:0 0 0 10px var(--air-bg)}}}
</style></head><body>
<header><div><h1>{{NAME}}</h1><p>{{MODE}}</p></div><div><button id="pause" type="button" aria-pressed="false">Pause updates</button></div></header>
<main>
{{NEED}}
<section class="now" id="now" data-stamp="{{STAMP}}" data-busy="{{BUSY}}" data-said="{{SAID}}" aria-label="Who works now"><div class="say"><span id="state">As of {{CLOCK}}</span><strong>{{HEAD}}</strong><span class="muted">{{WHO}}</span></div><ol class="relay">{{RELAY}}</ol></section>
<div class="grid"><div class="col"><section aria-labelledby="v"><h2 id="v">Videos on the way</h2>{{BOARD}}</section><section aria-labelledby="t"><h2 id="t">Trending on your topic now, and why</h2>{{TREND}}</section><section aria-labelledby="r"><h2 id="r">Results</h2>{{NUMBERS}}</section></div>
<div class="col"><section aria-labelledby="w"><h2 id="w">Next 7 days</h2><ul class="week">{{DAYS}}</ul></section><section aria-labelledby="l"><h2 id="l">Just done</h2>{{DONE}}</section></div></div>
</main>
<script>
(function(){var n=document.getElementById('now'),s=document.getElementById('state'),b=document.getElementById('pause'),t=new Date(n.dataset.stamp),off=false;
try{off=sessionStorage.getItem('pause')==='1'}catch(e){}
function say(){var m=Math.max(0,Math.round((Date.now()-t)/60000)),on=n.dataset.said&&m<30;n.classList.toggle('air',!!on);
var ago=m<1?'just now':m<60?m+' min ago':m<1440?Math.round(m/60)+' h ago':Math.round(m/1440)+' days ago';
s.textContent=on?'Working now':n.dataset.busy?'Next in line. Claude last worked '+ago:'Updated '+ago}
function show(){b.setAttribute('aria-pressed',off);b.textContent=off?'Resume updates':'Pause updates'}
b.onclick=function(){off=!off;try{sessionStorage.setItem('pause',off?'1':'')}catch(e){}show()};say();show();setInterval(say,30000);
document.querySelectorAll('details').forEach(function(d){try{d.open=sessionStorage.getItem(d.id)==='1'}catch(e){}d.ontoggle=function(){try{sessionStorage.setItem(d.id,d.open?'1':'')}catch(e){}}});
// the file is rewritten after every step; reading it again is how the page stays current
if(location.protocol==='file:'||location.hostname==='localhost')setInterval(function(){if(!off&&!document.hidden)location.reload()},20000);else b.hidden=true})();
</script></body></html>
"""

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    from next_step import clock, decide
    root = Path(sys.argv[1]).expanduser()
    with (root / "tracker.csv").open(encoding="utf-8-sig", newline="") as f: rows = [r for r in csv.DictReader(f) if (r.get("id") or "").strip()]
    channel = (root / "channel.md").read_text(encoding="utf-8"); now = clock(channel); build(root, rows, channel, now, decide(rows, channel, now)); print("Written:", root / "dashboard.html")
