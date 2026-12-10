#!/usr/bin/env bash
# REALMS 003 · INFINITE MIND: build the release audio master from the song, in one step.
#
#   bash realms/tracks/003_INFINITE_MIND/mv/run/master_audio.sh            (from the repository root)
#
# 1. Lucid Commander binaural mix (npm run freq:binaural; every check must pass). Key detection was unclear
#    (G minor vs D# major), so the protocol base (340 Hz) is kept.
# 2. +1.6 dB to -14 LUFS. The take's peaks would then reach -0.7 dBTP, so a gentle limiter at 4x oversampling
#    holds them under -1 dBTP (measured -1.6).
# 3. The take ends on its own (a single vibraphone note), so no fade and no padding.
#
# Output (git-ignored, goes on the release realms-003, never into git):
#   renders/realms/REALMS_003_INFINITE_MIND_LucidCommander_L340-R354.5Hz_14.5Hz-beta_binaural.wav
# Measured 2026-12-09: -14.0 LUFS, LRA 7.0, peak -1.6 dBFS.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

SONG=realms/tracks/003_INFINITE_MIND/songs/infinite_mind_26a42058_4m37.flac
OUT=renders/realms
STEM=REALMS_003_INFINITE_MIND_LucidCommander_L340-R354.5Hz_14.5Hz-beta_binaural

mkdir -p "$OUT"
npm run -s freq:binaural -- --protocol "Lucid Commander" "$SONG" --out "$OUT"
cp "$OUT/TEST_Lucid_Commander_binaural.report.json" realms/tracks/003_INFINITE_MIND/binaural_lucidcommander.report.json 2>/dev/null || true
ffmpeg -y -loglevel error -i "$OUT/TEST_Lucid_Commander_binaural.wav" \
  -af "aresample=192000,volume=1.6dB,alimiter=limit=0.83:attack=2:release=60:level=disabled,aresample=48000" \
  -c:a pcm_s24le -ar 48000 "$OUT/$STEM.wav"

echo "loudness:"
ffmpeg -nostats -loglevel info -i "$OUT/$STEM.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|LRA|Peak):'
sha256sum "$OUT/$STEM.wav"
