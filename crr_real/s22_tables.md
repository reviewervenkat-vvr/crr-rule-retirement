**Table S22.1.** Expert rules: floor τ (validation split of file A), number of validation inputs routed to the rule, share of inputs and exact precision π in stream pools A and B, and the reference-split label after the switch used to grade D2b. Status: decays = at or above the floor in pool A and below it in pool B; healthy = at or above in both; weak = below in both.

| Cell | Rule | τ | Validation n | Share A | π A | Share B | π B | Reference label B | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CA 2014 → CA 2018 | E0 Pregnancy Medicaid | 0.500 | 645 | 0.020 | 0.375 | 0.020 | 0.442 | below | weak |
| CA 2014 → CA 2018 | E1 Children's Medicaid and CHIP | 0.500 | 4,049 | 0.137 | 0.352 | 0.142 | 0.377 | below | weak |
| CA 2014 → CA 2018 | E2 VA health care, low income | 0.542 | 461 | 0.015 | 0.592 | 0.011 | 0.679 | above | healthy |
| CA 2014 → CA 2018 | E3 Non-citizen exclusion | 0.713 | 5,677 | 0.186 | 0.750 | 0.163 | 0.647 | below | decays |
| CA 2014 → CA 2018 | E4 Expansion adult, not working | 0.500 | 7,235 | 0.241 | 0.395 | 0.257 | 0.466 | below | weak |
| CA 2014 → CA 2018 | E5 Expansion adult, unemployed | 0.500 | 1,675 | 0.053 | 0.346 | 0.038 | 0.459 | ambiguous | weak |
| CA 2014 → CA 2018 | E6 Expansion adult, working poor | 0.500 | 5,213 | 0.169 | 0.223 | 0.167 | 0.316 | below | weak |
| CA 2014 → CA 2018 | E7 Employed above the limit | 0.843 | 4,470 | 0.144 | 0.868 | 0.166 | 0.779 | below | decays |
| CA 2018 → TX 2018 | E0 Pregnancy Medicaid | 0.500 | 540 | 0.020 | 0.456 | 0.024 | 0.230 | below | weak |
| CA 2018 → TX 2018 | E1 Children's Medicaid and CHIP | 0.500 | 3,946 | 0.145 | 0.367 | 0.153 | 0.282 | below | weak |
| CA 2018 → TX 2018 | E2 VA health care, low income | 0.604 | 301 | 0.011 | 0.747 | 0.016 | 0.515 | below | decays |
| CA 2018 → TX 2018 | E3 Non-citizen exclusion | 0.614 | 4,449 | 0.163 | 0.650 | 0.126 | 0.916 | above | healthy |
| CA 2018 → TX 2018 | E4 Expansion adult, not working | 0.500 | 7,185 | 0.254 | 0.462 | 0.267 | 0.273 | below | weak |
| CA 2018 → TX 2018 | E5 Expansion adult, unemployed | 0.500 | 1,026 | 0.039 | 0.462 | 0.031 | 0.159 | below | weak |
| CA 2018 → TX 2018 | E6 Expansion adult, working poor | 0.500 | 4,613 | 0.165 | 0.309 | 0.167 | 0.093 | below | weak |
| CA 2018 → TX 2018 | E7 Employed above the limit | 0.743 | 4,677 | 0.167 | 0.779 | 0.182 | 0.925 | above | healthy |

**Table S22.2.** D2a, resampled streams (100 replications of 100,000 steps; switch at step 50,000). False runs: share of runs with at least one false retirement (95% Clopper–Pearson interval). Retirements: justified / false. Before: retirements before the switch (all justified for CRR, since the weak rules were below their floors in pool A). EE: mean excess errors per run (95% bootstrap interval).

