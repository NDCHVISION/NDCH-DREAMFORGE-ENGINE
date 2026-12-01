#!/bin/bash
cd /home/claude/ndch-dreamforge-engine/remotion
B=/home/claude/browsers/chrome-headless-shell/linux-134.0.6998.35/chrome-headless-shell-linux64/chrome-headless-shell
P='{"trackId":"002_SOVEREIGN"}'
for pair in "RealmsHook hook" "RealmsCut3m cut3m" "RealmsShort short" "RealmsMV full" "RealmsVertical vertical"; do
  set -- $pair
  echo "START $2 $(date +%T)"
  npx remotion render src/index.ts $1 out/002_$2_master.mp4 --muted --overwrite --crf=12 --concurrency=4 --props=$P --browser-executable=$B --log=error > out/render_$2.log 2>&1 && echo "DONE $2 $(date +%T)" || echo "FAIL $2 $(date +%T)"
done
echo ALLDONE
