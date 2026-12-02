#!/bin/bash
# Follow-up to Supplement S19 (not pre-specified): no-restart variants and Mode B-R, three-rule scenario, seeds of Table 9.
cd "$(dirname "$0")"; L=results_mixture2/log0.txt
M=modeA,modeB,modeM,modeMs,modeB_noR,modeM_noR,modeMs_noR,modeBR2000,modeBR5000,modeA_noR
OUT=results_mixture2 python3 crr_rq4.py 0 500 20000 11 0.05 0.4 $M >> $L 2>&1 &
OUT=results_mixture2 python3 crr_rq4.py 10000 500 20000 12 0.05 0.4 $M >> $L 2>&1 &
wait
python3 mix_tests.py > results_mixture/mix_tests_v3.md
