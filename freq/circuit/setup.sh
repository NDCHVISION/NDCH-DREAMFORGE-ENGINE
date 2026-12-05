#!/usr/bin/env bash
# One-time setup: three.js, plus the stand-in rigs from the three.js examples (MIT).
# Mixamo characters and moves are NOT kept in git (Adobe's terms forbid redistributing the raw files);
# put the converted .glb files from the yt-freq channel's freq/mixamo/ next to scene.html.
set -euo pipefail
cd "$(dirname "$0")"
npm install --no-audit --no-fund
for m in Soldier Xbot; do
  [ -f "$m.glb" ] || curl -sfL -o "$m.glb" "https://raw.githubusercontent.com/mrdoob/three.js/r170/examples/models/gltf/$m.glb"
done
