#!/bin/bash
# Picture detail check (Grace, Dec 22): catches a step that blurs the picture before anyone watches.
# Measures fine detail (mean Sobel edge strength, lower 70% of the frame so burned-in text doesn't count,
# 2 frames a second, scaled to 720 wide) and compares a file with the file it was made from.
#
#   tools/detail_check.sh BEFORE.mp4 AFTER.mp4          one step (text overlay, grade, export): AFTER keeps >= 95%
#   tools/detail_check.sh --takes CUT.mp4 TAKE1 TAKE2...   a cut against its source takes: CUT keeps >= 80% of their median
#   --min 0.9   to set another bar
# Prints each median, the ratio and PASS or FAIL; exits 1 on FAIL.
HERE="$(cd "$(dirname "$0")" && pwd)"
FF="$HERE/ffmpeg"; [ -x "$FF" ] && "$FF" -version >/dev/null 2>&1 || FF=ffmpeg
MODE=step; MIN=""
[ "$1" = "--takes" ] && { MODE=takes; shift; }
if [ "$1" = "--min" ]; then MIN="$2"; shift 2; fi
detail(){ "$FF" -nostdin -v error -i "$1" -vf "fps=2,crop=iw:ih*0.7:0:ih*0.3,scale=720:-2,format=gray,sobel,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - 2>&1 \
  | grep -o "YAVG=[0-9.]*" | cut -d= -f2 | sort -n | awk '{a[NR]=$1}END{if(NR==0)print "0";else print a[int((NR+1)/2)]}'; }
if [ "$MODE" = step ]; then
  [ -z "$MIN" ] && MIN=0.95
  A=$(detail "$1"); B=$(detail "$2"); REF="$1"; OUT="$2"
else
  [ -z "$MIN" ] && MIN=0.80
  OUT="$1"; shift; vals=""
  for t in "$@"; do vals="$vals $(detail "$t")"; done
  A=$(echo $vals | tr ' ' '\n' | sort -n | awk '{a[NR]=$1}END{print a[int((NR+1)/2)]}'); B=$(detail "$OUT"); REF="takes (median of $# )"
fi
R=$(awk -v a="$A" -v b="$B" 'BEGIN{ if(a==0){print 0}else{printf "%.3f", b/a} }')
V=$(awk -v r="$R" -v m="$MIN" 'BEGIN{print (r>=m)?"PASS":"FAIL"}')
echo "detail  $REF: $A   $OUT: $B   kept: $R (bar $MIN)  $V"
[ "$V" = PASS ]
