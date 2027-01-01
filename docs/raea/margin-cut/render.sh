#!/usr/bin/env bash
# render.sh [out.mp4] : the trial shot in raea 0.3.1, on Linux x86_64. Needs ffmpeg, npm and a Vulkan driver (mesa-vulkan-drivers is enough).
# The release is pinned and checked against the checksum below; nothing is installed outside the work folder, and raea gets no network.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$S/../../.." && pwd)"
mkdir -p "$R/renders/raea"; OUT="$(realpath -m "${1:-$R/renders/raea/margin_cut_raea.mp4}")"; WORK="$R/renders/raea/work"; mkdir -p "$WORK"; cd "$WORK"
A=raea-0.3.1-linux-x86_64.tar.gz; SUM=2d732b917c9d7263b5ce903fbe2900e9d69bced7aca2e89bda4fd1277837d207
[ -f "$A" ] || curl -fsSL "https://github.com/shinyobjectz/raea/releases/download/v0.3.1/$A" -o "$A"
echo "$SUM  $A" | sha256sum -c -; tar -xzf "$A"
if [ ! -f CG7.ttf ]; then
  npm pack --silent @fontsource/cormorant-garamond@5.3.1 >/dev/null; tar -xzf fontsource-cormorant-garamond-5.3.1.tgz
  python3 -c "from fontTools.ttLib import TTFont; t=TTFont('package/files/cormorant-garamond-latin-700-normal.woff2'); t.flavor=None; t.save('CG7.ttf')"   # pip: fonttools brotli
fi
cp "$S/margin_cut.tsx" "$S/trimmings.json" "$S/page.rgba.gz" .; ffmpeg -y -loglevel error -i "$S/score.flac" -c:a pcm_s16le score.wav
mkdir -p home; HOME="$WORK/home" RAEA_OFFLINE=1 ./raea/bin/raea render margin_cut.tsx "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,bit_rate -of compact "$OUT"
