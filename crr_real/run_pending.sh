#!/bin/bash
set -e
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --methods none,adwin,hddm --out results_pending
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --methods none,adwin,hddm --out results_pending
python run_folktables.py --task coverage --state CA --train-year 2014 --test-year 2018 --out results_pending
python run_folktables.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_pending
python run_stream_csv.py --elec2 --methods adwin,hddm --out results_pending
python summarize.py results_pending
echo
echo Done. Send results_pending\summary.md and the fig7_*.png files back.
