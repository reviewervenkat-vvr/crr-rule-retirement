cd "$(dirname "$0")"; export OUT=results_v4 METHODS=adwin,hddm
for job in "$@"; do python3 crr_sim.py $job >> log_v4.txt 2>&1; done
