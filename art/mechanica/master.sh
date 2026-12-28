#!/usr/bin/env bash
# master.sh <film> : score to -14 LUFS, true peak under -1 dBTP
set -euo pipefail; S="$(cd "$(dirname "$0")" && pwd)"; N="$1"; if grep -q "^def score" "$S/films/$N.py"; then PYTHONPATH="$S:$S/films" python3 "$S/score2027.py" "$N"; else python3 "$S/snd.py" "$N"; fi
C="acompressor=threshold=-20dB:ratio=2:attack=25:release=260:makeup=1"; G=0; T=${SCORE_T:-30}
for i in 1 2 3; do
ffmpeg -y -loglevel error -stream_loop 1 -i "${N}_raw.wav" -af "$C,volume=${G}dB,aresample=192000,alimiter=limit=${LIM:-0.72}:attack=4:release=90:level=false,aresample=48000,atrim=${T}:$((2*T)),asetpts=PTS-STARTPTS" -c:a pcm_s24le "${N}.wav"
L=$(ffmpeg -hide_banner -i "${N}.wav" -af ebur128=peak=true -f null - 2>&1 | awk '/^ +I:/{v=$2} END{print v}'); G=$(python3 -c "print(round($G-14-($L),2))"); done
ffmpeg -hide_banner -i "${N}.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):" | tr -s ' \n' ' '; echo
