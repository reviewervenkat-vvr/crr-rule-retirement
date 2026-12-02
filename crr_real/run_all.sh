#!/bin/bash
# CRR real-data experiments. Run from this folder with the virtual environment active.
set -e
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --out results_real 2>&1 | tee -a run_log.txt
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_real 2>&1 | tee -a run_log.txt
python run_stream_csv.py --elec2 --out results_real 2>&1 | tee -a run_log.txt || echo "Elec2 download failed: see README section 3"
python summarize.py results_real
echo "Done. Send results_real/summary.md, results_real/fig7_*.png and run_log.txt back."
