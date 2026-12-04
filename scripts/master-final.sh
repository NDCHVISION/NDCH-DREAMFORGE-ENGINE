#!/usr/bin/env bash
# Master a finished reel to the owner's release standard, in place, and refuse it if it still misses:
#   H.264 1080x1920, video 10 Mbps+ or CRF <= 18 (encoded at CRF 16), audio -14 +/- 1 LUFS, true peak <= -1 dBTP.
# The mix stage aims at -1 dBTP, but the AAC encode can overshoot (031 SAME IRON came out at -0.56),
# so this pass aims at -1.5 and re-measures the encoded file.
# Usage: scripts/master-final.sh <final.mp4>
set -euo pipefail
F="$1"; T="${F%.mp4}.mastered.mp4"
# The mix stage already masters to the standard (lib/audio/render-final-mix.ts). If the audio
# arrives within it, copy it untouched instead of a second loudnorm + AAC encode (each lossy pass
# costs a little); only the picture is re-encoded. Otherwise fall back to the two-pass loudnorm.
read -r PI PTP <<<"$(ffmpeg -nostats -hide_banner -i "$F" -af ebur128=peak=true -f null - 2>&1 | awk '/I:/{i=$2} /Peak:/{p=$2} END{print i, p}')"
if python3 -c "import sys; i,tp=float(sys.argv[1]),float(sys.argv[2]); sys.exit(0 if abs(i+14)<=0.5 and tp<=-1.0 else 1)" "$PI" "$PTP"; then
  echo "master: audio already in spec (${PI} LUFS, ${PTP} dBTP): copied, not re-encoded"
  AUDIO=(-c:a copy)
else
  echo "master: audio ${PI} LUFS, ${PTP} dBTP: re-mastering to -14 LUFS / -1.5 dBTP"
  M=$(ffmpeg -nostats -hide_banner -i "$F" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  read -r MI MTP MLRA MTH OFF <<<"$(echo "$M" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_i"],d["input_tp"],d["input_lra"],d["input_thresh"],d["target_offset"])')"
  AUDIO=(-af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true,aresample=48000" -c:a aac -b:a 256k)
fi
ffmpeg -v error -y -i "$F" -map 0:v:0 -map 0:a:0 \
  -c:v libx264 -preset slow -crf 16 -x264-params "vbv-maxrate=20000:vbv-bufsize=20000" -profile:v high -pix_fmt yuv420p \
  "${AUDIO[@]}" -movflags +faststart "$T"
VB=$(ffprobe -v error -select_streams v:0 -show_entries stream=bit_rate -of csv=p=0 "$T")
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$T")
read -r I TP <<<"$(ffmpeg -nostats -hide_banner -i "$T" -af ebur128=peak=true -f null - 2>&1 | awk '/I:/{i=$2} /Peak:/{p=$2} END{print i, p}')"
echo "master: ${WH}, video $((VB / 1000)) kbps, ${I} LUFS, true peak ${TP} dBTP"
python3 - "$VB" "$I" "$TP" "$WH" <<'PY'
import sys
vb, i, tp, wh = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
bad = []
if wh != "1080x1920": bad.append(f"resolution {wh}, want 1080x1920")
if vb < 10_000_000: print(f"master: note: video {vb/1e6:.1f} Mbps, under 10 but encoded at CRF 16, which meets the standard")
if abs(i + 14) > 1: bad.append(f"{i} LUFS, want -14 +/- 1")
if tp > -1: bad.append(f"true peak {tp} dBTP, want <= -1")
if bad:
    print("master: FAIL: " + "; ".join(bad)); sys.exit(1)
print("master: PASS")
PY
mv "$T" "$F"
