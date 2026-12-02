# Reproducing the tables and figures

This file maps every table and figure of the paper and its supplement to the result files that hold its numbers and to the command that produces them. Paths are relative to the repository root.

Three things to know first:

- **Numbering.** Some file and script names use the numbering of earlier drafts (for example `fig4_fwer_v2.pdf` is Fig. 3 of the paper, and census figures are written as `fig7_<shift>.pdf`). The tables below give the current numbers. The READMEs inside `crr_sim/` and `crr_real/` also refer to earlier table numbers; where they differ, this file is correct.
- **Synthetic runs are exact.** Every synthetic result file stores its cell, number of rules, replications, horizon, seed and settings. Rerunning a command below with the current code reproduces the stored file exactly; this was checked for `N0_m5` (Table 7), `RQ4_nu0_a0.05_k0.4` (Table 9) and `RQ5_CONC` (Table 10).
- **Census runs depend on downloaded data.** The census experiments download the ACS PUMS files through folktables, and use seed 2026 by default. The environment used for the published files is recorded in `crr_sim/environment-windows-rerun*.txt`.

Commands for the synthetic study are run from `crr_sim/` (Linux or macOS; on Windows use Git Bash or WSL). Commands for the census study are run from `crr_real/`. `OUT` sets the output folder and `METHODS` restricts the methods run.

Run times below are for one core of a laptop and are approximate.

## Main article

### Tables 1–6

Tables 1 (positioning of methods), 2 (notation), 3 (guarantees), 4 (monitoring modes), 5 (data sources) and 6 (baselines) are descriptive and contain no computed results.

### Table 7 and Fig. 3: false-retirement rate (FWER) in the null cells

Result files: `crr_sim/results_v2/N{0,1,2,3,4}_m{5,20}.json`.

```
export OUT=results_v2 METHODS=modeA,modeB,binom,binomB,ph,phT,binomT,cs
python3 crr_sim.py N0 5 2000 20000 2201      # N1..N4 with m = 5: seeds 2202..2205
python3 crr_sim.py N0 20 2000 20000 2101     # N1..N4 with m = 20: seeds 2102..2105
```

Each cell takes about 2 minutes (m = 5) to 6 minutes (m = 20). The FWER of a method is `methods.<method>.runs_with_false / R`, with a Clopper–Pearson interval. The size-matched thresholds of Page–Hinkley and of the binomial test are read from `results/tuned.json` (Page–Hinkley 45.7; binomial level 1.5 × 10⁻⁴). They were tuned on separate N0 replications with m = 20 recorded by `python3 calib.py N0 20 2000 20000 9101` in `results/calib_N0_m20.json`. The Page–Hinkley threshold is the 95% quantile of the largest statistic per run. The binomial level is the largest value whose false-retirement rate does not exceed 0.05 (Supplement S3).

Fig. 3: `python3 figs_v2.py` (first panel, written as `fig4_fwer_v2.pdf`).

The ADWIN and HDDM-A rows of Supplement Table S3.1 come from `results_v5/` (seeds 4101–4105 and 4201–4205; `run_v5.sh`). `results_v4/` is an earlier run made before an HDDM-A correction and is not used.

### Table 8 and Fig. 4: firings to retirement of the failing rule

Result files: `crr_sim/results_v2/ALT_m20_nu0.json` and `ALT_m20_nu10000.json`. The ADWIN and HDDM-A rows come from `crr_sim/results_v5/ALT_m20_nu*.json`.

```
export OUT=results_v2 METHODS=modeA,modeB,binom,binomB,ph,phT,binomT,cs
python3 crr_sim.py ALT 20 500 20000 2301 0 0 0.7        # change at the start
python3 crr_sim.py ALT 20 500 20000 2302 10000 0 0.7    # change after 10,000 steps
OUT=results_v5 METHODS=adwin,hddm python3 crr_sim.py ALT 20 500 20000 4301 0 0 0.7
OUT=results_v5 METHODS=adwin,hddm python3 crr_sim.py ALT 20 500 20000 4302 10000 0 0.7
```

The proportion retired is `methods.<method>.detect / R`, and the delays are in `methods.<method>.delays`.

Fig. 4: `python3 figs_v3.py` (written as `fig5_delay_v3.pdf`).

### Table 9 and Fig. 5: decision quality with three failing rules

Result files: `crr_sim/results_v3/RQ4_nu0_a0.05_k0.4.json` and `RQ4_nu10000_a0.05_k0.4.json`. The ADWIN and HDDM-A rows come from `crr_sim/results_v5/RQ4_nu*_a0.05_k0.4_none-adwin-hddm.json`.

