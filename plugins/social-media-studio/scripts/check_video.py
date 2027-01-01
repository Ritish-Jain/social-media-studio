#!/usr/bin/env python3
"""Check a finished video before it is posted, and make two sheets to look at: the whole video, and the first and
last picture of every shot.
Usage: python3 check_video.py video.mp4 [--long] [--sheet sheet.jpg]
--long: for a landscape or long video. Measures only; a person still has to listen.
"""
import argparse, array, json, math, re, subprocess, sys, tempfile
from pathlib import Path

def ff(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg stopped:\n" + r.stderr[-800:])
    return r.stderr

def each_second(f, af):
    """Loudness of every second in dB, at a phone's sound quality."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-af", af, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    s = array.array("h", raw[:len(raw) // 2 * 2]); return [20 * math.log10(math.sqrt(sum(x * x for x in s[i:i + 8000]) / 8000) / 32768 + 1e-6) for i in range(0, len(s) - 7999, 8000)]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--long", action="store_true"); ap.add_argument("--sheet")
    o = ap.parse_args(); f = Path(o.video)
    if not f.is_file():
        sys.exit(f"File not found: {f}")
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True).stdout or "{}")
    v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), None)
    a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), None)
    if not v:
        sys.exit("No picture in this file")
    d = float(info["format"]["duration"]); w, h = v["width"], v["height"]; bad = []; ok = []
    def say(good, text): (ok if good else bad).append(text)
    say(o.long or h > w, f"size {w}x{h}" + ("" if o.long or h > w else ": not vertical"))
    say(min(w, h) >= 720, f"short side {min(w, h)} px")
    if not o.long:
        say(d <= 90, f"length {d:.1f} s" + ("" if d <= 90 else ": long for a reel"))
    e = ff("-i", f, "-vf", "blackdetect=d=0.15:pix_th=0.08", "-an", "-f", "null", "-")
    early = [x for x in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e) if float(x[0]) < .5]
    say(not early, f"black picture at the start until {early[0][1]} s" if early else "picture from the first frame")
    e = ff("-i", f, "-vf", "select='gt(scene,0.1)',showinfo", "-an", "-f", "null", "-")
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", e)]; marks = [0.0] + cuts + [d]
    gap = max(((b - c, c) for c, b in zip(marks, marks[1:])), default=(d, 0)); first = cuts[0] if cuts else d
    say(first <= 4, f"first new picture at {first:.1f} s" + ("" if first <= 4 else ": bring it before 4 s"))
    lim = 12 if o.long else 6
    say(gap[0] <= lim, f"longest time without a new picture {gap[0]:.1f} s (from {gap[1]:.1f} s)")
    if a:
        e = ff("-i", f, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"); j = json.loads(e[e.rindex("{"):e.rindex("}") + 1])
        i, tp = float(j["input_i"]), float(j["input_tp"])
        say(-16 <= i <= -12, f"loudness {i:.1f} LUFS (aim for -14)"); say(tp <= -.5, f"highest peak {tp:.1f} dB")
        e = ff("-i", f, "-vn", "-af", "silencedetect=n=-35dB:d=0.5", "-f", "null", "-")
        s = re.search(r"silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)", e)
        late = s and float(s[1]) < .1
        say(not late, f"silent until {float(s[2]):.1f} s" if late else "sound from the start")
        lost = [i for i, (x, y) in enumerate(zip(each_second(f, "anull"), each_second(f, "highpass=f=300,highpass=f=300"))) if x > -35 and y < -38]
        say(not lost, f"silent on a phone at second {', '.join(map(str, lost))}: only bass there, add higher tones" if lost else "every sound can be heard on a phone speaker")
    else:
        bad.append("no sound in the file")
    work = f.resolve().parent.parent / "6-working-files"      # keep the owner's folder for finished files only
    sheet = Path(o.sheet) if o.sheet else (work if work.is_dir() else f.parent) / (f.stem + "-check.jpg"); n = 20
    ff("-y", "-i", f, "-vf", f"fps={n / d:.5f},scale=216:-2,tile=5x4", "-frames:v", 1, sheet)
    shots = None
    if not o.long and len(marks) <= 21:
        shots = sheet.with_name(sheet.stem + "-shots.jpg"); ts = [t for s, e in zip(marks, marks[1:]) for t in (min(s + .1, e), max(e - .15, s))]
        with tempfile.TemporaryDirectory() as tmp:
            for i, t in enumerate(ts): ff("-y", "-ss", f"{t:.3f}", "-i", f, "-frames:v", 1, "-vf", "scale=320:-2", Path(tmp) / f"{i:03d}.png")
            ff("-y", "-i", Path(tmp) / "%03d.png", "-vf", f"tile=6x{math.ceil(len(ts) / 6)}", "-frames:v", 1, shots)
    print("FIX" if bad else "PASS", f.name)
    for x in bad: print("  [fix]", x)
    for x in ok: print("  [ok] ", x)
    print("  cuts at:", " ".join(f"{c:.1f}" for c in cuts) or "none"); print("  contact sheet:", sheet)
    said = str(info["format"].get("tags", {}).get("comment", ""))
    print("  [ok]  somebody speaks" + said[10:] if said.startswith("voice: yes") else f"  [look] NOBODY SPEAKS in this video{said[9:]}. The words on screen must be spoken whenever a voice can be made." if said.startswith("voice: no") else "  [look] cannot tell whether somebody speaks: listen")
    if shots: print("  first and last picture of every shot, in pairs:", shots)
    print("  Not checked here: text at the edges, spelling, accent, facts, and whether the pictures look right. A cut between two similar pictures can be missed.")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
