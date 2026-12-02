# CRR v1.7 additions (Priority 1 and 2 experiments)

Run from this folder with Python 3.11+, NumPy, SciPy (gcc optional for the ADWIN C core; the pure-Python port adwin_py.py is used otherwise).

| Script | What it runs | Output | Summary |
| --- | --- | --- | --- |
| run_p1.sh | restart policies, current-state false retirement, dip scenario (crr_p1.py) | results_p1/ | summ_p1.py |
| run_n4sym.sh | closed-loop N4 (crr_sim.py, FEEDBACK=<method>) | results_n4sym/ | (see Supplement S15) |
| run_p2.sh | single bets (GRID=k), sensitivity (gap, alpha, m, firing rate, healthy period), epoch budgets (GAMMA_SCHED=harm/geom), model-level ADWIN (crr_review.py, method modelADW) | results_p2/ | summ_p2.py |
| paired_tests.py, effect_sizes.py | McNemar/Wilcoxon with Holm; Newcombe CIs and rank-biserial effect sizes | results_paired_v5/ | |

Each run script skips result files that already exist, so it can be restarted after an interruption.
