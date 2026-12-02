cd "$(dirname "$0")"
run() { f=$1; shift; [ -f "$f" ] || "$@" >> log_v5.txt 2>&1; }
export METHODS=adwin,hddm
(
run results_v5/N3_m20.json env OUT=results_v5 python3 crr_sim.py N3 20 2000 20000 4104
run results_v5/N4_m20.json env OUT=results_v5 python3 crr_sim.py N4 20 2000 20000 4105
i=1; for c in N0 N1 N2 N3 N4; do run results_v5/${c}_m5.json env OUT=results_v5 python3 crr_sim.py $c 5 2000 20000 420$i; i=$((i+1)); done
run results_v5/ALT_m20_nu0.json env OUT=results_v5 python3 crr_sim.py ALT 20 500 20000 4301 0 0 0.7
run results_v5/ALT_m20_nu10000.json env OUT=results_v5 python3 crr_sim.py ALT 20 500 20000 4302 10000 0 0.7
echo A_DONE >> log_v5.txt ) &
(
run results_het_v5/HET_HET1.json env OUT=results_het_v5 python3 crr_het.py HET1 20 100 20000 12
for c in ADVa ADVb; do for d in 0 1000 2000 4000; do s=$((21+d)); run results_het_v5/HET_${c}_d$d.json env OUT=results_het_v5 python3 crr_het.py $c 1 1000 20000 $s $d; done; done
unset METHODS
run results_paired_v5/ALT_m20_nu0.json env -u METHODS OUT=results_paired_v5 python3 crr_sim.py ALT 20 500 20000 2301 0 0 0.7
run results_paired_v5/ALT_m20_nu10000.json env -u METHODS OUT=results_paired_v5 python3 crr_sim.py ALT 20 500 20000 2302 10000 0 0.7
echo B_DONE >> log_v5.txt ) &
wait