| Cell | Method | False runs | Retirements | Before | EE |
| --- | --- | --- | --- | --- | --- |
| CA 2014 → CA 2018 | No maintenance | 0.000 \[0.000, 0.036\] | 0 / 0 | 0 | 9,216.8 \[9,210.9, 9,222.7\] |
| CA 2014 → CA 2018 | CRR Mode A | 0.000 \[0.000, 0.036\] | 696 / 0 | 500 | 1,037.5 \[1,012.0, 1,063.4\] |
| CA 2014 → CA 2018 | CRR Mode B-F | 0.000 \[0.000, 0.036\] | 700 / 0 | 500 | 466.3 \[452.7, 480.1\] |
| CA 2014 → CA 2018 | Betting CS \[10\] | 0.000 \[0.000, 0.036\] | 500 / 0 | 499 | 1,365.0 \[1,356.1, 1,373.9\] |
| CA 2014 → CA 2018 | Binomial, Bonferroni | 0.080 \[0.035, 0.152\] | 693 / 8 | 508 | 192.8 \[182.3, 202.8\] |
| CA 2014 → CA 2018 | Page–Hinkley, default | 0.180 \[0.110, 0.269\] | 287 / 18 | 101 | 7,727.2 \[7,473.7, 7,969.7\] |
| CA 2014 → CA 2018 | Page–Hinkley\* | 0.270 \[0.186, 0.368\] | 303 / 28 | 133 | 7,362.8 \[7,088.2, 7,637.5\] |
| CA 2014 → CA 2018 | ADWIN (default) | 0.000 \[0.000, 0.036\] | 200 / 0 | 0 | 8,785.4 \[8,779.2, 8,792.1\] |
| CA 2018 → TX 2018 | No maintenance | 0.000 \[0.000, 0.036\] | 0 / 0 | 0 | 12,139.9 \[12,133.4, 12,146.6\] |
| CA 2018 → TX 2018 | CRR Mode A | 0.000 \[0.000, 0.036\] | 561 / 0 | 384 | 312.5 \[302.0, 323.4\] |
| CA 2018 → TX 2018 | CRR Mode B-F | 0.000 \[0.000, 0.036\] | 536 / 0 | 313 | 497.0 \[486.1, 508.3\] |
| CA 2018 → TX 2018 | Betting CS \[10\] | 0.000 \[0.000, 0.036\] | 500 / 0 | 342 | 513.5 \[487.0, 539.7\] |
| CA 2018 → TX 2018 | Binomial, Bonferroni | 0.010 \[0.000, 0.054\] | 581 / 1 | 403 | 265.1 \[247.8, 284.6\] |
| CA 2018 → TX 2018 | Page–Hinkley, default | 0.400 \[0.303, 0.503\] | 600 / 52 | 160 | 3,151.5 \[3,072.0, 3,222.9\] |
| CA 2018 → TX 2018 | Page–Hinkley\* | 0.480 \[0.379, 0.582\] | 600 / 65 | 210 | 2,988.8 \[2,899.6, 3,068.1\] |
| CA 2018 → TX 2018 | ADWIN (default) | 0.000 \[0.000, 0.036\] | 600 / 0 | 0 | 3,511.6 \[3,496.0, 3,527.8\] |

**Table S22.3.** D2a, share of the 100 runs in which each method retired each rule before / after the switch. Bold: rules that decay in the cell; italic: healthy controls, for which every retirement is false.

