#!/usr/bin/env bash
# start the local page server if it isn't running, then run the given command
cd /home/claude/tracker
curl -s -o /dev/null http://127.0.0.1:8768/ || { (python3 -m http.server 8768 >/dev/null 2>&1 &); sleep 1.5; }
"$@"
