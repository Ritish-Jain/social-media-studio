"""Run: python3 tests/test_next_step.py"""
import datetime as D, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "plugins/social-media-studio/scripts"))
from next_step import decide, change

NOW = D.datetime(2027, 1, 1, 12); ASK = "- Schedule or publish: ask"; YES = "- Schedule or publish: yes"
R = lambda status, **k: {"id": k.pop("id", "c1"), "status": status, **k}
who = lambda rows, ch=ASK: decide(rows, ch, NOW)[0]
FULL = [R("scheduled", id=f"s{d}", date=f"2027-01-0{d}", time="9:00") for d in (2, 3, 4)]

assert who([]) == "trend-scout"
assert who([R("idea")]) == "script-writer"
assert decide([R("idea")], ASK, NOW, {"c1"})[0] == "trend-scout"                      # no proof, no script
a, _, _, o = decide([R("idea", wait_until="2027-01-02 12:00", note="no browser")], ASK, NOW); assert a == "nobody" and "no browser" in o[0][0]
assert who([R("script"), R("idea", id="c2")], YES) == "video-producer"
assert who([R("made")]) == "quality-checker"
DAY = {"date": "2027-01-02", "time": "9:00"}
assert who([R("approved", **DAY), R("made", id="c2")]) == "publisher"
a, task, _, _ = decide([R("approved")], ASK, NOW); assert a == "main session" and "date" in task      # no slot yet
assert "interrupted" in decide([R("posting"), R("approved", id="c2")], ASK, NOW)[1]
assert "label" in decide([R("live", realistic_ai="yes", ai_label="no")], ASK, NOW)[1]
assert "passed" in decide([R("scheduled", date="2027-01-01", time="07:00")], ASK, NOW)[1]
# the first video is shown before the rest are made; later, waiting for a yes does not stop other work
a, _, _, o = decide([R("checked"), R("script", id="c2"), R("idea", id="c3")], ASK, NOW); assert a == "nobody" and o[0][1] == ["c1"]
a, _, _, o = decide([R("checked"), R("script", id="c2"), R("live", id="c0", read_at="2027-01-01 10:00")], ASK, NOW)
assert a == "video-producer" and o[0][1] == ["c1"]
assert who([R("checked", **DAY)], YES) == "publisher" and who([R("checked", **DAY)]) != "publisher"
# the template's own text must not count as a yes
assert who([R("checked")], "- Schedule or publish: ask\n- Make videos and captions: yes") != "publisher"
# a video that failed twice goes to the owner, never round and round
assert who([R("fix", tries="2")]) == "video-producer"
a, _, _, o = decide(FULL + [R("fix", tries="3")], ASK, NOW); assert a == "nobody" and o
# with a standing yes nobody is asked: the video is dropped and the work goes on
a, task, _, o = decide(FULL + [R("fix", tries="3")], YES, NOW); assert a == "main session" and "stopped" in task and not o
# a day that has passed is never posted late without a decision; today still counts
assert "passed" in decide([R("script", date="2026-12-31")], YES, NOW)[1] and who([R("script", date="2027-01-01")], YES) == "video-producer"
assert "passed" in decide([R("approved", date="2027-01-01", time="9:00")], YES, NOW)[1]
# slots count in the channel's time zone, not in the computer's
from next_step import clock
u = D.datetime.now(D.timezone.utc).replace(tzinfo=None)
assert abs(clock("- Time zone: Asia/Kolkata (from the owner)") - u - D.timedelta(hours=5, minutes=30)) < D.timedelta(minutes=1)
assert abs(clock("- Time zone: Nowhere/Land") - D.datetime.now()) < D.timedelta(minutes=1)
# a blocked platform waits
a, _, _, o = decide(FULL + [R("approved", wait_until="2027-01-01 20:00", note="not signed in", **DAY)], ASK, NOW); assert a == "nobody" and "signed" in o[0][0]
assert who(FULL + [R("approved", wait_until="2027-01-01 08:00", **DAY)]) == "publisher"
assert who([R("idea", id=f"c{i}", wait_until="2027-01-03 08:00") for i in range(3)], YES) == "nobody"      # parked ideas are stock
assert who(FULL) == "nobody" and who(FULL[:1]) == "trend-scout"
assert who(FULL + [R("live", read_at="2026-12-31 10:00")]) == "growth-analyst"
assert who(FULL + [R("live", read_at="2027-01-01 10:00")]) == "nobody"
assert who([R("Sheduled")]) == "main session"
# saving a status
rows = [R("made", platform="youtube"), R("made", platform="instagram")]; F = ["id", "status", "platform", "tries", "note"]
change(rows, F, "c1", "fix", ["note=title cut off"]); assert [r["status"] for r in rows] == ["fix", "fix"] and rows[0]["tries"] == "1" and rows[1]["note"] == "title cut off"
change(rows, F, "c1", "posting", ["youtube"]); assert [r["status"] for r in rows] == ["posting", "fix"]
for bad in (("c1", "psoted", []), ("c9", "made", []), ("c1", "made", ["nota=x"])):
    try: change(rows, F, *bad); raise AssertionError(bad)
    except SystemExit: pass
print("router: all checks pass")

