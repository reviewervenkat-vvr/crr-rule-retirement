cd "$(dirname "$0")"
# (originally waited here for run_n4sym.sh to finish; not needed when run on its own)
run() { f=$1; shift; [ -f "$f" ] || "$@" >> log_p2.txt 2>&1; }
A=(); B=()
# chain 1: fixed bets + sensitivity (crr_sim)
(
for k in 0.05 0.10 0.20 0.40; do D=results_p2/fixed/k$k
  run $D/p0.70/ALT_m20_nu0.json env METHODS=modeA,modeB GRID=$k OUT=$D/p0.70 python3 crr_sim.py ALT 20 500 40000 3301 0 0 0.70
  run $D/p0.77/ALT_m20_nu0.json env METHODS=modeA,modeB GRID=$k OUT=$D/p0.77 python3 crr_sim.py ALT 20 500 40000 3301 0 0 0.77
  run $D/p0.70/ALT_m20_nu10000.json env METHODS=modeA,modeB GRID=$k OUT=$D/p0.70 python3 crr_sim.py ALT 20 500 20000 3302 10000 0 0.70
  run $D/null/N0_m20.json env METHODS=modeA,modeB GRID=$k OUT=$D/null python3 crr_sim.py N0 20 2000 20000 4101
done
S=results_p2/sens
for p in 0.795 0.785 0.75; do run $S/gap/p$p/ALT_m20_nu0.json env METHODS=modeA,modeB OUT=$S/gap/p$p python3 crr_sim.py ALT 20 500 40000 3301 0 0 $p; done
for a in 0.01 0.10; do
  run $S/alpha/a$a/p0.77/ALT_m20_nu0.json env METHODS=modeA,modeB ALPHA=$a OUT=$S/alpha/a$a/p0.77 python3 crr_sim.py ALT 20 500 40000 3301 0 0 0.77
  run $S/alpha/a$a/p0.70/ALT_m20_nu10000.json env METHODS=modeA,modeB ALPHA=$a OUT=$S/alpha/a$a/p0.70 python3 crr_sim.py ALT 20 500 20000 3302 10000 0 0.70
done
echo P2A_DONE >> log_p2.txt ) &
# chain 2: rules, firing rate, healthy period, budgets, model-level
(
S=results_p2/sens
for m in 5 50; do
  run $S/m/m$m/ALT_m${m}_nu0.json env METHODS=modeA,modeB OUT=$S/m/m$m python3 crr_sim.py ALT $m 500 20000 3301 0 0 0.70
  run $S/m/m$m/ALT_m${m}_nu10000.json env METHODS=modeA,modeB OUT=$S/m/m$m python3 crr_sim.py ALT $m 500 20000 3302 10000 0 0.70
done
for j in 6 9; do
  run $S/rate/r$j/ALT_m20_nu0.json env METHODS=modeA,modeB OUT=$S/rate/r$j python3 crr_sim.py ALT 20 500 20000 3301 0 $j 0.70
  run $S/rate/r$j/ALT_m20_nu10000.json env METHODS=modeA,modeB OUT=$S/rate/r$j python3 crr_sim.py ALT 20 500 20000 3302 10000 $j 0.70
done
run $S/healthy/ALT_m20_nu2000.json env METHODS=modeA,modeB OUT=$S/healthy python3 crr_sim.py ALT 20 500 22000 3303 2000 0 0.70
run $S/healthy/ALT_m20_nu30000.json env METHODS=modeA,modeB OUT=$S/healthy python3 crr_sim.py ALT 20 500 50000 3304 30000 0 0.70
for g in harm geom; do
  run results_p2/budget/$g/REV_nu0_a0.05_k0.4_none-modeA-modeB.json env GAMMA_SCHED=$g OUT=results_p2/budget/$g python3 crr_review.py 0 500 20000 11 0.05 0.4 none,modeA,modeB
  run results_p2/budget/$g/REV_nu10000_a0.05_k0.4_none-modeA-modeB.json env GAMMA_SCHED=$g OUT=results_p2/budget/$g python3 crr_review.py 10000 500 20000 12 0.05 0.4 none,modeA,modeB
  run results_p2/budget/$g/HET_HET1.json env GAMMA_SCHED=$g METHODS=modeA,modeB OUT=results_p2/budget/$g python3 crr_p1.py HET1 20 100 20000 12
done
for nu in 0 10000 20000; do
  run results_p2/model/REV_nu${nu}_a0.05_k0.4_none-modelADW.json env OUT=results_p2/model python3 crr_review.py $nu 500 20000 $((11+nu/10000)) 0.05 0.4 none,modelADW
done
echo P2B_DONE >> log_p2.txt ) &
wait
