#!/usr/bin/env bash
# REALMS 002B · SOVEREIGN: build the release audio master from the song, in one step.
#
#   bash realms/tracks/002B_SOVEREIGN/mv/run/master_audio.sh            (from the repository root)
#
# 1. Core Reboot binaural mix (npm run freq:binaural; every check must pass).
# 2. +1.7 dB so the whole mix (song + bed) reads -14 LUFS, true peak under -1 dBTP (DUET_ORDERS.md → Loudness).
# 3. Fade out from 7:01.1 to 7:03.4 to hide the take's cut-off ending (DUET_ORDERS.md → The ending). The orders
#    estimated 6:59, but the song map (mv/songmap.json) and the vocal stem put the end of "I am free to choose my
#    way" at 7:01.09 and the cut-off "The ocean—" at 7:03.56, so the fade starts after the line and is silent before
#    "The ocean".
# 4. Keep the song's own length (7:04.76): the picture holds the steady lamp for the last 1.4 s of silence. The full
#    videos must match the song's length for realms:qc, so the hold is 1.4 s, not 2 s.
#
# Output (git-ignored, goes on the release realms-002B, never into git):
#   renders/realms/REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural.wav
# Measured 2026-12-06: see the loudness lines this script prints (recorded in mv/RENDER.md).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

SONG=realms/tracks/002B_SOVEREIGN/songs/sovereign_159e6d2d_7m05.flac
OUT=renders/realms
STEM=REALMS_002B_SOVEREIGN_CoreReboot_L246.9-R254.8Hz_7.83Hz-theta_binaural
GAIN_DB=1.7
FADE_START=421.1   # 7:01.1, just after "I am free to choose my way" (measured end 421.088 s)
FADE_LEN=2.3       # silent by 7:03.4, before "The ocean—" at 7:03.56
TOTAL=424.76       # the song's own length; silence from 7:03.4

mkdir -p "$OUT"
npm run -s freq:binaural -- --protocol "Core Reboot" "$SONG" --out "$OUT"
ffmpeg -y -loglevel error -i "$OUT/TEST_Core_Reboot_binaural.wav" \
  -af "volume=${GAIN_DB}dB,afade=t=out:st=${FADE_START}:d=${FADE_LEN},apad=whole_dur=${TOTAL}" \
  -c:a pcm_s24le -ar 48000 "$OUT/$STEM.wav"

echo "loudness:"
ffmpeg -nostats -loglevel info -i "$OUT/$STEM.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|LRA|Peak):'
sha256sum "$OUT/$STEM.wav"
