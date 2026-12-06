#!/bin/bash
# runs every suite in tests/, one after another; writes /tmp/perfwork/<tag>/<suite>.out and summary.txt
TAG=$1; OUT=/tmp/perfwork/$TAG; mkdir -p $OUT; cd $HOME/mnt/lolitagc/pipeline
python3 docs/specs/perf-2026-11-29/tools/guard.py snap $OUT/guard-before.json > /dev/null
: > $OUT/summary.txt
for f in tests/test_*.py; do t=$(basename $f .py); s=$(date +%s)
  timeout 600 python3 $f > $OUT/$t.out 2>&1; e=$?
  echo "$t exit=$e $(( $(date +%s)-s ))s :: $(grep -E '[0-9]+ passed' $OUT/$t.out | tail -1) skips=$(grep -ci 'skip' $OUT/$t.out)" >> $OUT/summary.txt
done
python3 docs/specs/perf-2026-11-29/tools/guard.py snap $OUT/guard-after.json > /dev/null
python3 docs/specs/perf-2026-11-29/tools/guard.py diff $OUT/guard-before.json $OUT/guard-after.json > $OUT/guard-diff.txt 2>&1
echo DONE >> $OUT/summary.txt
