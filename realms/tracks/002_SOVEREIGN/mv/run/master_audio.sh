#!/usr/bin/env bash
# REALMS 002 · SOVEREIGN "I Am Sovereign": build the release audio master from the song, in one step.
#
#   bash realms/tracks/002_SOVEREIGN/mv/run/master_audio.sh            (from the repository root)
#
# 1. Core Reboot binaural mix (7.83 Hz theta, key-locked to B3; npm run freq:binaural; every check must pass).
# 2. +1.0 dB to -14 LUFS (the mix measures -15.0 with true peak -2.6 dBTP, so the peaks land near -1.6: a limiter at
#    4x oversampling is kept as a guard under -1 dBTP).
#
# Output (git-ignored, never into git; copied to the PC's Downloads\REALMS_RELEASES\002_SOVEREIGN for the render):
#   renders/realms/REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
SONG=realms/tracks/002_SOVEREIGN/songs/sovereign_e645755b_5m23.flac
OUT=renders/realms
STEM=REALMS_002_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural
mkdir -p "$OUT"
npm run -s freq:binaural -- --protocol "Core Reboot" "$SONG" --out "$OUT"
ffmpeg -y -loglevel error -i "$OUT/TEST_Core_Reboot_binaural.wav" \
  -af "aresample=192000,volume=1.0dB,alimiter=limit=0.83:attack=2:release=60:level=disabled,aresample=48000" \
  -c:a pcm_s24le -ar 48000 "$OUT/$STEM.wav"
echo "loudness:"
ffmpeg -nostats -loglevel info -i "$OUT/$STEM.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|LRA|Peak):'
sha256sum "$OUT/$STEM.wav"
