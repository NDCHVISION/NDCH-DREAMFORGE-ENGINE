#!/usr/bin/env bash
# Hook frames: the first 3 seconds of a render, as a contact sheet plus a static check.
#
#   bash .claude/skills/hook-lab/hook_frames.sh path/to/reel.mp4 [out_dir]
#
# Writes <out_dir>/<name>_hook_sheet.png (frames at 0, 0.5, 1, 2 and 3 s, side by side)
# and prints the SSIM between the 0.5 s and 3 s frames. SSIM 0.90 or higher means the
# opening barely changed in those 2.5 seconds: the "static card" that the hook doctor
# fails (check 2 in SKILL.md). Read-only on the input; needs ffmpeg.
set -euo pipefail

in="${1:?usage: hook_frames.sh <video> [out_dir]}"
out="${2:-$(dirname "$in")}"
[ -f "$in" ] || { echo "no such file: $in" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is required" >&2; exit 1; }
mkdir -p "$out"

name="$(basename "${in%.*}")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

i=0
for t in 0 0.5 1 2 3; do
  ffmpeg -v error -ss "$t" -i "$in" -frames:v 1 -vf "scale=360:-2" "$tmp/f$i.png"
  i=$((i + 1))
done

ffmpeg -v error -y -i "$tmp/f0.png" -i "$tmp/f1.png" -i "$tmp/f2.png" -i "$tmp/f3.png" -i "$tmp/f4.png" \
  -filter_complex "[0][1][2][3][4]hstack=inputs=5" "$out/${name}_hook_sheet.png"

ssim="$(ffmpeg -v info -i "$tmp/f1.png" -i "$tmp/f4.png" -lavfi ssim -f null - 2>&1 \
  | sed -n 's/.*All:\([0-9.]*\).*/\1/p' | tail -1)"

echo "sheet : $out/${name}_hook_sheet.png  (0 s | 0.5 s | 1 s | 2 s | 3 s)"
echo "ssim  : 0.5 s vs 3 s = ${ssim:-unknown}"
if [ -n "$ssim" ] && awk -v s="$ssim" 'BEGIN { exit !(s >= 0.90) }'; then
  echo "result: STATIC. The opening barely moves before 3 s. Fix the hook before posting."
  exit 2
fi
echo "result: moving"
