#!/bin/bash
set -e
cd /home/claude/ndch-dreamforge-engine/remotion
CHS=/home/claude/chs/chrome-headless-shell/linux-134.0.6998.35/chrome-headless-shell-linux64/chrome-headless-shell
P='{"trackId":"004_GENESIS"}'
STEM=REALMS_004_GENESIS_DreamForge_L285-R294Hz_9Hz-alpha_binaural
MIX=../renders/realms/$STEM.wav
OUT=../renders/realms/004_v2
mkdir -p $OUT
date
npx remotion render src/index.ts RealmsShort out/004_short_master.mp4 --crf=12 --muted --overwrite --concurrency=3 --browser-executable=$CHS --props="$P" --log=error
date
npx remotion render src/index.ts RealmsVertical out/004_vertical_master.mp4 --crf=12 --muted --overwrite --concurrency=3 --browser-executable=$CHS --props="$P" --log=error
date
npx remotion render src/index.ts RealmsMV out/004_full_master.mp4 --crf=12 --muted --overwrite --concurrency=3 --browser-executable=$CHS --props="$P" --log=error
date
node scripts/realms-mux.mjs 004_GENESIS full out/004_full_master.mp4 $MIX $OUT/${STEM}_youtube.mp4
node scripts/realms-mux.mjs 004_GENESIS vertical out/004_vertical_master.mp4 $MIX $OUT/${STEM}_vertical.mp4
node scripts/realms-mux.mjs 004_GENESIS cut3m out/004_vertical_master.mp4 $MIX $OUT/${STEM}_cut3m.mp4
node scripts/realms-mux.mjs 004_GENESIS short out/004_short_master.mp4 $MIX $OUT/${STEM}_short.mp4
date
echo RENDER_DONE
