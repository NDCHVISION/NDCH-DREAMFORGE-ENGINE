#!/bin/bash
# FREQ 004 full plates, timeboxed + resumable. Run in the foreground of a session background task.
# Usage: run_plates2.sh [seconds_budget]   (default 6900 = 1h55m). Exits 3 when the timebox ends with work left,
# 0 when both plates are concatenated (ALLDONE). Every finished 10-frame chunk is copied to D within ~30 s,
# so a container reclaim loses at most the chunks in flight.
HERE=$(cd "$(dirname "$0")" && pwd)
S=${S:-$HERE/../../renders/freq004}      # local work dir: chunks and the two ~4 GB plates
D=${D:-$S/plates_work}                    # durable mirror of finished chunks (a mounted folder survives a reboot)
PY=${PY:-python3}
cd $HERE
N=6768; CH=10; NEXP=$(( (N + CH - 1) / CH ))
DEADLINE=$(( $(date +%s) + ${1:-6900} ))
mkdir -p $D/v $D/h $S/plate_v $S/plate_h
sync_out() { local x f b; for x in v h; do for f in $S/plate_$x/chunk_*.mp4; do [ -e "$f" ] || continue; case "$f" in *.part.mp4) continue;; esac; b=$(basename $f); if [ ! -e $D/$x/$b ]; then cp $f $D/$x/$b.tmp && mv -f $D/$x/$b.tmp $D/$x/$b; fi; done; done; }
ndone() { ls $D/$1 2>/dev/null | grep -c '^chunk_.*[0-9]\.mp4$'; }
log() { echo "$(date -u +%FT%TZ) $*"; }
for a in v h; do
  if [ -e $D/plate_$a.done ] && [ -s $S/plate_$a/plate_$a.mp4 ]; then log "$a already concatenated"; continue; fi
  for f in $D/$a/chunk_*.mp4; do [ -e "$f" ] && [ ! -e $S/plate_$a/$(basename $f) ] && cp $f $S/plate_$a/; done
  rm -f $S/plate_$a/*.part.mp4 $D/$a/*.tmp
  log "$a start: $(ndone $a)/$NEXP chunks done"
  for w in 0 1; do
    F004_ASPECT=$a xvfb-run -a $PY chunkrender.py $S/plate_$a --engine engine3 --scale 0.9 --sub-cap 10 --crf 14 --chunk $CH --loop 12 --worker $w --workers 2 >> $S/plate_$a/w$w.log 2>&1 &
    sleep 5
  done
  while pgrep -f "chunkrender.py $S/plate_$a " >/dev/null; do
    sleep 30; sync_out
    if [ $(date +%s) -ge $DEADLINE ]; then
      pkill -f "chunkrender.py $S/plate_$a "; sleep 3; pkill -f Xvfb; sync_out
      log "$a timebox: $(ndone $a)/$NEXP chunks done"; exit 3
    fi
  done
  sync_out
  if [ $(ndone $a) -lt $NEXP ]; then log "$a workers exited early: $(ndone $a)/$NEXP"; tail -n 5 $S/plate_$a/w0.log $S/plate_$a/w1.log; exit 4; fi
  # The plate (~4 GB) is over the project folder's per-file limit, so it stays local; the chunks in $D are the durable copy.
  if $PY chunkrender.py $S/plate_$a --concat $S/plate_$a/plate_$a.mp4; then date -u > $D/plate_$a.done; rm -f $S/plate_$a/chunk_*.mp4; log "$a concatenated"; else log "$a concat failed"; exit 5; fi
done
log ALLDONE
