#!/bin/bash
# Stops a stuck Studio server and its launcher, then starts Studio fresh. Double-click to run.
pkill -f "MacOS/Studio" 2>/dev/null
OLD=$(/usr/sbin/lsof -ti tcp:8777 -sTCP:LISTEN 2>/dev/null)
[ -n "$OLD" ] && { kill $OLD 2>/dev/null; sleep 1.5; kill -9 $OLD 2>/dev/null; }
sleep 1
nohup "$HOME/lolitagc/Studio.app/Contents/MacOS/Studio" >/dev/null 2>&1 &
sleep 2
echo "Studio restarted. You can close this window."
