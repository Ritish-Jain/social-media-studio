#!/usr/bin/env python3
"""Make voice lines and pictures. Nobody has to click anything.

Voice (the language is heard from the letters, so write Hindi in Devanagari even when the captions are Hinglish):
  python3 media.py voice  "<channel folder>" jobs.json
  With a Gemini key: natural Hindi, Punjabi, English and more, free tier.
  Without a key, or when Google cannot be reached: the free built-in voice (Kokoro, Apache licence): Hindi, English,
  and Punjabi in Gurmukhi, which it reads with a Hindi speaker's accent.
  It runs on this computer and sends no text anywhere. The first run downloads about 250 MB into ~/.cache/social-media-studio.
  Each line may have "fit": 2.4, the seconds it must fit in: the free voice then speaks a little faster (at most 1.35 times).
  The length of every line is printed, so the shots can be cut to the voice. "free_voice" picks it: hf_alpha, hf_beta (women), hm_omega, hm_psi (men); English af_heart (woman), am_michael (man).
  jobs.json: {"voice": "Kore", "style": "warm, curious, natural native Hindi", "lines": [{"text": "...", "out": "l1.wav"}]}
Pictures (paid, no free tier):
  python3 media.py picture "<channel folder>" jobs.json
  jobs.json: {"aspect": "9:16", "style": "...", "pictures": [{"prompt": "...", "out": "p1.png", "refs": ["sheet.png"]}]}
Pictures need a Gemini key with billing.
Files are saved beside jobs.json. Finished files are skipped, so a stopped run can be repeated.

The key: GEMINI_API_KEY in the environment, or private/gemini-key.txt in the channel folder.
Only the owner puts it there. It is never printed.
Pictures stop at "Monthly limit in USD" in channel.md. The starting limit is 0, so nothing is spent by accident.
"""
import base64, csv, datetime as D, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request, wave
from pathlib import Path

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
VOICE_MODEL, PICTURE_MODEL = "gemini-3.8-flash-tts", "gemini-nano-banana-2.1"
PICTURE_USD = 0.034        # one 1K picture, price page read 1 January 2027
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}

BLOCKED = """BLOCKED. Claude's own network setting stops this computer from reaching Google. Trying again does not help.
The owner changes it once: Claude, Settings, Capabilities, "Use the internet while making files" on, Allowed websites, Manage,
Add a website: generativelanguage.googleapis.com. Then start a new chat. On a team plan the admin does this.
Until then pictures are drawn in code."""

FREE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FREE_FILES = {"kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
              "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}
SPEAK = """
import json, sys, wave
from pathlib import Path
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1], sys.argv[2])
for x in json.load(sys.stdin):
    speak = lambda speed: k.create(x["text"], voice=x["voice"], speed=speed, lang=x["lang"])
    a, rate = speak(x["speed"]); n = len(a) / rate; fit = x["fit"]
    speed = x["speed"]
    while fit and n > fit and speed < 1.35: speed = min(1.35, speed * max(1.03, n / fit)); a, rate = speak(speed); n = len(a) / rate
    out = Path(x["out"]); out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.name + ".part")
    with wave.open(str(part), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((a.clip(-1, 1) * 32767).astype("<i2").tobytes())
    part.replace(out); print("made", out.name, f"{n:.2f} s" + (f" at {speed:.2f} times the speed" if speed > x["speed"] else "") + (f"  TOO LONG for {fit} s: shorten the text" if fit and n > fit + .05 else ""))
"""

def free_voice(job, todo, why):
    """The built-in voice: own small Python environment, files checked against a fixed fingerprint."""
    lines = []
    for x, out in todo:
        lang = "pa" if re.search("[\u0a00-\u0a7f]", x["text"]) else "hi" if re.search("[\u0900-\u097f]", x["text"]) else "en-us"; hindi = lang != "en-us"; v = x.get("free_voice") or job.get("free_voice") or ""
        if not v or (v[0] == "h") != bool(hindi): v = "hf_alpha" if hindi else "af_heart"
        lines.append({"text": x["text"], "out": str(out), "voice": v, "lang": lang, "fit": float(x.get("fit") or 0), "speed": float(x.get("speed") or job.get("speed") or 1)})
    home = Path(os.environ.get("SMS_CACHE") or Path.home() / ".cache" / "social-media-studio"); env = home / "voice"
    py = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    try:
        if not (env / "ready").is_file():
            print("Getting the free voice ready, once, about 250 MB", flush=True); home.mkdir(parents=True, exist_ok=True)
            subprocess.run([sys.executable, "-m", "venv", "--clear", env], check=True, capture_output=True)
            subprocess.run([py, "-m", "pip", "install", "-q", "kokoro-onnx==0.7.0"], check=True, capture_output=True)
            (env / "ready").touch()
        for name, mark in FREE_FILES.items():
            f = home / name
            if not f.is_file():
                with urllib.request.urlopen(FREE + name, timeout=600) as r: data = r.read()
                if hashlib.sha256(data).hexdigest() != mark: sys.exit(f"NO VOICE. {name} is not the expected file, so it was not used.")
                f.with_name(name + ".part").write_bytes(data); f.with_name(name + ".part").replace(f)
        subprocess.run([py, "-c", SPEAK, *(home / n for n in FREE_FILES)], input=json.dumps(lines), text=True, check=True)
    except (subprocess.CalledProcessError, OSError) as e:
        sys.exit(f"NO VOICE. {why}, and the free voice did not start here ({str(e)[:160]}). Make the video with captions and give this as the reason under silent.")
    print(f"Done: {len(todo)} new voice file(s) with the free built-in voice ({why}). A person should listen once.")

class Unreachable(Exception): pass

def find(node, kind):
    """First base64 block of this type, wherever the answer puts it."""
    if isinstance(node, dict):
        if node.get("type") == kind and node.get("data"): return node["data"]
        node = list(node.values())
    if isinstance(node, list):
        for x in node:
            r = find(x, kind)
            if r: return r

def call(key, body, kind):
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"x-goog-api-key": key, "Content-Type": "application/json"})
    for wait in (5, 20, 60, None):
        try:
            with urllib.request.urlopen(req, timeout=180) as r: data = find(json.load(r), kind)
            if data: return base64.b64decode(data)
            sys.exit(f"The answer has no {kind}. The text was probably refused: use plainer words.")
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")[:300].replace(key, "***")
            if "request blocked" in text or "allow list" in text: raise Unreachable
            if e.code not in (429, 500, 503) or wait is None:
                sys.exit(f"Gemini said no ({e.code}). {'Limit reached: try again tomorrow.' if e.code == 429 else text}")
        except (urllib.error.URLError, TimeoutError) as e:
            if "Tunnel connection failed: 403" in str(e): raise Unreachable
            if wait is None: sys.exit(f"Gemini cannot be reached: {e}")
        time.sleep(wait)

