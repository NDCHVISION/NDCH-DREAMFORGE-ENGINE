#!/bin/bash
# build.sh <season> <version>: narration -> timeline -> plates -> sound -> picture -> mux -> review copy
set -e
S=$1; V=$2; L=/home/claude/work/recall-rev/lib
cd /home/claude/work/recall$S
mkdir -p out old; [ -d vo ] && mv vo old/vo_$(date +%s); mkdir vo; cp /home/claude/work/recall-rev/vo/final/recall-s$S/*.wav vo/
python3 $L/timeline_gen.py > timeline.log
[ -f plates/pdepth10.npy ] || python3 $L/prep_plates.py > prep.log
python3 $L/audio_gen.py > audio.log
ffmpeg -y -v error -i audio_raw.wav -af "highshelf=f=6000:g=-1.5,lowshelf=f=120:g=1.5,acompressor=threshold=-18dB:ratio=2.2:attack=15:release=200,loudnorm=I=-14:TP=-2.5:LRA=9,alimiter=limit=0.69:level=disabled" -ar 48000 audio_final.wav
nice -n 5 python3 $L/render_gen.py out/s${S}_${V}_video.mp4 > render.log
ffmpeg -y -v error -i out/s${S}_${V}_video.mp4 -i audio_final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest out/s${S}_${V}.mp4
ffmpeg -y -v error -i out/s${S}_${V}.mp4 -vf scale=540:960 -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k out/s${S}_${V}_review.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/s${S}_${V}.mp4
ffmpeg -v info -i out/s${S}_${V}.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"
