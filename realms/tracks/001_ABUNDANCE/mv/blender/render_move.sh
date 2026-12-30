#!/bin/bash
cd /home/claude/abn; O=${1:-st/mv1}; n() { ls $O/*/0*.json 2>/dev/null|wc -l; }
pgrep -f "mrunner_tag" >/dev/null && { echo running $(n)/408; exit 0; }
[ $(n) -ge 408 ] && { echo complete; exit 0; }
setsid nohup bash -c ': mrunner_tag; export MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536 NMAX=24; for i in $(seq 1 60); do for q in stair:120 rope:156 walk:132; do b=${q%:*}; N=${q#*:}; while [ $(ls '$O'/$b/0*.json 2>/dev/null|wc -l) -lt $N ]; do python3 mstage.py render $b 0:$N:1 1080 4 '$O'/$b || sleep 3; done; done; break; done' >> /tmp/mrun.log 2>&1 &
echo started $(n)/408
