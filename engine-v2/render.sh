#!/bin/bash
# One command per REALMS release on the standard engine (V2); V1 stays behind --engine v1 until REALMS 001/002 ship.
#
#   bash engine-v2/render.sh 001_ABUNDANCE                 # everything: prep, both picture masters, five cuts, QC
#   bash engine-v2/render.sh 001_ABUNDANCE youtube|vertical|cut3m|short|hook   # one cut (renders its master if missing)
#   bash engine-v2/render.sh 001_ABUNDANCE --engine v1     # the Remotion pipeline (remotion/scripts/realms-render.sh)
#
# Env: WORKERS (default 2 parallel render processes), SUBCAP (motion-blur subframes cap, default 12).
# Output: renders/realms_v2/<NNN>/<stem>_<role>.mp4, qc_v2.json. Needs the binaural WAV there (see README.md).
set -euo pipefail
track=${1:?usage: bash engine-v2/render.sh <NNN_NAME> [role|--engine v1]}
arg=${2:-all}
root=$(cd "$(dirname "$0")/.." && pwd)
if [ "$arg" = "--engine" ]; then
  [ "${3:-v2}" = v1 ] || { echo "engines: v1, v2"; exit 1; }
  cd "$root/remotion" && exec bash scripts/realms-render.sh "$track"
fi
nnn=${track%%_*}; work="$root/renders/realms_v2/$nnn"; v2="$root/engine-v2"
workers=${WORKERS:-2}; subcap=${SUBCAP:-12}
python3 "$v2/realms/realms_v2.py" prep "$track"
master() {   # $1 = vertical | youtube
  local aspect=9:16; [ "$1" = youtube ] && aspect=16:9
  [ -f "$work/pic_$1.mp4" ] && return 0
  local pids=()
  for ((w = 0; w < workers; w++)); do
    (cd "$v2" && DFE_ASPECT=$aspect xvfb-run -a -s "-screen 0 64x64x24" python3 chunkrender.py "$work/chunks_$1" \
       --episode "$work/episode.json" --env "$work/prep/env.json" --sub-cap "$subcap" --crf 14 \
       --worker $w --workers "$workers" >> "$work/render_$1.log" 2>&1) & pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p"; done
  (cd "$v2" && python3 chunkrender.py "$work/chunks_$1" --concat "$work/pic_$1.mp4")
}
roles=(youtube vertical cut3m short hook); [ "$arg" != all ] && roles=("$arg")
for r in "${roles[@]}"; do
  if [ "$r" = youtube ]; then master youtube; else master vertical; fi
  python3 "$v2/realms/realms_v2.py" finish "$track" "$r"
done
python3 "$v2/realms/realms_v2.py" qc "$track"
