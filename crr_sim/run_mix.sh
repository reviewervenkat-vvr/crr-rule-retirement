#!/bin/bash
cd "$(dirname "$0")"; export OUT=results_mixture METHODS=modeA,modeB,modeM,modeMs
L=results_mixture/log.txt
python3 crr_sim.py ALT 20 500 20000 2301 0 0 0.7 >> $L 2>&1 & python3 crr_sim.py ALT 20 500 20000 2302 10000 0 0.7 >> $L 2>&1 & wait
python3 crr_sim.py N0 20 2000 20000 2101 >> $L 2>&1 & python3 crr_sim.py N0 5 2000 20000 2201 >> $L 2>&1 & wait
python3 crr_sim.py N2 20 2000 20000 2103 >> $L 2>&1 & python3 crr_sim.py N2 5 2000 20000 2203 >> $L 2>&1 & wait
python3 crr_sim.py N4 20 2000 20000 2105 >> $L 2>&1 & python3 crr_sim.py N4 5 2000 20000 2205 >> $L 2>&1 & wait
echo SIM_DONE >> $L