| Cell | Method | E0 | E1 | E2 | E3 | E4 | E5 | E6 | E7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CA 2014 → CA 2018 | CRR Mode A | 1.00 / 0.00 | 1.00 / 0.00 | *0.00 / 0.00* | **0.00 / 0.97** | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 | **0.00 / 0.99** |
| CA 2014 → CA 2018 | CRR Mode B-F | 1.00 / 0.00 | 1.00 / 0.00 | *0.00 / 0.00* | **0.00 / 1.00** | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 | **0.00 / 1.00** |
| CA 2014 → CA 2018 | Betting CS \[10\] | 0.99 / 0.01 | 1.00 / 0.00 | *0.00 / 0.00* | **0.00 / 0.00** | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 | **0.00 / 0.00** |
| CA 2014 → CA 2018 | Binomial, Bonferroni | 1.00 / 0.00 | 1.00 / 0.00 | *0.01 / 0.00* | **0.05 / 0.95** | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 | **0.02 / 0.98** |
| CA 2014 → CA 2018 | Page–Hinkley, default | 0.00 / 0.00 | 0.18 / 0.03 | *0.00 / 0.00* | **0.18 / 0.82** | 0.51 / 0.19 | 0.02 / 0.00 | 0.12 / 0.00 | **0.00 / 1.00** |
| CA 2014 → CA 2018 | Page–Hinkley\* | 0.00 / 0.00 | 0.23 / 0.06 | *0.00 / 0.00* | **0.26 / 0.74** | 0.65 / 0.20 | 0.02 / 0.00 | 0.15 / 0.00 | **0.02 / 0.98** |
| CA 2014 → CA 2018 | ADWIN (default) | 0.00 / 0.00 | 0.00 / 0.00 | *0.00 / 0.00* | **0.00 / 1.00** | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | **0.00 / 1.00** |
| CA 2018 → TX 2018 | CRR Mode A | 0.27 / 0.73 | 1.00 / 0.00 | **0.00 / 0.61** | *0.00 / 0.00* | 1.00 / 0.00 | 0.57 / 0.43 | 1.00 / 0.00 | *0.00 / 0.00* |
| CA 2018 → TX 2018 | CRR Mode B-F | 0.02 / 0.98 | 1.00 / 0.00 | **0.00 / 0.36** | *0.00 / 0.00* | 1.00 / 0.00 | 0.11 / 0.89 | 1.00 / 0.00 | *0.00 / 0.00* |
| CA 2018 → TX 2018 | Betting CS \[10\] | 0.18 / 0.82 | 1.00 / 0.00 | **0.00 / 0.00** | *0.00 / 0.00* | 1.00 / 0.00 | 0.24 / 0.76 | 1.00 / 0.00 | *0.00 / 0.00* |
| CA 2018 → TX 2018 | Binomial, Bonferroni | 0.41 / 0.59 | 1.00 / 0.00 | **0.00 / 0.81** | *0.01 / 0.00* | 1.00 / 0.00 | 0.61 / 0.39 | 1.00 / 0.00 | *0.00 / 0.00* |
| CA 2018 → TX 2018 | Page–Hinkley, default | 0.00 / 1.00 | 0.24 / 0.76 | **0.00 / 1.00** | *0.26 / 0.00* | 0.62 / 0.38 | 0.01 / 0.99 | 0.21 / 0.79 | *0.26 / 0.00* |
| CA 2018 → TX 2018 | Page–Hinkley\* | 0.01 / 0.99 | 0.34 / 0.66 | **0.00 / 1.00** | *0.31 / 0.00* | 0.78 / 0.22 | 0.03 / 0.97 | 0.29 / 0.71 | *0.34 / 0.00* |
| CA 2018 → TX 2018 | ADWIN (default) | 0.00 / 1.00 | 0.00 / 1.00 | **0.00 / 1.00** | *0.00 / 0.00* | 0.00 / 1.00 | 0.00 / 1.00 | 0.00 / 1.00 | *0.00 / 0.00* |

**Table S22.4.** D2a, median firings of a rule up to its retirement, in runs that retired it: from the start of the stream for retirements before the switch, from the switch for retirements after it. A dash: never retired in that period.

