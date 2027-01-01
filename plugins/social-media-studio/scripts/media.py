#!/usr/bin/env python3
"""Make voice lines and pictures with the Gemini API. Nobody has to click anything.

Voice (free tier, Hindi, Punjabi, English and more; the language is heard from the text):
  python3 media.py voice  "<channel folder>" jobs.json
  jobs.json: {"voice": "Kore", "style": "warm, curious, natural native Hindi", "lines": [{"text": "...", "out": "l1.wav"}]}
Pictures (paid, no free tier):
  python3 media.py picture "<channel folder>" jobs.json
  jobs.json: {"aspect": "9:16", "style": "...", "pictures": [{"prompt": "...", "out": "p1.png", "refs": ["sheet.png"]}]}
Files are saved beside jobs.json. Finished files are skipped, so a stopped run can be repeated.

The key: GEMINI_API_KEY in the environment, or private/gemini-key.txt in the channel folder.
Only the owner puts it there. It is never printed.
Pictures stop at "Monthly limit in USD" in channel.md. The starting limit is 0, so nothing is spent by accident.
"""
import base64, csv, datetime as D, json, os, re, sys, time, urllib.error, urllib.request
from pathlib import Path

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
VOICE_MODEL, PICTURE_MODEL = "gemini-3.8-flash-tts", "gemini-nano-banana-2.1"
PICTURE_USD = 0.034        # one 1K picture, price page read 1 January 2027
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}

BLOCKED = """BLOCKED. Claude's own network setting stops this computer from reaching Google. Trying again does not help.
The owner changes it once: Claude, Settings, Capabilities, "Use the internet while making files" on, Allowed websites, Manage,
Add a website: generativelanguage.googleapis.com. Then start a new chat. On a team plan the admin does this.
Until then make the video without a voice, with captions."""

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
            if "request blocked" in text or "allow list" in text: sys.exit(BLOCKED)
            if e.code not in (429, 500, 503) or wait is None:
                sys.exit(f"Gemini said no ({e.code}). {'Limit reached: try again tomorrow.' if e.code == 429 else text}")
        except (urllib.error.URLError, TimeoutError) as e:
            if "Tunnel connection failed: 403" in str(e): sys.exit(BLOCKED)
            if wait is None: sys.exit(f"Gemini cannot be reached: {e}")
        time.sleep(wait)

def spent(log, month):
    if not log.is_file(): return 0.0
    with log.open(encoding="utf-8", newline="") as f: return sum(float(r["usd"]) for r in csv.DictReader(f) if r["date"][:7] == month)

def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("voice", "picture"): sys.exit(__doc__)
    kind, root, jf = sys.argv[1], Path(sys.argv[2]).expanduser(), Path(sys.argv[3]).resolve()
    kf = root / "private" / "gemini-key.txt"
    key = os.environ.get("GEMINI_API_KEY", "").strip() or (kf.read_text(encoding="utf-8").strip() if kf.is_file() else "")
    if not key: sys.exit("NO KEY. Use the next tool in references/tools.md, or ask the owner to add the key.")
    job = json.loads(jf.read_text(encoding="utf-8")); todo = job["lines" if kind == "voice" else "pictures"]
    todo = [(x, (jf.parent / x["out"]).resolve()) for x in todo]
    if any(jf.parent not in o.parents for _, o in todo): sys.exit("Output files must stay beside the jobs file")
    todo = [(x, o) for x, o in todo if not o.is_file()]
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
        data = call(key, body, "audio" if kind == "voice" else "image")
        out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_name(out.name + ".part"); tmp.write_bytes(data); tmp.replace(out)
        # shortcut: voice is logged as free; count it too if the owner's key has billing turned on
        log.parent.mkdir(parents=True, exist_ok=True); new = not log.is_file()
        with log.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(["date", "kind", "file", "usd"])
            w.writerow([today, kind, out.name, PICTURE_USD if kind == "picture" else 0])
        print("made", out.name)
    print(f"Done: {len(todo)} new {kind} file(s)")

if __name__ == "__main__":
    main()
