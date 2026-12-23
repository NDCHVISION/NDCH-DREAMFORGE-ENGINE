#!/usr/bin/env bash
# Builds the whole film from code into renders/resonance-blender/ (git-ignored). Safe to stop and rerun.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; HUB="$(cd "$SRC/../.." && pwd)"
OUT="${1:-$HUB/renders/resonance-blender}"; mkdir -p "$OUT"; cd "$OUT"

[ -f tex.png ] || python3 "$SRC/bake.py"
gcc -O3 -march=native -ffast-math -shared -fPIC "$SRC/fx.c" -o fx.so -lm
if [ ! -d package ]; then npm pack @fontsource/cormorant-garamond@5.3.1 >/dev/null; tar xzf fontsource-cormorant-garamond-5.3.1.tgz; fi
[ -f fork.wav ] || ffmpeg -y -loglevel error -i "$HUB/assets/sound/tuning_fork_A440_cc0.ogg" -ar 48000 fork.wav

# 1. Blender frames: every frame in the fast shots, every second one in the slow shots (comp.py fills the rest).
#    FULL=1 renders all of them.
if [ "${FULL:-0}" = 1 ]; then FR='range(-34,900)'
else FR='[f for f in range(-34,900) if f<120 or 570<=f<702 or 758<=f<839 or f%2==0 or f in (207,285,509,899)]'; fi
python3 "$SRC/scene.py" 1080 1920 3 ren "$FR"

# 2. Finish and join.
python3 "$SRC/comp.py" range 0 450 p1.mp4
python3 "$SRC/comp.py" range 450 900 p2.mp4
printf "file p1.mp4\nfile p2.mp4\n" > parts.txt
ffmpeg -y -loglevel error -f concat -i parts.txt -c copy master_v.mp4

# 3. Score, mastered to -14 LUFS with a true-peak limiter (dynamics kept).
python3 "$SRC/audio.py"
COMP="acompressor=threshold=-22dB:ratio=2:attack=25:release=260:makeup=1"
LUFS=$(ffmpeg -hide_banner -i mix_raw.wav -af "$COMP,ebur128" -f null - 2>&1 | awk '/^ +I:/{v=$2} END{print v}')
GAIN=$(python3 -c "print(round(-14-($LUFS),2))")
ffmpeg -y -loglevel error -i mix_raw.wav -af "$COMP,volume=${GAIN}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=false,aresample=48000" -c:a pcm_s24le -t 30 score.wav

# 4. Delivery file.
ffmpeg -y -loglevel error -i master_v.mp4 -i score.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 26M -maxrate 34M -bufsize 52M \
  -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -t 30 \
  -movflags +faststart You_Were_Never_Silent_Struck_NDCH_9x16.mp4
echo "done: $OUT/You_Were_Never_Silent_Struck_NDCH_9x16.mp4"
