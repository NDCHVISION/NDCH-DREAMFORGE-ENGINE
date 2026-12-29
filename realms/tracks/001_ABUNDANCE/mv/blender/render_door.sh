#!/bin/bash
# keep the final render going; safe to call again, skips finished frames
cd /home/claude/abn; pgrep -f "door.py render 0:202:1 1080" >/dev/null && { echo running; exit 0; }
setsid nohup bash -c 'for i in 1 2 3 4 5 6; do python3 door.py render 0:202:1 1080 16 st/final; [ $(ls st/final/0*.json 2>/dev/null | wc -l) -ge 202 ] && break; sleep 3; done' >> /tmp/final.log 2>&1 &
echo started
