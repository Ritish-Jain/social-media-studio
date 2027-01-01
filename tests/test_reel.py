"""Run: python3 tests/test_reel.py   Builds a tiny video and checks it, with the ffmpeg the plugin picks."""
import json, subprocess, sys, tempfile
from pathlib import Path
S = Path(__file__).parents[1] / "plugins/social-media-studio/scripts"
sys.path.insert(0, str(S)); import toolbox
ff = lambda *a: subprocess.run([toolbox.ffmpeg(), "-v", "error", "-y", *map(str, a)], check=True)
py = lambda *a: subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    for n, c in (("a", "orange"), ("b", "blue")): ff("-f", "lavfi", "-i", f"color={c}:s=540x960", "-frames:v", 1, t / f"{n}.png")
    ff("-f", "lavfi", "-i", "sine=f=300:d=2", t / "v.wav"); ff("-f", "lavfi", "-i", "sine=f=90:d=2", t / "m.wav")
    plan = {"out": "r.mp4", "size": [540, 960], "title": "पानी कम करो OK", "keywords": ["ਪਾਣੀ"], "music": "m.wav", "sfx": [{"file": "m.wav", "at": 1}],
            "voice": [{"file": "v.wav", "text": "ਪਾਣੀ kam karo"}, {"file": "v.wav", "text": "bas, ho gaya"}], "shots": [{"src": "a.png"}, {"src": "b.png", "line": 1}]}
    (t / "p.json").write_text(json.dumps(plan), encoding="utf-8")
    r = py(S / "make_reel.py", t / "p.json"); assert r.returncode == 0, r.stderr
    assert not list(t.glob("*.part"))
    r = py(S / "check_video.py", t / "r.mp4"); assert "picture from the first frame" in r.stdout and "cuts at: 2.5" in r.stdout, r.stdout
    assert "somebody speaks, 2 lines" in r.stdout, r.stdout
    assert "aim for -14" in r.stdout and "[fix] loudness" not in r.stdout, r.stdout
    mute = {**plan, "out": "q.mp4", "duration": 3, "voice": [], "shots": [{"src": "a.png"}, {"src": "b.png", "start": 1.5}]}
    (t / "q.json").write_text(json.dumps(mute), encoding="utf-8")
    r = py(S / "make_reel.py", t / "q.json"); assert r.returncode and "NO VOICE" in r.stderr              # a silent video needs a reason
    (t / "q.json").write_text(json.dumps({**mute, "silent": "test"}), encoding="utf-8")
    r = py(S / "make_reel.py", t / "q.json"); assert r.returncode == 0, r.stderr
    assert "NOBODY SPEAKS" in py(S / "check_video.py", t / "q.mp4").stdout
    plan["shots"][0]["src"] = "gone.png"; (t / "p.json").write_text(json.dumps(plan), encoding="utf-8")
    r = py(S / "make_reel.py", t / "p.json"); assert r.returncode and "gone.png" in r.stderr
print("reel: all checks pass")
