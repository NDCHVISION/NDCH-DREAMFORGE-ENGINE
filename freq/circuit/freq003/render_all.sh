#!/usr/bin/env bash
# FREQ 003 "THE TRACKER" full render: forest -> canyon wall -> desert -> storm -> temple -> dawn dunes -> forest loop.
cd /home/claude/tracker
R() { local page="$1" off="$2" a="$3" b="$4"; shift 4; echo "== $page $a-$b"; PAGE="${page}&bpm=130.95&fxoff=$off" OFFSET="$off" SKIP=1 "$@" node render.mjs final 1080 1920 24 "$a" "$b" 1 2>&1 | grep -E "frames|ERR"; }
R "forest.html?mode=intro&env=env_fintro.json&punch=0.3" 0 0 17.433
R "forest.html?mode=move&env=env_fmove.json&punch=0.6" 17.433 17.433 32.093
R "forest.html?mode=sprint&env=env_fsprint.json&fx=0.7&punch=0.9" 32.093 32.093 44.924
R "mesa.html?mode=climb&env=env_climb.json&punch=0.7" 44.924 44.924 59.586
R "mesa.html?mode=desert&env=env_desert.json" 59.586 59.586 76.08
R "mesa.html?mode=storm&env=env_storm.json&fx=0.6&punch=1" 76.08 76.08 88.91
R "temple.html?mode=stairs&env=env_stairs.json&punch=0.6" 88.91 88.91 105.406
R "temple.html?mode=hall&env=env_hall.json&punch=0.4" 105.406 105.406 118.693
R "temple.html?mode=sanctum&env=env_sanctum.json&punch=0.8" 118.693 118.693 144.35
R "temple.html?mode=exit&env=env_exit.json" 144.35 144.35 149.85
R "mesa.html?mode=dunewalk&env=env_dwalk.json&punch=0.4" 149.85 149.85 164.51
R "mesa.html?mode=dunerun&env=env_drun.json&fx=0.8&punch=1" 164.51 164.51 181.007
M=( "forest.html?mode=sprint&env=env_fsprint.json|3.0" "mesa.html?mode=storm&env=env_storm.json|4.2" "temple.html?mode=sanctum&env=env_sanctum.json|16.0" "mesa.html?mode=dunerun&env=env_drun.json|5.0" "mesa.html?mode=climb&env=env_climb.json|7.0" "forest.html?mode=sprint&env=env_fsprint.json|7.6" "temple.html?mode=sanctum&env=env_sanctum.json|19.0" "mesa.html?mode=storm&env=env_storm.json|8.0" "temple.html?mode=stairs&env=env_stairs.json|9.0" "mesa.html?mode=dunerun&env=env_drun.json|11.0" "forest.html?mode=sprint&env=env_fsprint.json|10.8" "temple.html?mode=sanctum&env=env_sanctum.json|21.0" "mesa.html?mode=storm&env=env_storm.json|11.2" "mesa.html?mode=dunerun&env=env_drun.json|14.0" "temple.html?mode=sanctum&env=env_sanctum.json|6.0" "forest.html?mode=sprint&env=env_fsprint.json|5.4" )
for i in "${!M[@]}"; do IFS='|' read -r pg loc <<< "${M[$i]}"; s=$(python3 -c "print(181.007 + $i*0.91640)"); e=$(python3 -c "print(181.007 + ($i+1)*0.91640)"); off=$(python3 -c "print($s - $loc)")
  R "${pg}&fx=0.85&punch=1" "$off" "$s" "$e"; done
R "forest.html?mode=intro&env=env_fintro.json&punch=0.2" 201.2 195.67 201.2
echo ALLDONE
