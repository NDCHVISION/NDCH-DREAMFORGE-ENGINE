#!/bin/bash
set -e
R=/home/claude/ndch-dreamforge-engine; cd $R
export PLAYWRIGHT_BROWSERS_PATH=/home/claude/pwb
L=$R/renders/animate/001_ABUNDANCE/plates
echo "[$(date -u +%H:%M)] plates start"
node .claude/skills/animate/scripts/plate.mjs renders/animate/001_ABUNDANCE $L/plate_16x9.mp4 --format 16:9 > $L/log169.txt 2>&1
echo "[$(date -u +%H:%M)] 16x9 done"
node .claude/skills/animate/scripts/plate.mjs renders/animate/001_ABUNDANCE $L/plate_9x16.mp4 --format 9:16 > $L/log916.txt 2>&1
echo "[$(date -u +%H:%M)] 9x16 done"
cd remotion
npm run realms:prep -- ../realms/tracks/001_ABUNDANCE > out/001_prep.log 2>&1
echo "[$(date -u +%H:%M)] prep done"
CH=/home/claude/pwb/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
rnd() { npx remotion render src/index.ts $1 out/001_$2_master.mp4 --crf=12 --muted --overwrite --props='{"trackId":"001_ABUNDANCE"}' --browser-executable=$CH --concurrency=2 > out/001_$2.log 2>&1; echo "[$(date -u +%H:%M)] master $2 done"; }
STEM=REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural
WAV=../renders/realms/001_ABUNDANCE/$STEM.wav
mux() { node scripts/realms-mux.mjs 001_ABUNDANCE $1 out/001_$2_master.mp4 $WAV ../renders/realms/001_v1/${STEM}_$3.mp4 > out/001_mux_$2.log 2>&1; echo "[$(date -u +%H:%M)] mux $3 done"; }
rnd RealmsHook hook & rnd RealmsCut3m cut3m & wait
mux hook hook hook & mux cut3m cut3m cut3m &
rnd RealmsShort short; wait
mux short short short &
rnd RealmsMV full & rnd RealmsVertical vertical & wait; wait
mux full full youtube & mux vertical vertical vertical & wait
echo "[$(date -u +%H:%M)] ALL DONE"
