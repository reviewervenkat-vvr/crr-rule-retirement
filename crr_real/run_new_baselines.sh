#!/bin/bash
set -e
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --methods none,adwin,hddm --out results_new
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --methods none,adwin,hddm --out results_new
python run_stream_csv.py --elec2 --methods adwin,hddm --out results_new || true
python summarize.py results_new
echo "Done. Send results_new/summary.md back."
