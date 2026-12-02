cd "$(dirname "$0")"
export METHODS=adwin,hddm
(
for m in 20 5; do b=$([ $m = 20 ] && echo 410 || echo 420); i=1
  for c in N0 N1 N2 N3 N4; do OUT=results_v5 python3 crr_sim.py $c $m 2000 20000 $b$i >> log_v5.txt 2>&1; i=$((i+1)); done
done
OUT=results_v5 python3 crr_sim.py ALT 20 500 20000 4301 0 0 0.7 >> log_v5.txt 2>&1
OUT=results_v5 python3 crr_sim.py ALT 20 500 20000 4302 10000 0 0.7 >> log_v5.txt 2>&1
echo A_DONE >> log_v5.txt ) &
(
OUT=results_v5 python3 crr_rq4.py 0 500 20000 11 0.05 0.4 none,adwin,hddm >> log_v5.txt 2>&1
OUT=results_v5 python3 crr_rq4.py 10000 500 20000 12 0.05 0.4 none,adwin,hddm >> log_v5.txt 2>&1
OUT=results_het_v5 python3 crr_het.py HET0 20 100 20000 11 >> log_v5.txt 2>&1
OUT=results_het_v5 python3 crr_het.py HET1 20 100 20000 12 >> log_v5.txt 2>&1
for c in ADVa ADVb; do for d in 0 1000 2000 4000; do s=$((21+d)); OUT=results_het_v5 python3 crr_het.py $c 1 1000 20000 $s $d >> log_v5.txt 2>&1; done; done
unset METHODS
OUT=results_paired_v5 python3 crr_sim.py ALT 20 500 20000 2301 0 0 0.7 >> log_v5.txt 2>&1
OUT=results_paired_v5 python3 crr_sim.py ALT 20 500 20000 2302 10000 0 0.7 >> log_v5.txt 2>&1
echo B_DONE >> log_v5.txt ) &
wait