```
OUT=results_v3 python3 crr_rq4.py 0 500 20000 11 0.05 0.4
OUT=results_v3 python3 crr_rq4.py 10000 500 20000 12 0.05 0.4
OUT=results_v5 python3 crr_rq4.py 0 500 20000 11 0.05 0.4 none,adwin,hddm
OUT=results_v5 python3 crr_rq4.py 10000 500 20000 12 0.05 0.4 none,adwin,hddm
python3 summ_rq4.py         # writes results_v3/summary_rq4.json
python3 summ_rq4_v5.py      # writes results_v5/summary_rq4.json (ADWIN, HDDM-A)
```

Each run takes about 2 minutes.

Fig. 5: `python3 fig6.py` (reads `results_v3/RQ4_*`; written as `fig6_survival.pdf`).

### Table 10: input diagnostic

Result files: `crr_sim/results_v3/RQ5_N3d.json` (cell N3′), `RQ5_CONC.json` and `RQ5_BOTH.json`. `results_v3/summary_rq5.json` collects the table's values.

```
OUT=results_v3 python3 crr_rq5.py N3d 300 12000 21
OUT=results_v3 python3 crr_rq5.py CONC 300 12000 21
OUT=results_v3 python3 crr_rq5.py BOTH 300 12000 21
```

Each run takes under a minute. For each method, the file gives the retirements (`n_true` justified out of `n_ret`), the runs with a false retirement (`runs_with_false`, of which `runs_with_false_prechange` came before the change) and the justified retirements accompanied by an input alarm (`label_true_input`). Recall is `n_true / (3 × R)`.

### Table 11 and Fig. 6: census income task

Result files: `crr_sim/results_income_regen/folktables_CA2014_CA2018.json` and `folktables_CA2018_TX2018.json`. To regenerate them, run `run_regen.bat` (first part), or:

```
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --out results_income_regen
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_income_regen
python summarize.py results_income_regen
```

`summarize.py` prints the table rows (D2a) and draws Fig. 6, written as `fig7_CA2014_CA2018.pdf` (panel a) and `fig7_CA2018_TX2018.pdf` (panel b). To redraw the figure from the stored files without rerunning, use `python summarize.py ../crr_sim/results_income_regen`.

### Table 12 and Fig. 7: census coverage task and Elec2

Result files: `crr_sim/results_cov_regen/folktables_coverage_*.json` for the census coverage task and `stream_elec2.json` for Elec2. To regenerate them, run the second part of `run_regen.bat`:

```
python run_folktables.py --task coverage --state CA --train-year 2014 --test-year 2018 --out results_cov_regen
python run_folktables.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_cov_regen
python run_stream_csv.py --elec2 --out results_cov_regen
python summarize.py results_cov_regen
```

Fig. 7 is written as `fig7_coverage_CA2014_CA2018.pdf`.

The Mode B-R and α = 0.2 rerun reported in Section 6.5 is Supplement S23.

### Figs. 1 and 2

- Fig. 1: `python3 crr_sim/fig1.py` (seed 7; it also writes `results_v3/fig1.json` with the alarm steps quoted in the caption).
- Fig. 2 (architecture diagram): `python3 figures/fig2_architecture.py`.

The final figure files submitted with the paper are in `figures/`.

### Numbers quoted in the text

- **Runtime (Section 4.4, Supplement S25.3):** `python3 runtime.py`, which writes `results_v3/runtime.json`.
- **Positive-log-growth boundaries (Section 7.2):** `python3 growth_boundaries.py`.

## Supplement

