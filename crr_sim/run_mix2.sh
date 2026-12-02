#!/bin/bash
cd "$(dirname "$0")"; L=results_mixture/log.txt
# (originally waited here for run_mix.sh to finish; not needed when run on its own)
OUT=results_mixture python3 crr_rq4.py 0 500 20000 11 0.05 0.4 modeA,modeB,modeM,modeMs >> $L 2>&1 &
OUT=results_mixture python3 crr_rq4.py 10000 500 20000 12 0.05 0.4 modeA,modeB,modeM,modeMs >> $L 2>&1 &
wait
METHODS=modeA,modeB,modeM,modeMs OUT=results_mixture python3 crr_het.py HET1 20 100 20000 12 >> $L 2>&1
echo ALL_DONE >> $L