# the whole command line: new channel, ideas, statuses, dashboard
import subprocess, tempfile
S = Path(__file__).parents[1] / "plugins/social-media-studio/scripts"
run = lambda *a: subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
with tempfile.TemporaryDirectory() as t:
    c = Path(t) / "My Channel"; n = S / "next_step.py"
    assert "start skill" in run(n, t).stdout
    assert run(S / "init_channel.py", c).returncode == 0
    assert "trend-scout" in run(n, c).stdout
    assert "c001" in run(n, c, "--add", "तुलसी, <script>alert(1)</script>", "Plants").stdout and "c002" in run(n, c, "--add", "Two", "Plants").stdout
    # no status without the work behind it
    work = c / "6-working-files/c001"; today = D.date.today(); ago = lambda d: (today - D.timedelta(d)).isoformat()
    assert "trend-scout" in run(n, c).stdout and "script.md is missing" in run(n, c, "--set", "c001", "script").stderr
    link = lambda i: f"https://www.youtube.com/shorts/abcdefghij{i}"
    def trends(*rows, diff="d"): (c / "trends.csv").write_text("link,channel,platform,title,posted,read_on,views,usual_views,length_s,first_picture,first_words,reason,why,difference\n" + "".join(f"{link(i)},Ch{i},youtube,T{i},{ago(age)},{ago(0)},{v},{u},20,a,b,{why},because,{diff}\n" for i, age, v, u, why in rows), encoding="utf-8")
    (work / "script.md").write_text("no link"); (work / "research.md").write_text("\n".join(link(i) for i in (1, 2, 3)))
    for bad in ([(1, 5, 90000, 9000, "x"), (2, 5, 90000, 9000, "x")], [(1, 5, 90000, 9000, "x"), (2, 5, 90000, 9000, "x"), (3, 45, 90000, 9000, "x")],                # two channels; one too old
                [(1, 5, 90000, 9000, "x"), (2, 5, 90000, 9000, "x"), (3, 5, 90000, 60000, "x")]):      # an ordinary video
        trends(*bad); assert "NOT SAVED" in run(n, c, "--set", "c001", "script").stderr, bad
    three = [(i, 5, 90000, 9000, "x") for i in (1, 2, 3)]; trends(*three, diff=""); assert "NOT SAVED" in run(n, c, "--set", "c001", "script").stderr      # not compared with ordinary videos
    import trends as T; row = {"link": "https://youtu.be/abcdefghij1", "posted": ago(5), "read_on": ago(0), "views": "90,000", "usual_views": "9000", "length_s": "600", "first_picture": "a", "reason": "x", "why": "y", "difference": "z"}
    assert "long video" in T.fault(row, today) and T.fault(row, today, long=True) is None and T.fault({**row, "length_s": "40"}, today) is None and "first picture" in T.fault({**row, "length_s": "40", "first_picture": "not seen"}, today)
    trends(*three[:2], (3, 5, 90000, 9000, "y")); assert "GUESS" in run(S / "trends.py", c, "c001").stdout      # trending, but no shared reason
    trends(*three); assert "PROVEN: c001" in run(S / "trends.py", c, "c001").stdout; assert "Built on" in run(n, c, "--set", "c001", "script").stderr
    (work / "script.md").write_text(f"Built on <https://youtu.be/abcdefghij1?si=q>"); assert "script-writer" in run(n, c).stdout
    assert "VIDEOS: c001\n" in run(n, c, "--set", "c001", "script").stdout
    assert "NOT SAVED" in run(n, c, "--set", "c001", "made").stderr and "NOT SAVED" in run(n, c, "--set", "c001", "checked").stderr
    assert "Shown" in run(n, c, "--work", "video-producer", "Drawing <b>scene</b> 2").stdout; page = (c / "dashboard.html").read_text(encoding="utf-8")
    assert "Drawing &lt;b&gt;scene" in page and "10 times its usual" in page and "3 videos looked at, 3 counted" in page
    # only a plan: a date, a check of the plan, then the owner
    ch = (c / "channel.md").read_text(encoding="utf-8"); (c / "channel.md").write_text(ch.replace("captions: yes", "captions: no"), encoding="utf-8")
    assert "give the plan a date" in run(n, c).stdout and "check the plan" in run(n, c, "--set", "c001", "script", "date=2099-01-01", "time=19:00").stdout
    (work / "plan-check.md").write_text("POST"); o = run(n, c).stdout; assert "NEXT: nobody" in o and "make the video" in o
    (c / "channel.md").write_text(ch, encoding="utf-8"); assert "video-producer" in run(n, c).stdout
    (c / "1-coming/c001 - Tulsi.mp4").write_text("x"); (work / "check.md").write_text("POST")
    assert run(sys.executable and S / "dashboard.py", c).returncode == 0
    r = run(n, c, "--set", "c001", "checked"); assert "NEXT: nobody" in r.stdout and "OWNER: c001" in r.stdout and "dashboard not written" not in r.stdout
    page = (c / "dashboard.html").read_text(encoding="utf-8")
    assert "तुलसी" in page and "<script>alert" not in page and "{{" not in page and "Needs you" in page
    assert "c003" in run(n, c, "--add", "Moon night", "Sky", "reel", "date=2099-01-22", "source=owner").stdout and (c / "tracker.csv").read_text(encoding="utf-8").count("2099-01-22") == 3
    assert run(n, c, "--add", "x", "y", "dat=1").returncode != 0
    run(n, c, "--add", "Slides", "Sky", "carousel"); assert "Slides,Sky,carousel,youtube" not in (c / "tracker.csv").read_text(encoding="utf-8")
    (c / "1-coming/c001 - Tulsi.txt").write_text("caption"); run(n, c, "--set", "c001", "checked"); assert "1-coming/c001 - Tulsi.txt" in (c / "tracker.csv").read_text(encoding="utf-8")
    assert run(n, c, "--set", "c001", "wrong").returncode != 0 and "private/" in (c / ".gitignore").read_text()
    for s in ("check_schedule.py", "review_numbers.py"): assert "Traceback" not in run(S / s, c).stderr
print("command line and dashboard: all checks pass")
