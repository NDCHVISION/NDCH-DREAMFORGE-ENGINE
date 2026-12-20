#!/usr/bin/env bash
# final/ frames (song-timed, 24 fps) -> picture plates with the NDCH flat mark: plate_v (1080x1920) and plate_h (1920x1080)
set -e
cd /home/claude/machu
FLAT=/home/claude/ndch-dreamforge-engine/assets/brand/flat
# cream mark over the bright passages (ridge, dawn lake, sunrise, dawn outro), gold elsewhere; 80% opacity, top-right corner
BRIGHT="between(t,59.27,245.36)"
MARK="[1:v]format=rgba,colorchannelmixer=aa=0.8[g];[2:v]format=rgba,colorchannelmixer=aa=0.8[c]"
[ -s plate_raw.mp4 ] || ffmpeg -y -v error -framerate 24 -i final/f_%05d.jpg -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p plate_raw.mp4
# the frames are in plate_raw now; free their space (the disk is tight)
[ -s plate_raw.mp4 ] && rm -rf final
ffmpeg -y -v error -i plate_raw.mp4 -i $FLAT/ndch_mark_flat_gold_96.png -i $FLAT/ndch_mark_flat_cream_96.png -filter_complex "$MARK;
 [0:v][g]overlay=x=W-w-54:y=200:enable='not($BRIGHT)'[a];[a][c]overlay=x=W-w-54:y=200:enable='$BRIGHT',format=yuv420p[v]" \
 -map "[v]" -c:v libx264 -preset medium -crf 17 -r 24 plate_v.mp4
# 16:9: the vertical picture centred over a blurred, darkened, enlarged copy of itself; mark in the frame corner
ffmpeg -y -v error -i plate_raw.mp4 -i $FLAT/ndch_mark_flat_gold_96.png -i $FLAT/ndch_mark_flat_cream_96.png -filter_complex "$MARK;
 [0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080,boxblur=28:2,eq=brightness=-0.12:saturation=0.85[bg];
 [b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[p];[p][g]overlay=x=W-w-48:y=40:enable='not($BRIGHT)'[q];[q][c]overlay=x=W-w-48:y=40:enable='$BRIGHT',format=yuv420p[v]" \
 -map "[v]" -c:v libx264 -preset medium -crf 17 -r 24 plate_h.mp4
ls -la plate_v.mp4 plate_h.mp4
[ -s plate_v.mp4 ] && [ -s plate_h.mp4 ] && rm -f plate_raw.mp4
