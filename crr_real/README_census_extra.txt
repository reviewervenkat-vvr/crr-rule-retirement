CRR census extra experiments
============================
Files: run_census_extra.py, summ_extra.py, run_census_extra.bat.
Copy all three into your crr_real folder (the one with run_folktables.py and the data folder).
They only add new files; nothing existing is changed.

Experiment 1 (tight floors): each rule's floor is set at its exact precision in the stream pool
(margin 0), or one point below it (margin 0.01). On the null stream the data never shift, so
almost every retirement is false. 4 census cells x 2 margins, plus margin 0 on the usual shifting
stream: 12 runs of 100 replications. Methods: no maintenance, Mode A, Mode B-F, betting CS,
binomial (Bonferroni).

Experiment 2 (finer bet grid): the published floors and streams, with the bet grid
{0.0125, 0.025, 0.05, 0.10, 0.20, 0.40}. 4 census cells, D2a (100 runs) and D2b (20 orders).
Methods: no maintenance, Mode A, Mode B-F.

Rule bases, floors (experiment 2) and random draws are the same as in the published runs
(seed 2026), so the results compare directly with Tables 12-14.
