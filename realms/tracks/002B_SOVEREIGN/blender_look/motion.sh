#!/bin/bash
# motion test: shot 24's first 4 s (4:20.3-4:24.3), the downbeat strike, the beam passing, the slow push
# usage: motion.sh LOOK [first last res_pct samples]
cd "$(dirname "$0")"
export BEAM0=130 CA=25 CR=7.0 CZ=0.2 MIXL=0.45 LZ=1.4 LENS=15 BOLTX=-0.2
L=$1; A=${2:-0}; B=${3:-95}; R=${4:-50}; S=${5:-16}
mkdir -p out/m_$L
for f in $(seq $A $B); do
  o=out/m_$L/f_$(printf %04d $f).png
  [ -s $o ] && continue
  blender -b -noaudio --python storm.py -- $L $o $f $R $S > /dev/null 2>&1 || echo "frame $f failed" >> out/m_$L.err
done
echo done >> out/m_$L.done
