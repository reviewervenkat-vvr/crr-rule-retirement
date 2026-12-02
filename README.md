# Certified Rule Retirement (CRR): code, configurations and results

This repository accompanies the paper

> V. Venkataramanan, *Certified Rule Retirement: Anytime-Valid, Rule-Level Monitoring of Precision Degradation in Knowledge-Based Decision Systems*, submitted to Knowledge-Based Systems.

It contains the simulator and monitors, the real-data pipeline, the raw result files behind every table and figure, and the figure scripts.

## Contents

| Folder | What it holds |
| --- | --- |
| `crr_sim/` | Synthetic study: rule-base generator, CRR Mode A, Mode B-F, Mode B-R and the change-time mixture, all baselines, run scripts (`run_*.sh`), summary scripts (`summ_*.py`) and raw results (`results_*/`, JSON). Also the regenerated census results (`results_income_regen/`, `results_cov_regen/`, `results_census_extra/`). |
| `crr_real/` | Real-data pipeline: census streams through folktables (ACS PUMS: California 2014 and 2018, Texas 2018), Elec2 through River, the expert-rule case study and the horizon runs. Windows `.bat` and Linux `.sh` launchers. |
| `README.pdf`, `REPRODUCE.pdf` | PDF copies of this file and of `REPRODUCE.md`, for readers without a Markdown viewer. |
| `figures/` | Figures 1–7 of the paper as vector PDF and 600-dpi PNG, and the script for Fig. 2. |

## Requirements

Python 3.11 or later. Main packages: NumPy, SciPy, pandas, matplotlib, folktables 0.0.12, River 0.27.0 (see `crr_real/requirements.txt`; the exact environments used are in `crr_sim/environment-*.txt`).

```
pip install -r crr_real/requirements.txt
```

The ADWIN detector has an optional C core (`crr_sim/adwin.c`); without a C compiler the pure-Python port `adwin_py.py` is used and gives the same results (`check_adwin_port.py`).

## Reproducing the results

**`REPRODUCE.md` lists, for every table and figure of the paper and its supplement, the result files, the exact command and the summary script.** The notes below are a general overview.

Synthetic study (Linux or macOS shell, from `crr_sim/`). The simulator is called as

```
python3 crr_sim.py CELL M R T SEED     # e.g. python3 crr_sim.py N0 20 2000 20000 4101
```

and writes one JSON file per run with its seed and settings. The `run_*.sh` scripts are the batches used for the paper; `summ_*.py` turn the JSON files in `results_*/` into the tables. Each run script skips result files that already exist, so it can be restarted after an interruption. `README_experiments.md` lists the further runs (restart policies, single bets, sensitivity, epoch budgets, model-level detector, paired tests).

Real-data experiments (from `crr_real/`; they download public data, so run them on a machine with internet access):

```
run_regen.bat        (Windows; regenerates the census and Elec2 files used in the paper)
python summarize.py results_income_regen   # Table 11 and Fig. 6
python summarize.py results_cov_regen      # Table 12 and Fig. 7
```

`README_expert.txt`, `README_horizon.txt` and `README_census_extra.txt` describe the expert-rule case study (Supplement S22), the horizon runs (Supplement S23) and the extra census runs.

Each simulation result file records the seed and settings it was produced with, so a run can be repeated from its JSON file; the census pipeline uses the seeds set in its run scripts. Summary files (`summary_*.json`) are derived from the run files.

## Data

No data are redistributed here. The census experiments download the public American Community Survey PUMS 1-year person files through folktables; Elec2 is loaded through River. The synthetic study uses no external data.

## Citation

See `CITATION.cff`. Please cite the paper and the archived release.

## License

MIT License (see `LICENSE`).
