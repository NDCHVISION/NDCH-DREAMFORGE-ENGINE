#!/usr/bin/env python3
"""Suno take shootout: every candidate song against the same picture, at matched loudness.

    python3 .claude/skills/cinetic/scripts/take_shootout.py --picture cut.mp4 take1.wav take2.mp3 ... \
        --title "036 SOUNDING takes" --out renders/cinetic/036-takes

Each take is trimmed (or padded) to the picture's length from --start seconds, faded over the last
--fade seconds, then handed to cinetic Studio's listen.py, which level-matches every take to one
loudness so the louder take does not win by volume, and builds a private listening room:
open <out>/index.html locally and switch takes against the same frames.

Up to eight takes (listen.py's limit). The room holds copies of the recordings: keep it out of the
hub and never post it. Picking the song stays the owner's call; log the pick in the reel's takes.json.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

UPSTREAM = Path(__file__).resolve().parent.parent / "upstream" / "skills" / "cinetic-studio" / "scripts"


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)])
    return float(json.loads(out)["format"]["duration"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("takes", nargs="+", type=Path)
    p.add_argument("--picture", type=Path, required=True, help="H.264 cut to judge against (a rough cut is fine).")
    p.add_argument("--start", type=float, default=0.0, help="Seconds into each take where the reel would start.")
    p.add_argument("--fade", type=float, default=1.5)
    p.add_argument("--title", default="Take shootout")
    p.add_argument("--out", type=Path, required=True, help="New folder.")
    a = p.parse_args()

    if not (UPSTREAM / "listen.py").exists():
        sys.exit("cinetic: upstream missing. Ask the owner, then run: node .claude/skills/cinetic/scripts/fetch_upstream.mjs")
    if not 2 <= len(a.takes) <= 8:
        sys.exit("Give two to eight takes.")
    picture = a.picture.resolve(strict=True)
    length = duration(picture)
    with tempfile.TemporaryDirectory() as tmp:
        aligned = []
        for i, take in enumerate(a.takes, 1):
            src = take.resolve(strict=True)
            dst = Path(tmp) / f"take{i:02d}_{src.stem[:40]}.wav"
            fade_at = max(0.0, length - a.fade)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a.start:.3f}", "-i", str(src),
                            "-af", f"aresample=48000,apad,atrim=duration={length:.6f},afade=t=out:st={fade_at:.3f}:d={a.fade:.3f}",
                            "-ac", "2", "-c:a", "pcm_s24le", str(dst)], check=True)
            aligned.append(dst)
            print(f"{chr(64 + i)}  {src.name}")
        r = subprocess.run([sys.executable, "-E", "-s", str(UPSTREAM / "listen.py"), *map(str, aligned), "--compare",
                            "--picture", str(picture), "--title", a.title, "--out", str(a.out)])
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
