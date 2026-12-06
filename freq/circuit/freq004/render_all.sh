#!/usr/bin/env bash
# FREQ 004 full render: every world page renders straight into final/ by song frame index (24 fps).
cd /home/claude/anime
R() { local page="$1" off="$2" a="$3" b="$4"; shift 4; echo "== $page $a-$b"; PAGE="$page" OFFSET="$off" SKIP=1 "$@" node render.mjs final 1080 1920 24 "$a" "$b" 1 2>&1 | grep -E "frames|ERR"; }
E=225.6
R "chunk1.html?punch=0.4" 0 0 22.568 env TMAP="0:0,7.161:7.742,14.865:15.484,22.568:23.226"
R "chunk2.html?punch=0.6&fxoff=22.568" 22.568 22.568 39.67
R "chunk3.html?punch=0.8&fxoff=39.67" 39.67 39.67 50.713
R "lake.html?mode=arrive&env=env_lake.json&punch=0.4&fxoff=50.713" 50.713 50.713 68.787
R "under.html?mode=under1&env=env_under1.json&fxoff=68.787" 68.787 68.787 84.194
R "under.html?mode=drop1&env=env_drop1.json&punch=0.6&fxoff=84.194" 84.194 84.194 99.6
R "lake.html?mode=surface&env=env_surface.json&fxoff=99.6" 99.6 99.6 107.303
R "home.html?mode=home&env=env_home.json&punch=0.5&fxoff=107.303" 107.303 107.303 130.413
R "chunk1.html?mode=sprint&fx=0.7&punch=0.8&fxoff=130.413" 130.413 130.413 145.82
R "chunk2.html?tint=1.15,0.82,0.78&expo=0.92&fx=0.25&punch=0.8&fxoff=145.82" 145.82 145.82 161.226
R "chunk3.html?env=env_drop3.json&speed=3.6&fx=0.75&punch=0.8&fxoff=161.226" 161.226 161.226 176.633
R "lake.html?mode=night&env=env_night.json&fxoff=176.633" 176.633 176.633 192.04
R "under.html?mode=drop4&env=env_drop4.json&punch=0.7&fxoff=192.04" 192.04 192.04 203.593
R "under.html?mode=hold&env=env_hold.json&fxoff=203.593" 203.593 203.593 207.446
# montage on the last drop: a cut every half bar across the worlds (page, local start)
M=( "chunk1.html?mode=sprint|4.0" "chunk2.html?|13.6" "chunk3.html?|6.4" "under.html?mode=drop4&env=env_drop4.json|3.0" "home.html?mode=home&env=env_home.json|19.4" "chunk1.html?mode=sprint|9.7" "chunk2.html?|15.0" "home.html?mode=home&env=env_home.json|20.4" )
for i in "${!M[@]}"; do IFS='|' read -r pg loc <<< "${M[$i]}"; s=$(python3 -c "print(207.446 + $i*0.96290)"); e=$(python3 -c "print(207.446 + ($i+1)*0.96290)"); off=$(python3 -c "print($s - $loc)")
  R "${pg}&fx=0.85&punch=1&fxoff=$off" "$off" "$s" "$e"; done
R "home.html?mode=outro&env=env_outro.json&fxoff=215.149" 215.149 215.149 222.852
R "chunk1.html?punch=0.2&fxoff=225.6" 225.6 222.852 $E
echo ALLDONE
