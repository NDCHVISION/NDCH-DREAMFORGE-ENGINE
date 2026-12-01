#!/bin/bash
set -e
R=/home/claude/ndch-dreamforge-engine; cd $R/remotion
export PLAYWRIGHT_BROWSERS_PATH=/home/claude/pwb
npm run realms:prep -- ../realms/tracks/001_ABUNDANCE > out/001_prep.log 2>&1
grep -o '"start": *147[.0-9]*' public/realms/001_ABUNDANCE/song.json | head -2
CH=/home/claude/pwb/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/index.ts RealmsCut3m out/001_cut3m_master.mp4 --crf=12 --muted --overwrite --props='{"trackId":"001_ABUNDANCE"}' --browser-executable=$CH --concurrency=2 > out/001_cut3m.log 2>&1
echo "[$(date -u +%H:%M)] master cut3m done"
STEM=REALMS_001_ABUNDANCE_DreamForge_L293.7-R302.7Hz_9Hz-alpha_binaural
node scripts/realms-mux.mjs 001_ABUNDANCE cut3m out/001_cut3m_master.mp4 ../renders/realms/001_ABUNDANCE/$STEM.wav ../renders/realms/001_v1/${STEM}_cut3m.mp4 > out/001_mux_cut3m.log 2>&1
echo "[$(date -u +%H:%M)] mux cut3m done"
