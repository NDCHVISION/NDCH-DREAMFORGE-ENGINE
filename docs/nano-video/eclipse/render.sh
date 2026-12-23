#!/usr/bin/env bash
# Eclipse insert, 1080x1920, 6 s, silent. bash render.sh  ->  renders/nano-video/
# Stills instead: build/render 1.2 3.0 > two raw rgb24 frames on stdout.
set -euo pipefail
cd "$(dirname "$0")"; out=../../../renders/nano-video; mkdir -p build "$out"
clang++ -O3 -ffast-math -march=native -std=c++17 -pthread render.cpp -o build/render
[ "${1:-}" = build ] && exit
build/render | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv \
  -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart \
  "$out/ndch_nano_trial_eclipse_salt_flat.mp4"
