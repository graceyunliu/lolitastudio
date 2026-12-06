#!/bin/bash
# contact sheet + hard-cut count for each new clip
cd "$(dirname "$0")/.."
for f in media/clips/*.mp4; do b=$(basename $f .mp4); [ -f qc/${b}_sheet.jpg ] && continue
 d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
 ffmpeg -v error -y -i $f -vf "fps=8/$d,scale=200:-1,tile=8x1" -frames:v 1 qc/${b}_sheet.jpg
 cuts=$(ffmpeg -v info -i $f -vf "select='gt(scene,0.35)',showinfo" -an -f null - 2>&1 | grep -c "pts_time")
 echo "$b cuts=$cuts" >> qc/cuts.txt
done
cat qc/cuts.txt
