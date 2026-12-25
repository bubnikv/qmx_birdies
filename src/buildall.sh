#!/bin/bash
cd "$(dirname "$0")/.."; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
until grep -qE "ALLDONE|Traceback" data/work/curves.log; do sleep 3; done
cat data/work/curves.log
one(){ python src/phasors.py build $1 > data/work/model_$1.txt 2>&1; python src/cancel_comb.py $1 > data/work/cancel_$1.txt 2>&1; }
one 60m & one 40m & one 15m & wait
one 30m & one 20m & one 17m & wait
for b in 60m 40m 30m 20m 17m 15m; do cat data/work/model_$b.txt data/work/cancel_$b.txt; done
