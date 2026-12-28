#!/usr/bin/env bash
# setup.sh <workdir>: texture, C code, caption font, fork recording
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1"; cd "$1"
[ -f tex.png ] || python3 "$S/../resonance-blender/bake.py"
gcc -O3 -march=native -ffast-math -shared -fPIC "$S/fx2.c" -o fx2.so -lm
if [ ! -f CG7.ttf ]; then npm pack @fontsource/cormorant-garamond@5.3.1 >/dev/null; tar xzf fontsource-cormorant-garamond-5.3.1.tgz
python3 -c "from fontTools.ttLib import TTFont; t=TTFont('package/files/cormorant-garamond-latin-700-normal.woff2'); t.flavor=None; t.save('CG7.ttf')"; fi
[ -f fork.wav ] || ffmpeg -y -loglevel error -i "$S/../../assets/sound/tuning_fork_A440_cc0.ogg" -ar 48000 fork.wav
