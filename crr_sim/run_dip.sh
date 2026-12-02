cd "$(dirname "$0")"
for d in 1000 3000; do DIP_END=$d OUT=results_p1/dip/d$d python3 crr_sim.py ALT 20 500 20000 3401 0 0 0.75 >> log_dip.txt 2>&1; done
echo DIP_DONE >> log_dip.txt
