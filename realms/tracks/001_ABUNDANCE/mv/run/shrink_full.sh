#!/bin/bash
# Re-encode a full-length upload MP4 to ~9 Mbps H.264 (TV range, BT.709) with the audio stream copied untouched.
# Used for Abundance 001 youtube and vertical so each fits a chat attachment (~346 MB); QC stays READY.
# Usage: shrink_full.sh <in.mp4> <out.mp4>
ffmpeg -v error -y -i "$1" -map 0 -c:v libx264 -preset slow -b:v 9M -maxrate 12M -bufsize 24M -profile:v high \
  -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart "$2"
