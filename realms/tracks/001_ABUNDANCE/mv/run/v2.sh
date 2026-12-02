#!/bin/bash
set -e
R=/home/claude/ndch-dreamforge-engine; cd $R/remotion
export PLAYWRIGHT_BROWSERS_PATH=/home/claude/pwb
mkdir -p ../renders/realms/001_v2
CH=/home/claude/pwb/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
rnd() { npx remotion render src/index.ts $1 out/001v2_$2_master.mp4 --crf=12 --muted --overwrite --props='{"trackId":"001_ABUNDANCE"}' --browser-executable=$CH --concurrency=2 > out/001v2_$2.log 2>&1; echo "[$(date -u +%H:%M)] master $2 done"; }
STEM=REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural
WAV=../renders/realms/001_ABUNDANCE/$STEM.wav
mux() { node scripts/realms-mux.mjs 001_ABUNDANCE $1 out/001v2_$2_master.mp4 $WAV ../renders/realms/001_v2/${STEM}_$3.mp4 > out/001v2_mux_$2.log 2>&1; echo "[$(date -u +%H:%M)] mux $3 done"; }
rnd RealmsHook hook & rnd RealmsShort short & wait
mux hook hook hook & mux short short short &
rnd RealmsCut3m cut3m; wait
mux cut3m cut3m cut3m &
rnd RealmsVertical vertical; wait
mux vertical vertical vertical
cp ../renders/realms/001_v1/${STEM}_youtube.mp4 ../renders/realms/001_v2/
echo "[$(date -u +%H:%M)] ALL DONE"
