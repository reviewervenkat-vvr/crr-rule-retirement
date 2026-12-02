# CRR real-data experiments (Section 5.3.5)

This package runs Certified Rule Retirement (CRR) and the baselines of the synthetic study
on real tabular streams. Run it on your own computer, because it downloads public data.

## 1. Install (once)

Python 3.10 or newer.

```
python -m venv crr_env
crr_env\Scripts\activate          (Windows)
source crr_env/bin/activate       (macOS / Linux)
pip install -r requirements.txt
```

## 2. Check that the pipeline works (no download, about 30 seconds)

```
python run_folktables.py --mock --R 20 --T 40000 --R2b 3 --out results_mock
python summarize.py results_mock
```

The mock data are synthetic stand-ins with ACS-like columns. Never report them.

## 3. Run the real experiments

Windows: double-click `run_all.bat`, or run it from a terminal.
macOS / Linux: `bash run_all.sh`.

This runs, in order:

| Step | Command | What it does | Download | Time (rough) |
|---|---|---|---|---|
| 1 | `run_folktables.py --state CA --train-year 2014 --test-year 2018` | D2a and D2b, temporal shift in California | about 1 GB of ACS files for two years | 20–60 min |
| 2 | `run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018` | D2a and D2b, geographic shift | one more state-year | 20–60 min |
| 3 | `run_stream_csv.py --elec2` | Elec2, alarm counts only | small | 1–2 min |
| 4 | `summarize.py results_real` | writes `results_real/summary.md` and `fig7_*.png/.pdf` | — | seconds |

If a Folktables download fails, the U.S. Census site may have moved the files. Check the
folktables project page for the current instructions, then run the command again.
If the river download of Elec2 fails, download Elec2 as a CSV (for example the
"electricity" data set on OpenML) and run:

```
python run_stream_csv.py --csv electricity.csv --label class --cat day --drop date --tag elec2
```

### Drift-locality benchmark (Aguiar and Cano)

I could not check the file format of this benchmark, so it is not run automatically.
Export any stream from it as a CSV in time order, with a binary label column, then run:

```
python run_stream_csv.py --csv locality_stream.csv --label <label column> --tag locality
```

This gives alarm counts only. Exact per-rule ground truth would need the generator's
region definitions; that is listed as [pending] in Table 3 of the paper.

## 4. What to send back

Send these files:

- `results_real/summary.md` (all tables)
- `results_real/fig7_*.png` and `results_real/fig7_*.pdf`
- `run_log.txt` (macOS/Linux) or the console output (Windows), in case a step failed
- the `results_real/*.json` files, if you can (they contain the raw logs)

The tables will go into Section 5.3.5 and Table 3 as they are, with no editing of numbers.

## 5. Design (matches Section 5.1 of the paper)

- **Task.** ACSIncome: income above $50,000. Features AGEP, COW, SCHL, MAR, OCCP, POBP,
  RELP and WKHP. SEX and RAC1P are excluded from the rule antecedents.
- **Splits.** File A: 40% train, 20% validation, 20% reference, 20% stream pool.
  File B: 50% stream pool, 50% reference. All splits are disjoint and seeded (`--seed 2026`).
- **Rule learner.** An ordered decision list (sequential covering, CN2-style). Each rule has at
  most three literals (x <= t, x > t, or x == v) and covers at least 3% of the training data.
  There are at most 15 rules, plus an unmonitored default rule.
- **Floors.** Clopper–Pearson lower bound (95%) on the validation precision of each rule's
  first-match region, minus 0.02, clipped to [0.50, 0.95]. Floor option (a): kept at restarts.
- **D2a.** 100 replications of 100,000 steps. Records are drawn with replacement from pool A
  before the switch at step 50,000 and from pool B after it. The precision of each rule is exact
  for this constructed stream, so every retirement is graded false or justified by Definition 1.
- **D2b.** 20 random orders. Every record of pool A appears once, then every record of pool B.
  Reference labels come from the disjoint reference splits: below floor, at or above floor, or
  ambiguous (the 95% Clopper–Pearson interval contains the floor).
- **Methods.** CRR Mode A; CRR Mode B-F (horizon equal to the stream length); the betting
  confidence sequence; binomial window tests (Bonferroni over rules); Page–Hinkley with River
  defaults; and, marked *, the binomial and Page–Hinkley thresholds tuned on the synthetic N0
  cell. These thresholds are not size-matched on the real data and are labelled that way.
- **Elec2.** The first 10% of records train the rules, the next 10% set the floors, and the
  remaining 80% are monitored in their original order. Only alarm counts and timings are
  reported, because there is no rule-level ground truth.

## Files

- `rules.py`: learner, floors, membership, restart sets
- `crr_engine.py`: CRR and baselines, vectorised over replications, with exact or reference truth
- `run_folktables.py`: D2a and D2b
- `run_stream_csv.py`: Elec2, the benchmark, or any CSV stream
- `summarize.py`: tables and Fig. 7

## Pending runs for the revision (run_pending.bat)

One script runs everything still needed for the KBS revision:

1. ADWIN and HDDM-A on both census shifts (CA 2014 -> 2018 and CA 2018 -> TX 2018) and Elec2.
2. A second real task, ACSPublicCoverage (`--task coverage`): public health coverage for adults
   under 65 with income below $30,000. Sex, race and disability indicators are excluded from
   rule antecedents. All methods are run on both shifts.

    cd <this folder>
    crr_env\Scripts\activate
    run_pending.bat

Results go to results_pending\summary.md. Test the pipeline first with
`python run_folktables.py --mock --task coverage --R 10 --T 20000 --R2b 3`.
