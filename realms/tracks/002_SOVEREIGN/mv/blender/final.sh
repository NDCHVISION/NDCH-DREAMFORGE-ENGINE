#!/bin/bash
cd /home/claude/sov
for n in path_back boots front_walk gallery_1 ship_tower ship_squall door match gears_2 stair_follow $(python3 film.py list 2>/dev/null | awk 'NF==4{print $1}'); do
  [ -f fr/$n/.done ] && continue; [ -f STOP ] && exit
  python3 film.py render $n 720 0 >> final.log 2>&1 && touch fr/$n/.done
done; echo ALL >> final.log