| Cell | Method | E0 | E1 | E2 | E3 | E4 | E5 | E6 | E7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CA 2014 → CA 2018 | CRR Mode A | 212 / – | 143 / – | – / – | – / 6,684 | 394 / – | 200 / – | 48 / – | – / 5,846 |
| CA 2014 → CA 2018 | CRR Mode B-F | 442 / – | 310 / – | – / – | – / 1,011 | 870 / – | 474 / – | 106 / – | – / 1,030 |
| CA 2014 → CA 2018 | Betting CS \[10\] | 216 / 184 | 157 / – | – / – | – / – | 386 / – | 122 / – | 30 / – | – / – |
| CA 2014 → CA 2018 | Binomial, Bonferroni | 100 / – | 100 / – | 100 / – | 1,300 / 338 | 200 / – | 100 / – | 100 / – | 3,150 / 370 |
| CA 2014 → CA 2018 | Page–Hinkley, default | – / – | 5,092 / 5,077 | – / – | 7,430 / 335 | 8,241 / 14,603 | 2,198 / – | 5,444 / – | – / 446 |
| CA 2014 → CA 2018 | Page–Hinkley\* | – / – | 5,189 / 4,385 | – / – | 6,774 / 282 | 7,463 / 13,638 | 2,196 / – | 5,018 / – | 6,328 / 400 |
| CA 2014 → CA 2018 | ADWIN (default) | – / – | – / – | – / – | – / 429 | – / – | – / – | – / – | – / 432 |
| CA 2018 → TX 2018 | CRR Mode A | 687 / 77 | 163 / – | – / 450 | – / – | 1,268 / – | 1,470 / 86 | 82 / – | – / – |
| CA 2018 → TX 2018 | CRR Mode B-F | 694 / 88 | 401 / – | – / 700 | – / – | 2,712 / – | 1,958 / 70 | 198 / – | – / – |
| CA 2018 → TX 2018 | Betting CS \[10\] | 617 / 290 | 182 / – | – / – | – / – | 2,023 / – | 1,349 / 246 | 70 / – | – / – |
| CA 2018 → TX 2018 | Binomial, Bonferroni | 300 / 92 | 100 / – | – / 298 | 300 / – | 1,000 / – | 900 / 72 | 100 / – | – / – |
| CA 2018 → TX 2018 | Page–Hinkley, default | – / 206 | 4,811 / 383 | – / 230 | 4,002 / – | 7,883 / 158 | 1,378 / 138 | 6,521 / 161 | 5,542 / – |
| CA 2018 → TX 2018 | Page–Hinkley\* | 605 / 182 | 4,714 / 332 | – / 200 | 5,134 / – | 7,338 / 144 | 1,341 / 120 | 6,074 / 130 | 5,912 / – |
| CA 2018 → TX 2018 | ADWIN (default) | – / 162 | – / 752 | – / 168 | – / – | – / 196 | – / 104 | – / 163 | – / – |

**Table S22.5.** D2b, natural streams (20 random orders of pools A and B). Retirements graded against the reference split of file B: justified / false / ambiguous; orders with a retirement graded false.

| Method | CA 2014 → CA 2018: graded | CA 2014 → CA 2018: false orders | CA 2018 → TX 2018: graded | CA 2018 → TX 2018: false orders |
| --- | --- | --- | --- | --- |
| No maintenance | 0 / 0 / 0 | 0 of 20 | 0 / 0 / 0 | 0 of 20 |
| CRR Mode A | 140 / 0 / 0 | 0 of 20 | 120 / 0 / 0 | 0 of 20 |
| CRR Mode B-F | 140 / 0 / 0 | 0 of 20 | 102 / 0 / 0 | 0 of 20 |
| Betting CS \[10\] | 106 / 0 / 0 | 0 of 20 | 99 / 0 / 1 | 0 of 20 |
| Binomial, Bonferroni | 138 / 2 / 0 | 2 of 20 | 108 / 0 / 10 | 0 of 20 |
| Page–Hinkley, default | 69 / 0 / 0 | 0 of 20 | 120 / 1 / 0 | 1 of 20 |
| Page–Hinkley\* | 73 / 3 / 0 | 3 of 20 | 120 / 7 / 0 | 6 of 20 |
| ADWIN (default) | 40 / 0 / 0 | 0 of 20 | 120 / 0 / 0 | 0 of 20 |

**Table S22.6.** D2b, share of the 20 orders in which CRR retired each rule before / after the switch.

| Cell | Method | E0 | E1 | E2 | E3 | E4 | E5 | E6 | E7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CA 2014 → CA 2018 | CRR Mode A | 1.00 / 0.00 | 1.00 / 0.00 | 0.00 / 0.00 | 0.00 / 1.00 | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 | 0.00 / 1.00 |
| CA 2014 → CA 2018 | CRR Mode B-F | 1.00 / 0.00 | 1.00 / 0.00 | 0.00 / 0.00 | 0.00 / 1.00 | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 | 0.00 / 1.00 |
| CA 2018 → TX 2018 | CRR Mode A | 0.00 / 1.00 | 1.00 / 0.00 | 0.00 / 1.00 | 0.00 / 0.00 | 1.00 / 0.00 | 0.00 / 1.00 | 1.00 / 0.00 | 0.00 / 0.00 |
| CA 2018 → TX 2018 | CRR Mode B-F | 0.00 / 1.00 | 1.00 / 0.00 | 0.00 / 0.10 | 0.00 / 0.00 | 1.00 / 0.00 | 0.00 / 1.00 | 1.00 / 0.00 | 0.00 / 0.00 |
