"""Run: python3 tests/test_media.py   (no network, no key)"""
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
    assert "NO KEY" in run("voice", t, v)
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
    tries = []
    def proxy(req, timeout): tries.append(1); raise urllib.error.URLError("Tunnel connection failed: 403 host is not on the allow list")
    def wall(req, timeout): tries.append(1); raise urllib.error.HTTPError("u", 403, "no", {}, io.BytesIO(b'request blocked: no rule allows host "x"'))
    for blocked in (proxy, wall):                                              # says which setting to change, and does not keep trying
        media.urllib.request.urlopen = blocked; tries.clear()
        assert "BLOCKED" in run("voice", t, v) and len(tries) == 1
print("media: all checks pass")
