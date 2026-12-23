while pgrep -f go34.sh >/dev/null; do sleep 2; done
python3 cut35.py
ffmpeg -v error -y -i /home/claude/work/seq/035_BACKWASH_ndch_reel.mp4 -i surf.wav -filter_complex "[0:a]aresample=48000[a];[a][1:a]amix=2:duration=first:normalize=0,alimiter=limit=0.84:level=0[o]" -map "[o]" -c:a pcm_s16le mix35.wav
ffmpeg -v error -y -i plate35.mp4 -i mix35.wav -vf "ass=c35.ass:fontsdir=/home/claude/work/seq/fonts" -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 13M -maxrate 17M -bufsize 26M -pix_fmt yuv420p -c:a aac -b:a 320k v35a.mp4
ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 v35a.mp4; echo DONE