def seconds(f):
    try:
        with wave.open(str(f)) as w: return w.getnframes() / w.getframerate()
    except (wave.Error, EOFError): return 0.0

def spent(log, month):
    if not log.is_file(): return 0.0
    with log.open(encoding="utf-8", newline="") as f: return sum(float(r["usd"]) for r in csv.DictReader(f) if r["date"][:7] == month)

def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("voice", "picture"): sys.exit(__doc__)
    kind, root, jf = sys.argv[1], Path(sys.argv[2]).expanduser(), Path(sys.argv[3]).resolve()
    kf = root / "private" / "gemini-key.txt"
    key = os.environ.get("GEMINI_API_KEY", "").strip() or (kf.read_text(encoding="utf-8").strip() if kf.is_file() else "")
    if not key and kind == "picture": sys.exit("NO KEY. Use the next tool in references/tools.md, or ask the owner to add the key.")
    job = json.loads(jf.read_text(encoding="utf-8")); todo = job["lines" if kind == "voice" else "pictures"]
    todo = [(x, (jf.parent / x["out"]).resolve()) for x in todo]
    if any(jf.parent not in o.parents for _, o in todo): sys.exit("Output files must stay beside the jobs file")
    todo = [(x, o) for x, o in todo if not o.is_file()]
    if not key and todo: return free_voice(job, todo, "no Gemini key")
    log, today = root / "6-working-files" / "media-cost.csv", D.date.today().isoformat()
    if kind == "picture":
        ch = root / "channel.md"; m = re.search(r"Monthly limit in USD: *([\d.]+)", ch.read_text(encoding="utf-8") if ch.is_file() else "")
        limit, used = float(m[1]) if m else 0.0, spent(log, today[:7]); need = len(todo) * PICTURE_USD
        if used + need > limit: sys.exit(f"OVER LIMIT. {len(todo)} pictures cost about ${need:.2f}, this month ${used:.2f} of ${limit:.2f} is used. Nothing was made.")
    for x, out in todo:
        if kind == "voice":
            part = {"type": "text", "text": x["text"]}
            if x.get("style") or job.get("style"): part["annotations"] = [{"type": "speech_metadata", "style": x.get("style") or job["style"]}]
            body = {"model": VOICE_MODEL, "input": [{"type": "user_input", "content": [part]}], "response_format": {"type": "audio"},
                    "generation_config": {"speech_config": [{"voice": x.get("voice") or job.get("voice", "Kore")}]}}
        else:
            refs = [(jf.parent / r).resolve() for r in x.get("refs", [])]
            body = {"model": PICTURE_MODEL, "input": [{"type": "text", "text": f"{x['prompt']}\n{job.get('style', '')}\nNo text, no logo."}] +
                    [{"type": "image", "mime_type": MIME[r.suffix.lower()], "data": base64.b64encode(r.read_bytes()).decode()} for r in refs],
                    "response_format": {"type": "image", "mime_type": MIME[out.suffix.lower()], "aspect_ratio": job.get("aspect", "9:16"), "image_size": "1K"}}
        try: data = call(key, body, "audio" if kind == "voice" else "image")
        except Unreachable:
            if kind == "picture": sys.exit(BLOCKED)
            return free_voice(job, [(y, o) for y, o in todo if not o.is_file()], "Google is blocked by Claude's network setting")
        out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_name(out.name + ".part"); tmp.write_bytes(data); tmp.replace(out)
        # shortcut: voice is logged as free; count it too if the owner's key has billing turned on
        log.parent.mkdir(parents=True, exist_ok=True); new = not log.is_file()
        with log.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(["date", "kind", "file", "usd"])
            w.writerow([today, kind, out.name, PICTURE_USD if kind == "picture" else 0])
        print("made", out.name + (f" {seconds(out):.2f} s" if kind == "voice" else ""))
    print(f"Done: {len(todo)} new {kind} file(s)")

if __name__ == "__main__":
    main()
