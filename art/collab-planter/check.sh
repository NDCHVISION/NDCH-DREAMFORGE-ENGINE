#!/bin/bash
# check.sh <film.mp4>: the hub's gate, motion, loudness and a small copy for Gemini
cd /home/claude/pl; F=$(realpath $1); cd /home/claude/ndch-dreamforge-engine
npm run -s release:gate -- $F --srt /home/claude/pl/collab.srt --words /home/claude/pl/collab.words.json --spec /home/claude/pl/gate_spec.json --out /home/claude/pl/gate_report.json 2>&1 | grep -v "waived: "; python3 scripts/motion_profile.py $F | tail -3; cd /home/claude/pl
ffmpeg -hide_banner -nostats -i $F -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2; ffprobe -v error -show_entries stream=codec_name,width,height,bit_rate -of csv=p=0 $F; sha256sum $F | cut -c1-16
