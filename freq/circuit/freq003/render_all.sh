#!/usr/bin/env bash
# FREQ 003 full render (night circuit that breaks into dawn). Every page renders into final/ by song frame (24 fps).
cd /home/claude/anime3
R() { local page="$1" off="$2" a="$3" b="$4"; shift 4; echo "== $page $a-$b"; PAGE="${page}&bpm=130.95&fxoff=$off" OFFSET="$off" SKIP=1 "$@" node render.mjs final 1080 1920 24 "$a" "$b" 1 2>&1 | grep -E "frames|ERR"; }
R "chunk1.html?punch=0.3" 0 0 17.433 env TMAP="0:5.8,17.433:23.226"
R "home.html?mode=home&env=env_homeA.json&punch=0.5" 17.433 17.433 32.093
R "chunk1.html?mode=sprint&fx=0.7&punch=0.8" 32.093 32.093 44.924
R "chunk3.html?night=1&env=env_ridgeN.json&speed=4&punch=0.8" 44.924 44.924 59.586
R "lake.html?mode=night&env=env_lakeN.json" 59.586 59.586 76.08
R "under.html?mode=drop4&env=env_drop2.json&punch=0.7" 76.08 76.08 88.91
R "chunk2.html?env=env_gymB.json&tint=1.15,0.82,0.78&expo=0.92&fx=0.2&punch=0.8" 88.31 88.91 105.406
R "home.html?mode=home&env=env_homeB.json&punch=0.6" 95.606 105.406 118.693
R "chunk1.html?mode=sprint&fx=0.85&punch=1" 118.693 118.693 133.355
R "under.html?mode=drop1&env=env_drop3u.json&punch=0.7" 133.355 133.355 146.19
R "lake.html?mode=surface&env=env_surf.json" 146.19 146.19 153.52
R "chunk3.html?punch=0.6" 153.52 153.52 164.51
R "chunk3.html?env=env_drop4r.json&speed=3.2&fx=0.8&punch=1" 164.51 164.51 181.01
M=( "chunk1.html?mode=sprint|3.0" "chunk2.html?x=1|13.6" "chunk3.html?night=1|6.4" "under.html?mode=drop4&env=env_drop4.json|2.0" "home.html?mode=home&env=env_home.json|19.4" "chunk1.html?mode=sprint|8.6" "chunk2.html?x=1|15.0" "chunk3.html?x=1|7.5" "under.html?mode=drop4&env=env_drop4.json|6.0" "home.html?mode=home&env=env_home.json|20.4" "chunk1.html?mode=sprint|11.2" "chunk2.html?x=1|9.0" "chunk3.html?night=1|8.5" "under.html?mode=drop4&env=env_drop4.json|9.0" "home.html?mode=home&env=env_home.json|21.4" "chunk1.html?mode=sprint|13.0" )
for i in "${!M[@]}"; do IFS='|' read -r pg loc <<< "${M[$i]}"; s=$(python3 -c "print(181.007 + $i*0.91640)"); e=$(python3 -c "print(181.007 + ($i+1)*0.91640)"); off=$(python3 -c "print($s - $loc)")
  R "${pg}&fx=0.85&punch=1" "$off" "$s" "$e"; done
R "chunk1.html?punch=0.2" 195.4 195.67 201.2
echo ALLDONE
