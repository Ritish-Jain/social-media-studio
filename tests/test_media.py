"""Run: python3 tests/test_media.py   (no network, no key)
REAL_VOICE=1 also downloads the free voice and speaks one Hindi and one English line."""
import base64, io, json, os, sys, tempfile, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "plugins/social-media-studio/scripts"))
import media

sent = []
class Reply(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): pass
def fake(req, timeout):
    b = json.loads(req.data); sent.append(b); kind = b["response_format"]["type"]
    return Reply(json.dumps({"steps": [{"type": "model_output", "content": [{"type": kind, "data": base64.b64encode(b"DATA").decode()}]}]}).encode())
def run(*a):
    sys.argv = ["media.py", *map(str, a)]
    try: media.main()
    except SystemExit as e: return str(e.code)
    return "ok"

media.urllib.request.urlopen = fake; media.time.sleep = lambda s: None; os.environ.pop("GEMINI_API_KEY", None)
with tempfile.TemporaryDirectory() as t:
    t = Path(t).resolve(); v, p = t / "v.json", t / "p.json"
    v.write_text(json.dumps({"voice": "Kore", "style": "warm", "lines": [{"text": "नमस्ते", "out": "a.wav"}, {"text": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ", "out": "b.wav"}]}))
    p.write_text(json.dumps({"pictures": [{"prompt": "a plant", "out": "p.png"}]}))
    real = media.free_voice; said = []; media.free_voice = lambda job, todo, why: said.append([x["text"] for x, _ in todo])
    assert run("voice", t, v) == "ok" and len(said[0]) == 2 and "NO KEY" in run("picture", t, p)      # no key: every line goes to the free voice
    media.free_voice = real
    (t / "private").mkdir(); (t / "private/gemini-key.txt").write_text("SECRET\n")
    assert run("voice", t, v) == "ok" and (t / "b.wav").read_bytes() == b"DATA" and len(sent) == 2
    assert run("voice", t, v) == "ok" and len(sent) == 2                       # finished files are not made again
    assert "OVER LIMIT" in run("picture", t, p) and len(sent) == 2             # no limit set means nothing is spent
    (t / "channel.md").write_text("- Monthly limit in USD: 0.05\n")
    assert run("picture", t, p) == "ok" and sent[-1]["response_format"]["aspect_ratio"] == "9:16"
    p.write_text(json.dumps({"pictures": [{"prompt": "x", "out": "q.png"}]}))
    assert "OVER LIMIT" in run("picture", t, p)
    p.write_text(json.dumps({"pictures": [{"prompt": "x", "out": "../q.png"}]}))
    assert "beside" in run("picture", t, p)
    def refuse(req, timeout): raise urllib.error.HTTPError("u", 400, "no", {}, io.BytesIO(b"bad key SECRET"))
    media.urllib.request.urlopen = refuse; v.write_text(json.dumps({"lines": [{"text": "x", "out": "c.wav"}]}))
    e = run("voice", t, v); assert "400" in e and "SECRET" not in e            # the key never reaches the screen
    tries, spoken = [], []
    media.free_voice = lambda job, todo, why, real=media.free_voice: spoken.append((len(todo), why))
    def proxy(req, timeout): tries.append(1); raise urllib.error.URLError("Tunnel connection failed: 403 host is not on the allow list")
    def wall(req, timeout): tries.append(1); raise urllib.error.HTTPError("u", 403, "no", {}, io.BytesIO(b'request blocked: no rule allows host "x"'))
    (t / "channel.md").write_text("- Monthly limit in USD: 9\n"); p.write_text(json.dumps({"pictures": [{"prompt": "x", "out": "z.png"}]}))
    for blocked in (proxy, wall):                                              # one try, then the free voice; pictures name the setting to change
        media.urllib.request.urlopen = blocked; tries.clear(); spoken.clear()
        assert run("voice", t, v) == "ok" and len(tries) == 1 and spoken[0][0] == 1 and "blocked" in spoken[0][1]
        assert "BLOCKED" in run("picture", t, p)
if os.environ.get("REAL_VOICE"):
    import subprocess, wave
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); (t / "v.json").write_text(json.dumps({"lines": [{"text": "आज रात सबसे बड़ा चाँद निकलेगा।", "out": "h.wav"}, {"text": "Look up tonight.", "out": "e.wav"},
                                                  {"text": "ਲਿਫਟ ਸੱਤਵੀਂ ਮੰਜ਼ਿਲ ਤੇ ਰੁਕ ਗਈ।", "out": "p.wav", "fit": 2.2}]}))
        subprocess.run([sys.executable, media.__file__, "voice", t, t / "v.json"], check=True)
        for f in ("h.wav", "e.wav", "p.wav"):
            with wave.open(str(t / f)) as w: assert .6 < w.getnframes() / w.getframerate() < 8 and max(w.readframes(w.getnframes())) > 0
    print("free voice: speaks Hindi, English and Punjabi")
print("media: all checks pass")
