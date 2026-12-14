#!/bin/bash
# REALMS 002 · SOVEREIGN (photoreal): every release file from the PC render's full vertical master.
#   bash cuts.sh <dir with the _vertical.mp4>         (run where the render landed: Downloads\REALMS_RELEASES\002_SOVEREIGN)
#
# Dec 14 the files were made in the desktop's Linux VM, where a job cannot outlive one 3-minute call: the full and the
# cut3m were encoded as four segments (0-80, 80-151.1, 151.1-240, 240-end; preset veryfast, same rate) and joined
# with the concat demuxer (cut3m = the last two), audio re-muxed from the master; the Short and hook as below.
#
# The master is 62 Mbps (2.5 GB). Uploads are re-encoded at a held 16 Mbps (never under the 10 Mbps rule; a dark
# night scene would fall far below it at a plain CRF), audio passed through at -14.0 LUFS / -1.7 dBFS as mastered.
#   _vertical_youtube  full 5:23, 9:16                       YouTube Wed Dec 23, 7:00 AM CT
#   _short             4:06.4 to 4:59.6 (53.2 s, 1.5 s fade) opens on the final chorus "I am sovereign" as the lamp lifts
#   _cut3m             2:31.1 to the end (171.9 s)           from pre-chorus 2 "Breathe in, slow" through the outro
#   _hook              1:14.95 to 1:43.6 (28.65 s, 1 s fade)  chorus 1 from its first word: the lamp catches; ends on "let it burn"
set -euo pipefail
cd "$1"
M=REALMS_002_SOVEREIGN_photoreal_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural
V="$M"_vertical.mp4
enc() {   # enc <start> <length> <fade> <out>
  local st; st=$(python3 -c "print(round($2-$3,3))")
  local vf="format=yuv420p" af="anull"
  if [ "$3" != "0" ]; then vf="fade=t=out:st=$st:d=$3,format=yuv420p"; af="afade=t=out:st=$st:d=$3"; fi
  ffmpeg -v error -y -ss "$1" -i "$V" -t "$2" -map 0:v:0 -map 0:a:0 \
    -c:v libx264 -preset medium -b:v 16M -minrate 12M -maxrate 24M -bufsize 32M -profile:v high -pix_fmt yuv420p \
    -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "$vf" \
    -af "$af" -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$4"
  echo "done $4"
}
enc 0 323.04 0 "$M"_vertical_youtube.mp4
enc 246.4 53.2 1.5 "$M"_short.mp4
enc 151.1 171.94 0.5 "$M"_cut3m.mp4
enc 74.95 28.65 1.0 "$M"_hook.mp4
