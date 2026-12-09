#!/bin/bash
# Render the five REALMS picture masters for one track (muted; realms-mux.mjs adds the binaural mix).
#
#   cd remotion && bash scripts/realms-render.sh 004_GENESIS [path/to/chrome-headless-shell]
#
# Run `npm run realms:prep -- 004` (repo root) or `npm run realms:prep -- ../realms/tracks/004_GENESIS` (here) first.
# Settings as used for the REALMS renders: --crf=12 --concurrency=4 --muted (CONCURRENCY=<n> for a machine with fewer cores). When Remotion's own Chrome download is
# unreachable, install the fallback from README.md (npx @puppeteer/browsers install chrome-headless-shell@134.0.6998.35)
# and pass its path as the second argument. Writes out/<NNN>_<role>_master.mp4 and out/render_<role>.log.
set -u
id=${1:?usage: bash scripts/realms-render.sh <NNN_NAME> [chrome-headless-shell]}
browser=${2:-}
nnn=${id%%_*}
props="{\"trackId\":\"$id\"}"
extra=()
[ -n "$browser" ] && extra+=("--browser-executable=$browser")
mkdir -p out
status=0
for pair in "RealmsHook hook" "RealmsCut3m cut3m" "RealmsShort short" "RealmsMV full" "RealmsVertical vertical"; do
  set -- $pair
  echo "START $2 $(date +%T)"
  if npx remotion render src/index.ts "$1" "out/${nnn}_$2_master.mp4" --muted --overwrite --crf=12 --concurrency="${CONCURRENCY:-4}" \
      --props="$props" "${extra[@]}" --log=error > "out/render_$2.log" 2>&1; then
    echo "DONE $2 $(date +%T)"
  else
    echo "FAIL $2 $(date +%T) (see out/render_$2.log)"; status=1
  fi
done
exit $status
