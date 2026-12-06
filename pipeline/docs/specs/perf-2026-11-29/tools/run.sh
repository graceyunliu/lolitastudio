#!/bin/bash
# run.sh TAG suite...   (foreground; prints one line per suite)
TAG=$1; shift; OUT=/tmp/perfwork/$TAG; mkdir -p $OUT; cd $HOME/mnt/lolitagc/pipeline
for t in "$@"; do s=$(date +%s); timeout 170 python3 tests/$t.py > $OUT/$t.out 2>&1; e=$?
  echo "$t exit=$e $(( $(date +%s)-s ))s :: $(grep -E 'passed' $OUT/$t.out | tail -1 | cut -c1-60) $(grep '^FAIL' $OUT/$t.out | cut -c1-90 | head -3 | tr '\n' '|')"; done
