#!/usr/bin/env bash
# FREQ 005 full render: frames -> plates -> five cuts. Resumable (SKIP=1). Logs to r005.log.
cd /home/claude/machu
./go.sh true
PAGE="machu.html?mode=film&bpm=123.16" SKIP=1 node render.mjs final 1080 1920 24 0 280.64 1 2>&1 | grep -E "frames|ERR"
n=$(ls final | wc -l); echo "frames on disk: $n"
[ "$n" -ge 6735 ] || { echo "render incomplete"; exit 1; }
bash plates.sh
python3 finish.py --v plate_v.mp4 --h plate_h.mp4 --audio master.wav --caps /home/claude/w005/freq/tracks/005_I_PRIORITIZE_MYSELF --out cuts --fonts /home/claude/w005/assets/fonts --only youtube,vertical
python3 fastcuts.py cut3m short hook
ls -la cuts
