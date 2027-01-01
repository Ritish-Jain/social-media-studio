#!/usr/bin/env python3
"""Build a finished video from pictures, clips, voice lines and music. Needs ffmpeg with libass.

Usage: python3 make_reel.py plan.json

plan.json (paths are relative to the plan file):
{
  "out": "reel.mp4",
  "size": [1080, 1920], "fps": 30,
  "font": "...", "font_file": "x.ttf",      optional. Hindi, Punjabi and Latin letters need nothing: fonts are included.
                                           Another script: give a font file and its name
  "title": "Who rang the bell?",           on screen from the first frame (optional)
  "title_seconds": 2.5,
  "voice": [ {"file": "l1.wav", "text": "words as spoken", "gap": 0.3}, ... ],      "at": 5.6 instead of a gap starts a line at that second
  "silent": "why nobody speaks",           only for a video without a voice. Every video speaks its words: get them from media.py voice
  "texts": [ {"text": "words on screen", "start": 0, "end": 2.4} ],     captions for a silent video
  "voice_start": 0.2,
  "shots": [ {"src": "a.png", "line": 0, "zoom": [1.0, 1.1], "focus": [0.5, 0.4]},
             {"src": "b.mp4", "start": 3.1, "clip_from": 0, "clip_sound_db": -12}, ... ],
  "music": "m.mp3", "music_below_voice_db": 14, "music_end_rise_db": 6,     music and effects also sink by themselves while somebody speaks
  "sfx": [ {"file": "bell.wav", "at": 1.2, "db": -6} ],
  "keywords": ["bell"], "keyword_colour": "FFD400",
  "caption_words": 3, "caption_size": 1.0, "captions": true,     caption_size 1.3 for small children
  "tail": 1.0, "cover_at": 1.0
}
A shot starts on the first word of voice line "line", or at "start" seconds. It lasts until the next shot.
With no voice, give "duration" in seconds; each text then stays whole, up to 8 words at a time.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

IMG = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg stopped:\n" + r.stderr[-1500:])
    return r.stderr

def seconds(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit(f"Cannot read the length of {f}")

def has_audio(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True)
    return bool(r.stdout.strip())

SPEECH = "highpass=f=300,highpass=f=300,lowpass=f=4000"          # the part of the sound in which words are understood, and what a phone plays

def loudness(f, only=""):
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", only + "loudnorm=print_format=json", "-f", "null", "-"])
    v = float(json.loads(e[e.rindex("{"):e.rindex("}") + 1])["input_i"])
    return v if v > -70 else None          # None = silent or too short to measure

def ass_time(t):
    c = int(round(max(0, t) * 100))
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"

def bgr(h):
    h = h.lstrip("#"); return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"

def clean(w):
    return re.sub(r"[^\w]", "", w, flags=re.UNICODE).lower()

def safe(t):
    return t.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")

FONTS = Path(__file__).resolve().parent.parent / "fonts"

def font_for(text):
    if re.search("[\u0900-\u097f]", text): return "Noto Sans Devanagari"
    if re.search("[\u0a00-\u0a7f]", text): return "Noto Sans Gurmukhi"
    return "Noto Sans"

def tagged(word, own_font, size, colour=""):
    """One word with its own font, so English inside Hindi or Punjabi never turns into boxes."""
    f = own_font or font_for(word); big = {"Noto Sans Devanagari": 1.3, "Noto Sans Gurmukhi": 1.1}.get(f, 1)
    return "{\\fn" + f + f"\\fs{int(size * big)}" + (f"\\c{colour}" if colour else "\\c&HFFFFFF&") + "}" + word

def group(words, n):
    """Up to n words together, a new group after . ? ! and no word left alone."""
    out, g = [], []
    for w in words:
        g.append(w)
        if len(g) == n or w[-1] in ".?!।": out.append(g); g = []
    if len(g) == 1 and out and out[-1][-1][-1] not in ".?!।": out[-1] += g
    elif g: out.append(g)
    return out

def captions(plan, timed, total, path):
    w, h = plan["size"]; k = min(w, h) / 1080
    own = plan.get("font") if plan.get("font_file") else None; font = own or "Noto Sans"; cs, ts = int(96 * k * float(plan.get('caption_size', 1))), int(112 * k); low = int(h * (.24 if h > w else .09))
    col = bgr(plan.get("keyword_colour", "FFD400")); keys = {clean(x) for x in plan.get("keywords", [])}
    style = "Style: {},{},{},&H00FFFFFF,&H0,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,{},{},{},{},{},{},1"
    side = int(w * .08)
    out = ["[Script Info]", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "[V4+ Styles]",
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
           style.format("C", font, cs, int(6 * k), int(2 * k), 2, side, side, low),
           style.format("T", font, ts, int(7 * k), int(3 * k), 8, side, side, int(h * .14)),
           "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    if plan.get("title"):
        out.append(f"Dialogue: 1,{ass_time(0)},{ass_time(min(total, plan.get('title_seconds', 2.5)))},T,,0,0,0,,{' '.join(tagged(x, own, ts) for x in safe(plan['title']).split())}")
    if plan.get("captions", True):
        n = max(1, int(plan.get("caption_words", 3 if plan.get("voice") else 8)))
        for ln, a, b in timed:
            words = safe(ln.get("text", "")).split()
            groups = group(words, n)
            weight = [sum(len(x) + 1.5 for x in g) for g in groups]; t = a
            for g, wt in zip(groups, weight):
                e = t + (b - a) * wt / sum(weight)
                txt = " ".join(tagged(x, own, cs, col if clean(x) in keys else "") for x in g)
                out.append(f"Dialogue: 0,{ass_time(t)},{ass_time(e)},C,,0,0,0,,{txt}"); t = e
    path.write_text("\n".join(out) + "\n", encoding="utf-8")

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is not installed")
    pf = Path(sys.argv[1]).resolve(); plan = json.loads(pf.read_text(encoding="utf-8")); base = pf.parent
    plan.setdefault("size", [1080, 1920]); fps = int(plan.get("fps", 30)); w, h = plan["size"]
    P = lambda s: (base / s).resolve()
    shots, lines = plan.get("shots", []), plan.get("voice", [])
    if not shots:
        sys.exit("The plan has no shots")
    if not lines and not str(plan.get("silent") or "").strip():
        sys.exit("NO VOICE in the plan. The words on screen must also be spoken: make the lines with media.py voice and put them under \"voice\". "
                 "Only if no voice can be made, write the reason under \"silent\".")
    for s in [x["src"] for x in shots] + [x["file"] for x in lines + plan.get("sfx", [])] + [plan[x] for x in ("music", "font_file") if plan.get(x)]:
        if not P(s).is_file():
            sys.exit(f"File not found: {s}")
    t = float(plan.get("voice_start", .2)); timed = []
    for ln in lines:
        d = seconds(P(ln["file"])); t = float(ln.get("at", t))
        if timed and t < timed[-1][2] - .02: sys.exit(f"Two lines speak at once at {t:.1f} s: {ln.get('text', '')[:40]}")
        timed.append((ln, t, t + d)); t += d + float(ln.get("gap", .3))
    voice_end = timed[-1][2] if timed else 0
    total = float(plan["duration"]) if plan.get("duration") else voice_end + float(plan.get("tail", 1))
    if not timed and not plan.get("duration"):
        sys.exit("Give voice lines or a duration")
    starts = [0.0 if i == 0 else timed[s["line"]][1] if "line" in s else float(s["start"]) for i, s in enumerate(shots)]
    if any(b <= a for a, b in zip(starts, starts[1:])) or starts[-1] >= total:
        sys.exit(f"Shot start times must go up and stay inside the video ({total:.1f} s): {[round(x, 2) for x in starts]}")
    frames = [round(x * fps) for x in starts] + [round(total * fps)]
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); parts = []; sounds = []
        for i, s in enumerate(shots):
            n = frames[i + 1] - frames[i]; d = n / fps; src = P(s["src"]); out = td / f"s{i:03d}.mp4"
            z0, z1 = s.get("zoom", [1.0, 1.08]); fx, fy = s.get("focus", [.5, .42])
            if src.suffix.lower() in IMG:
                W, H = w * 2, h * 2                       # work at double size so the slow zoom does not shake
                vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                      f"zoompan=z='{z0}+({z1}-{z0})*on/{max(1, n - 1)}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d={n}:s={w}x{h}:fps={fps},setsar=1,format=yuv420p")
                inp = ["-i", src]
            else:
                a = float(s.get("clip_from", 0)); left = seconds(src) - a
                if left < d - .05:
                    print(f"Warning: shot {i} needs {d:.1f} s but the clip has {left:.1f} s. The last picture will stand still.")
                vf = (f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                      f"tpad=stop_mode=clone:stop_duration={d:.2f},setsar=1,format=yuv420p")
                inp = ["-ss", a, "-i", src]
                if "clip_sound_db" in s and has_audio(src):
                    sounds.append((src, a, d, frames[i] / fps, float(s["clip_sound_db"])))
            run(["ffmpeg", "-v", "error", "-y", *inp, "-vf", vf, "-frames:v", n, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", 16, out])
            parts.append(out)
        (td / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", td / "list.txt", "-c", "copy", td / "v.mp4"])
        captions(plan, timed + [(x, float(x["start"]), float(x["end"])) for x in plan.get("texts", [])], total, td / "c.ass")
        (td / "fonts").mkdir()                              # the computer may have no Hindi or Punjabi font
        for f in [*FONTS.glob("*.ttf"), *([P(plan["font_file"])] if plan.get("font_file") else [])]: shutil.copy(f, td / "fonts")
        # sound: every voice line to the same loudness, music under it, music rises after the last word
        inp, flt = ["-f", "lavfi", "-t", total, "-i", "anullsrc=r=48000:cl=stereo"], ["[0:a]asplit[base][quiet]"]; lab, said = ["[base]"], ["[quiet]"]; k = 1
        fmt = "aresample=48000,aformat=channel_layouts=stereo"
        for ln, a, b in timed:
            lv = loudness(P(ln["file"])); g = max(-20, min(20, -16 - lv)) if lv is not None else 0
            inp += ["-i", P(ln["file"])]
            flt.append(f"[{k}:a]{fmt},highpass=f=80,volume={g:.2f}dB,adelay={int(a * 1000)}:all=1[a{k}]"); said.append(f"[a{k}]"); k += 1
        for src, a, d, at, g in sounds:
            inp += ["-ss", a, "-t", d, "-i", src]
            flt.append(f"[{k}:a]{fmt},volume={g}dB,adelay={int(at * 1000)}:all=1[a{k}]"); lab.append(f"[a{k}]"); k += 1
        for s in plan.get("sfx", []):
            inp += ["-i", P(s["file"])]
            flt.append(f"[{k}:a]{fmt},volume={float(s.get('db', -6))}dB,adelay={int(float(s['at']) * 1000)}:all=1[a{k}]"); lab.append(f"[a{k}]"); k += 1
        if plan.get("music"):
            # under a voice, compare only the part in which words are understood: bass does no harm there
            lv = loudness(P(plan["music"]), SPEECH + "," if timed else ""); below = float(plan.get("music_below_voice_db", 14)) if timed else 0
            g = (-16 - below - lv) if lv is not None else 0
            up = 10 ** (float(plan.get("music_end_rise_db", 6)) / 20) if timed else 1
            inp += ["-stream_loop", -1, "-t", total, "-i", P(plan["music"])]
            flt.append(f"[{k}:a]{fmt},volume={g:.2f}dB,volume='if(lt(t,{voice_end:.2f}),1,min({up:.3f},1+({up:.3f}-1)*(t-{voice_end:.2f})/0.5))':eval=frame,"
                       f"afade=t=in:d=0.15,afade=t=out:st={max(0, total - .4):.2f}:d=0.4[a{k}]"); lab.append(f"[a{k}]")
        flt.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first[bed]")
        flt.append("".join(said) + f"amix=inputs={len(said)}:normalize=0:duration=first,asplit=3[v1][v2][v3]")
        flt.append("[bed][v1]sidechaincompress=threshold=0.015:ratio=5:attack=15:release=280,asplit[b1][b2]")          # everything else sinks under the voice
        flt.append("[b1][v2]amix=inputs=2:normalize=0:duration=first[m]")
        run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(flt), "-map", "[m]", "-c:a", "pcm_f32le", td / "m.wav",
             "-map", "[v3]", "-c:a", "pcm_f32le", td / "voice.wav", "-map", "[b2]", "-c:a", "pcm_f32le", td / "bed.wav"])
        def level(f, a, b):
            e = run(["ffmpeg", "-hide_banner", "-nostats", "-ss", a, "-t", b - a, "-i", td / f, "-af", SPEECH + ",volumedetect", "-f", "null", "-"])
            return float(re.search(r"mean_volume: (-?[\d.]+)", e)[1])
        over = [level("voice.wav", a, b) - level("bed.wav", a, b) for _, a, b in timed]
        lv = loudness(td / "m.wav"); g = -14 - lv if lv is not None else 0
        out = P(plan.get("out", "reel.mp4")); out.parent.mkdir(parents=True, exist_ok=True)
        cwd = os.getcwd(); os.chdir(td)                    # keeps the subtitle path simple for ffmpeg
        try:
            run(["ffmpeg", "-v", "error", "-y", "-i", "v.mp4", "-i", "m.wav", "-vf", "ass=c.ass:fontsdir=fonts", "-af",
                 f"volume={g:.2f}dB,alimiter=limit=0.84:level=false", "-c:v", "libx264", "-preset", "medium", "-crf", 20,
                 "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", 48000, "-b:a", "192k",
                 "-metadata", "comment=" + (f"voice: yes, {len(timed)} lines" if timed else f"voice: no, {plan['silent']}"),
                 "-movflags", "+faststart", "-t", f"{frames[-1] / fps:.3f}", "done.mp4"])
        finally:
            os.chdir(cwd)
        part = out.with_name(out.name + ".part"); shutil.copyfile(td / "done.mp4", part); part.replace(out)   # a stopped run never leaves half a video
    run(["ffmpeg", "-v", "error", "-y", "-ss", min(float(plan.get("cover_at", 1)), total - .1), "-i", out, "-frames:v", 1, "-q:v", 2, out.with_suffix(".jpg")])
    print(f"Done: {out}  (cover: {out.with_suffix('.jpg').name}, {total:.1f} s, {len(shots)} shots)")
    for s, a in zip(shots, starts):
        print(f"  {a:6.2f}  {s['src']}")
    if timed: print(f"Voice: {len(timed)} lines, {min(over):.0f} to {max(over):.0f} dB louder than everything else")
    for (ln, a, _), x in zip(timed, over):
        if x < 10: print(f"  Warning: hard to understand at {a:.1f} s ({x:.0f} dB): {ln.get('text', '')[:50]}. Make the effect there quieter.")

if __name__ == "__main__":
    main()
