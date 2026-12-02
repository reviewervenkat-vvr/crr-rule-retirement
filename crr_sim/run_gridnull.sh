cd "$(dirname "$0")"
export METHODS=modeA,modeB
G="0.0125,0.025,0.05,0.10,0.20,0.40"
for c in N0 N2 N4; do GRID=$G OUT=results_grid/null python3 crr_sim.py $c 20 2000 20000 4101 >> log_gridnull.txt 2>&1; done
echo NULLDONE >> log_gridnull.txt
