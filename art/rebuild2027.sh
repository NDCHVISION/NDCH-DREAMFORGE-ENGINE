#!/usr/bin/env bash
# rebuild2027.sh <piece> <new output folder> [scale]
# One command from this repo to a finished piece, in a folder that must not exist yet (nothing good is ever overwritten).
#   bash art/rebuild2027.sh fitting out/fitting          full size still: master, feed, story
#   bash art/rebuild2027.sh fitting out/test .1          same path at a tenth of the size, to prove it runs
#   bash art/rebuild2027.sh clearance out/clearance      full film. About 14 hours on two cores: use the farm (art/farm2027.json) instead.
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; P="$1"; [ -e "$2" ] && { echo "$2 already exists; choose a new folder"; exit 1; }
mkdir -p "$2"; O="$(cd "$2" && pwd)"; Z="${3:-1}"; W="$O/work"; bash "$R/art/mechanica/setup.sh" "$W" >/dev/null; cd "$W"
s(){ python3 -c "print(round($1*$Z/2)*2)"; }
case "$P" in
fitting|highwater|nightpress)
  python3 "$R/art/stills-2027/still.py" "$P" final "$(s 4000)" "$(s 5000)" 80 "$O/raw_final.png"
  python3 "$R/art/stills-2027/still.py" "$P" story "$(s 2160)" "$(s 3840)" 80 "$O/raw_story.png"
  python3 "$R/art/stills-2027/export.py" "$P" "$O/raw_final.png" "$O/raw_story.png" "$O" ;;
*)
  case "$P" in clearance|backstop|overburden) SPP=14;; carbon) SPP=16;; negative) SPP=10;; second_hand|the_take) SPP=8;; *) SPP=6;; esac
  python3 "$R/art/mechanica/render.py" "$P" 1080 1920 "$SPP" ren "range(-16,900)"; mkdir -p parts
  NOCAP=1 python3 "$R/art/mechanica/comp.py" "$P" range ren 0 900 "parts/clean_${P}_0000.mp4" 1920 1
  bash "$R/art/mechanica/master.sh" "$P"; python3 "$R/art/mechanica/finish2027.py" "$P" parts "$O" ;;
esac
echo "done: $O"
