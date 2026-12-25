#!/bin/bash
cd /c/data/src/qmx_birdies; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
until grep -qE "ALLDONE|Traceback" data/curves.log; do sleep 3; done
cat data/curves.log
one(){ python phasors.py build $1 > data/model_$1.txt 2>&1; python cancel_comb.py $1 > data/cancel_$1.txt 2>&1; }
one 60m & one 40m & one 15m & wait
one 30m & one 20m & one 17m & wait
for b in 60m 40m 30m 20m 17m 15m; do cat data/model_$b.txt data/cancel_$b.txt; done
