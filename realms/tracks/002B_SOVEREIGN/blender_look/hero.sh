#!/bin/bash
# the hero frame of the look test: shot 24's storm moment, frame 2 (just after the downbeat strike)
cd "$(dirname "$0")"
export BEAM0=130 CA=25 CR=7.0 CZ=0.2 MIXL=0.45 LZ=1.4 LENS=15 BOLTX=-0.2
for look in "$@"; do
  s=$(date +%s)
  blender -b -noaudio --python storm.py -- $look out/hero_$look.png 2 100 > out/hero_$look.log 2>&1
  echo "$look $(( $(date +%s) - s )) s" >> out/times.txt
done
