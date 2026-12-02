cd "$(dirname "$0")"
true
run() { f=$1; shift; [ -f "$f" ] || "$@" >> log_n4.txt 2>&1; }
for m in 20 5; do s=$([ $m = 20 ] && echo 2105 || echo 2205)
  (for k in modeA modeB binom binomB ph; do run results_n4sym/$k/N4_m$m.json env METHODS=$k FEEDBACK=$k OUT=results_n4sym/$k python3 crr_sim.py N4 $m 2000 20000 $s; done) &
  (for k in phT binomT cs adwin hddm; do run results_n4sym/$k/N4_m$m.json env METHODS=$k FEEDBACK=$k OUT=results_n4sym/$k python3 crr_sim.py N4 $m 2000 20000 $s; done) &
  wait
done
echo N4_DONE >> log_n4.txt
