#!/bin/bash
# waits for curves.py, then runs the remaining radio measurements one after another
cd "$(dirname "$0")/.."
until grep -qE "ALLDONE|Traceback" data/work/curves.log; do sleep 2; done
grep -q ALLDONE data/work/curves.log || { echo "curves failed"; tail -3 data/work/curves.log; }
sleep 3
for s in "skirt.py skirt_strict.txt" "quad2.py quad_strict.txt" "foldscan.py foldscan.log" "longsweep.py longsweep.log"; do
  set -- $s; echo "$(date +%T) start $1"; python src/$1 > data/work/$2 2>&1 || { echo "$1 FAILED"; tail -3 data/work/$2; }; sleep 2
done
echo "$(date +%T) queue finished"
