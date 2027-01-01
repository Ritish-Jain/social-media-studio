#!/usr/bin/env python3
"""Get what the videos need, without the owner installing anything.
  python3 toolbox.py                       prepare everything once and say what is ready
  python3 toolbox.py run draw.py [args]    run a drawing or sound script with skia and numpy ready

The plugin keeps one private Python in ~/.cache/social-media-studio. Nothing on the computer is changed.
ffmpeg: the computer's own one if it can write captions. Many cannot: Homebrew's has no libass. Then a ready one from PyPI is used.
"""
import os, re, shutil, subprocess, sys
from functools import lru_cache
from pathlib import Path

HOME = Path(os.environ.get("SMS_CACHE") or Path.home() / ".cache" / "social-media-studio")
BIN = "Scripts" if os.name == "nt" else "bin"; EXE = ".exe" if os.name == "nt" else ""
PACKAGES = {"voice": ["kokoro-onnx==0.7.0"], "video": ["imageio-ffmpeg==0.8.2"], "draw": ["skia-python", "numpy"]}

def sh(*cmd): subprocess.run([str(c) for c in cmd], check=True, capture_output=True, text=True)

def python(kind):
    """A private Python with the packages for voice, video or draw. Made on first use."""
    env = HOME / kind; py = env / BIN / f"python{EXE}"
    if (env / "ready").is_file() and py.is_file(): return py
    print(f"Getting the {kind} tools ready, once", flush=True); HOME.mkdir(parents=True, exist_ok=True)
    try:
        if (3, 10) <= sys.version_info < (3, 14):
            sh(sys.executable, "-m", "venv", "--clear", env); sh(py, "-m", "pip", "install", "-q", *PACKAGES[kind])
        else:                                     # this Python is too old or too new for the packages: uv fetches a fitting one
            uv = shutil.which("uv")
            if not uv:
                sh(sys.executable, "-m", "venv", "--clear", HOME / "uv"); sh(HOME / "uv" / BIN / f"python{EXE}", "-m", "pip", "install", "-q", "uv"); uv = HOME / "uv" / BIN / f"uv{EXE}"
            sh(uv, "venv", "-q", "--clear", "--python", "3.12", env); sh(uv, "pip", "install", "-q", "--python", py, *PACKAGES[kind])
    except subprocess.CalledProcessError as e:
        raise OSError((e.stderr or str(e)).strip()[-300:]) from e
    (env / "ready").touch(); return py

@lru_cache(None)
def ffmpeg():
    own = shutil.which("ffmpeg")
    if own:
        can = subprocess.run([own, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        if re.search(r"^ \S+ +ass +", can, re.M): return own
    try: return subprocess.run([str(python("video")), "-c", "import imageio_ffmpeg as i; print(i.get_ffmpeg_exe())"], check=True, capture_output=True, text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"NO VIDEO TOOL. This computer has no ffmpeg that can write captions, and getting one failed: {str(e)[:200]}. Check the internet connection and run this again.")

def probe(f):
    """Length, size, sound and comment of a file, read from ffmpeg itself, because ffprobe is not always there."""
    e = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(f)], capture_output=True, text=True, errors="replace").stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e); v = re.search(r"Stream #.*Video:.*?[ ,](\d{2,5})x(\d{2,5})", e); c = re.search(r"^\s+comment\s*: (.*)$", e, re.M)
    return {"seconds": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else None, "size": (int(v[1]), int(v[2])) if v else None,
            "sound": bool(re.search(r"Stream #.*Audio:", e)), "comment": c[1].strip() if c else ""}

def main():
    if sys.argv[1:2] == ["run"] and len(sys.argv) > 2:
        py, ff, here = python("draw"), ffmpeg(), HOME / "bin"; here.mkdir(parents=True, exist_ok=True); link = here / f"ffmpeg{EXE}"
        if Path(ff) != link and (not link.exists() or link.resolve() != Path(ff).resolve()):      # so that a script may simply call "ffmpeg"
            link.unlink(missing_ok=True); (shutil.copy if os.name == "nt" else os.symlink)(ff, link)
        sys.exit(subprocess.run([str(py), *sys.argv[2:]], env={**os.environ, "PATH": f"{here}{os.pathsep}{os.environ.get('PATH', '')}", "FONTS": str(Path(__file__).resolve().parent.parent / "fonts")}).returncode)
    if len(sys.argv) > 1: sys.exit(__doc__)
    print("Video tool:", ffmpeg())
    for kind, what in (("voice", "Free voice"), ("draw", "Drawing tool")):
        try: print(f"{what}:", python(kind))
        except OSError as e: print(f"{what}: NOT READY. {e}")

if __name__ == "__main__":
    main()