| Section | Result files (under `crr_sim/` unless stated) | Produced by | Summarized by |
| --- | --- | --- | --- |
| S1 | none (definitions) | — | — |
| S2 Sensitivity to α and c | `results_v3/RQ4_nu*_a0.01_*`, `*_a0.1_*`, `*_k0.2_*` (seeds 13–18) | `crr_rq4.py NU 300 20000 SEED ALPHA KMAX modeA,modeB` | `summ_rq4.py` |
| S3 Extended synthetic results | `results_v2/`, `results_v5/` | as Tables 7–8; `run_v5.sh` | `figs_v2.py`, `figs_v3.py` |
| S4 Census income rule bases and floors | `results_income_regen/` | as Table 11 | `crr_real/summarize.py` (rule table) |
| S5 Heterogeneous rule regions | `results_het/` (CRR and baselines), `results_het_v5/` (ADWIN, HDDM-A) | `OUT=results_het python3 crr_het.py HET0 20 100 20000 11` (HET1: seed 12; ADVa/ADVb: `crr_het.py ADVa 1 1000 20000 21+Δ Δ`, Δ ∈ {0, 1000, 2000, 4000}); ADWIN and HDDM-A: `run_v5.sh` | `summ_het.py`, `summ_het_v5.py`, `summ_het_perbase.py` |
| S6 Census coverage rule bases and floors | `results_cov_regen/` | as Table 12 | `crr_real/summarize.py` |
| S7 Paired tests | `results_paired_v5/ALT_m20_nu*.json` (seeds 2301, 2302, all methods) | `run_v5.sh` | `paired_tests.py`, `effect_sizes.py`, `rmst.py` (S7.5) |
| S8 Matched baselines and whole-system error | `results_rev/` | `crr_review.py`, `run_rev.sh` | `summ_rev.py` |
| S9 Finer bet grid | `results_grid/` | `run_grid.sh`, `run_gridnull.sh` (`GRID=` sets the bets) | `summ_grid.py` |
| S10 Restart policies, current-state scoring | `results_p1/` (including `dip/`) | `crr_p1.py`, `run_p1.sh`, `run_dip.sh` | `summ_p1.py` |
| S11 Closed-loop cell N4 | `results_n4sym/<method>/` (seeds 2105, 2205) | `run_n4sym.sh` (`FEEDBACK=<method>`) | values read from the files |
| S12 Single bets | `results_p2/fixed/` | `run_p2.sh` (`GRID=k`) | `summ_p2.py` |
| S13 Further sensitivity | `results_p2/sens/` | `run_p2.sh` | `summ_p2.py` |
| S14 Epoch-budget schedules | `results_p2/budget/` | `run_p2.sh` (`GAMMA_SCHED=harm` or `geom`) | `summ_p2.py` |
| S15 Model-level detector | `results_p2/model/` | `run_p2.sh` (`crr_review.py ... none,modelADW`) | `summ_p2.py` |
| S16 Positive-log-growth boundaries | census JSON files | — | `growth_boundaries.py [census JSON files]` |
| S17 Horizon expiry, Mode B-F and Mode B-R | `results_horizon/` | `crr_horizon.py`, `run_horizon.sh` (`NB=` horizon, `RENEW=1` for Mode B-R) | `summ_horizon.py` |
| S18 Census floors at observed precision, finer grid on census | `results_census_extra/` | `crr_real/run_census_extra.bat` | `crr_real/summ_extra.py` |
| S19 Change-time mixture | `results_mixture/`, `results_mixture2/`; census: `results_mixture/census*/` | `run_mix.sh`, `run_mix2.sh`, `run_mix3.sh`; census: `crr_real/run_census_mix.bat`, `run_census_mix2.bat` | `mix_tests.py`, `mix_tests_es.py`, `crr_real/summ_mix.py`. The design written before the runs is in `results_mixture/PREREGISTRATION_S19.md`. |
| S20 Average-precision contract | `results_mixture/ALT_m20_nu*.json` | — | `avg_contract.py`, `thm2_mc.py` |
| S21 Delayed and selective labels | `results_ext/`, `results_ext2/` | `crr_ext.py` with `run_ext.sh`; `crr_ext2.py` with `run_ext2.sh` (`DELAY`, `DELAY_MODE`, `SELECT`, `AUDIT_Q`) | `summ_ext.py`, `summ_ext2.py` |
| S22 Expert-written rule base | `crr_real/results_expert/` | `crr_real/run_expert.bat` (`run_expert_rules.py`) | `crr_real/summ_expert.py`, `crr_real/mk_s22.py` |
| S23 Census horizon and α | `crr_real/results_horizon/results_horizon_a0.05/`, `results_horizon_a0.2/` | `crr_real/run_census_horizon.bat` (`run_census_horizon.py`, horizon 3,000) | `crr_real/summarize.py` |
| S24 Proofs | none | — | — |
| S25 Full text; Tables S25.1 (configuration) and S25.4 (guide) | none (descriptive) | — | — |
| Table S25.2 Heterogeneous regions | as S5 | as S5 | `summ_het.py`, `summ_het_v5.py` |
| Table S25.3 D2b natural census streams | `results_income_regen/` (`D2b` entries) | as Table 11 | `crr_real/summarize.py` (D2b table) |

Folders not listed above (`results/` other than `tuned.json`, `results_v4/`, `results_het_v4/`, `results_paired/`) hold earlier runs that the paper no longer uses. They are kept for completeness.
