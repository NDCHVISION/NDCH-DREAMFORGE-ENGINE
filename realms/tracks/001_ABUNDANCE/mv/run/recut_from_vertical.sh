#!/bin/bash
# Re-cut a vertical Short or hook from the full-length vertical file when the released cut isn't at hand.
# Used 2026-12-08 for REALMS 001: _short = 210.3 s for 53.2 s (1.5 s fade), _hook = 222.1 s for 16.2 s (0.8 s fade).
# Usage: recut_from_vertical.sh <vertical.mp4> <start_s> <length_s> <fade_s> <out.mp4>
in="$1"; ss="$2"; len="$3"; fd="$4"; out="$5"
st=$(python3 -c "print(round($len-$fd,3))")
ffmpeg -v error -y -ss "$ss" -i "$in" -t "$len" -map 0:v:0 -map 0:a:0 \
  -c:v libx264 -preset veryfast -crf 18 -profile:v high -pix_fmt yuv420p \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -vf "fade=t=out:st=$st:d=$fd" -af "afade=t=out:st=$st:d=$fd" \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$out"
