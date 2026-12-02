cd "$(dirname "$0")"
export METHODS=modeA,modeB
for G in "0.05,0.10,0.20,0.40" "0.0125,0.025,0.05,0.10,0.20,0.40"; do
  tag=$(echo $G | tr ',' '_')
  for p in 0.79 0.78 0.77 0.76 0.70; do
    GRID=$G OUT=results_grid/g$tag/p$p python3 crr_sim.py ALT 20 500 40000 3301 0 0 $p >> log_grid.txt 2>&1
  done
  GRID=$G OUT=results_grid/g$tag/p0.70 python3 crr_sim.py ALT 20 500 20000 3302 10000 0 0.70 >> log_grid.txt 2>&1
done
echo GRIDDONE >> log_grid.txt
