#!/bin/bash
# keep the final render going; safe to call again, skips finished frames
cd /home/claude/abn; pgrep -f "door.py render 0:202:1 1080" >/dev/null && { echo running; exit 0; }
setsid nohup bash -c 'export MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=65536 NMAX=4; for i in $(seq 1 90); do python3 door.py render 0:202:1 1080 16 st/final; [ $(ls st/final/0*.json 2>/dev/null | wc -l) -ge 202 ] && break; sleep 3; done' >> /tmp/final.log 2>&1 &
echo started
