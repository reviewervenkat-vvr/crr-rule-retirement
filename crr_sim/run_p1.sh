cd "$(dirname "$0")"
run() { f=$1; shift; [ -f "$f" ] || "$@" >> log_p1.txt 2>&1; }
( run results_p1/HET_HET0.json env OUT=results_p1 python3 crr_p1.py HET0 20 100 20000 11
  for c in ADVa ADVb; do for d in 0 1000 2000 4000; do run results_p1/HET_${c}_d$d.json env OUT=results_p1 python3 crr_p1.py $c 1 1000 20000 $((21+d)) $d; done; done
  echo C1_DONE >> log_p1.txt ) &
( run results_p1/HET_HET1.json env OUT=results_p1 python3 crr_p1.py HET1 20 100 20000 12
  echo C2_DONE >> log_p1.txt ) &
wait
