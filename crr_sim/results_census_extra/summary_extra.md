# CRR census extra experiments

## coverage_CA2014_CA2018_finegrid

Floors: val (margin 0.0); stream: shift; grid: [0.0125, 0.025, 0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 1037.0 [1035.9, 1038.2] | 0.000 | 2,199 / 1,638 / 1,733 / 1,611 / 2,551 / 1,727 / 1,783 / 1,645 / 2,132 / 1,042 / 1,636 / 1,520 |
| CRR Mode A | 0.000 [0.000, 0.036] | 66 / 0 | 0 | 1026.5 [1022.8, 1030.0] | 0.055 | 2,193 / 1,638 / 1,738 / 1,594 / 2,511 / 1,691 / 1,786 / 1,691 / 2,144 / 1,043 / 1,619 / 1,531 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 315 / 0 | 0 | 841.2 [825.4, 855.8] | 0.263 | 1,397 / 1,675 / 2,225 / 1,087 / 1,584 / 2,415 / 1,873 / 2,023 / 2,217 / 1,058 / 1,604 / 1,593 |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.8793 | 0.9167 | 0.8309 | -0.0484 | 0.010 | 1,578 | 0.910 | 1,321 |
| R1 | 0.8332 | 0.8759 | 0.8329 | -0.0003 | 0.000 | — | 0.000 | — |
| R2 | 0.7796 | 0.8074 | 0.7307 | -0.0490 | 0.000 | — | 0.160 | 1,063 |
| R3 | 0.8615 | 0.8989 | 0.7985 | -0.0630 | 0.080 | 1,408 | 0.650 | 792 |
| R4 | 0.8340 | 0.8744 | 0.7703 | -0.0638 | 0.160 | 2,311 | 0.790 | 1,255 |
| R5 | 0.7788 | 0.7892 | 0.7995 | +0.0207 | 0.000 | — | 0.000 | — |
| R6 | 0.8463 | 0.9041 | 0.8658 | +0.0195 | 0.000 | — | 0.000 | — |
| R7 | 0.8131 | 0.8383 | 0.7477 | -0.0654 | 0.280 | 1,472 | 0.370 | 1,625 |
| R8 | 0.7958 | 0.8453 | 0.7338 | -0.0620 | 0.050 | 1,695 | 0.090 | 870 |
| R9 | 0.7414 | 0.8010 | 0.6984 | -0.0430 | 0.000 | — | 0.000 | — |
| R10 | 0.7418 | 0.7894 | 0.7292 | -0.0127 | 0.000 | — | 0.000 | — |
| R11 | 0.6917 | 0.7484 | 0.6075 | -0.0842 | 0.020 | 922 | 0.050 | 860 |
| R12 | 0.7036 | 0.7593 | 0.7048 | +0.0011 | 0.000 | — | 0.000 | — |
| R13 | 0.8130 | 0.8214 | 0.7741 | -0.0389 | 0.060 | 1,362 | 0.070 | 1,195 |
| R14 | 0.6428 | 0.7290 | 0.5715 | -0.0713 | 0.000 | — | 0.060 | 671 |

### D2b (20 orders)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 82 | 0 | 0 | 82 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 75 | 0 | 0 | 75 / 0 / 0 |

## coverage_CA2014_CA2018_null_m0

Floors: poolA (margin 0.0); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.040 [0.011, 0.099] | 0 / 4 | 4 | 0.3 [0.0, 1.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.030 [0.006, 0.085] | 0 / 3 | 3 | 0.3 [0.0, 1.0] | — | — |
| Binomial, Bonferroni | 0.700 [0.600, 0.788] | 1 / 112 | 113 | 1.3 [0.7, 2.1] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.9167 | 0.9167 | 0 | 0 | 0 | 7 |
| R1 | 0.8759 | 0.8759 | 0 | 0 | 0 | 7 |
| R2 | 0.8074 | 0.8074 | 1 | 0 | 1 | 4 |
| R3 | 0.8989 | 0.8989 | 0 | 0 | 0 | 7 |
| R4 | 0.8744 | 0.8744 | 0 | 0 | 0 | 13 |
| R5 | 0.7892 | 0.7892 | 0 | 0 | 0 | 9 |
| R6 | 0.9041 | 0.9041 | 0 | 0 | 0 | 19 |
| R7 | 0.8383 | 0.8383 | 0 | 0 | 0 | 4 |
| R8 | 0.8453 | 0.8453 | 0 | 0 | 0 | 3 |
| R9 | 0.8010 | 0.8010 | 1 | 0 | 0 | 7 |
| R10 | 0.7894 | 0.7894 | 1 | 0 | 1 | 6 |
| R11 | 0.7484 | 0.7484 | 0 | 0 | 0 | 4 |
| R12 | 0.7593 | 0.7593 | 0 | 0 | 0 | 8 |
| R13 | 0.8214 | 0.8214 | 0 | 0 | 0 | 7 |
| R14 | 0.7290 | 0.7290 | 1 | 0 | 1 | 7 |

## coverage_CA2014_CA2018_null_m001

Floors: poolA (margin 0.01); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.410 [0.313, 0.513] | 0 / 55 | 55 | 0.0 [0.0, 0.0] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.9067 | 0.9167 | 0 | 0 | 0 | 2 |
| R1 | 0.8659 | 0.8759 | 0 | 0 | 0 | 3 |
| R2 | 0.7974 | 0.8074 | 0 | 0 | 1 | 2 |
| R3 | 0.8889 | 0.8989 | 0 | 0 | 0 | 5 |
| R4 | 0.8644 | 0.8744 | 0 | 0 | 0 | 5 |
| R5 | 0.7792 | 0.7892 | 0 | 0 | 0 | 7 |
| R6 | 0.8941 | 0.9041 | 0 | 0 | 0 | 5 |
| R7 | 0.8283 | 0.8383 | 0 | 0 | 0 | 2 |
| R8 | 0.8353 | 0.8453 | 0 | 0 | 0 | 2 |
| R9 | 0.7910 | 0.8010 | 0 | 0 | 0 | 5 |
| R10 | 0.7794 | 0.7894 | 1 | 0 | 0 | 3 |
| R11 | 0.7384 | 0.7484 | 0 | 0 | 0 | 1 |
| R12 | 0.7493 | 0.7593 | 0 | 0 | 0 | 6 |
| R13 | 0.8114 | 0.8214 | 0 | 0 | 0 | 4 |
| R14 | 0.7190 | 0.7290 | 0 | 0 | 0 | 3 |

## coverage_CA2014_CA2018_shift_m0

Floors: poolA (margin 0.0); stream: shift; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 2095.8 [2093.9, 2097.6] | 0.000 | 2,199 / 1,638 / 1,733 / 1,611 / 2,551 / 1,795 / 1,727 / 1,783 / 1,645 / 2,132 / 1,042 / 1,680 / 1,636 / 1,520 |
| CRR Mode A | 0.040 [0.011, 0.099] | 921 / 4 | 4 | 1205.0 [1179.2, 1232.6] | 0.658 | 856 / 1,506 / 2,414 / 599 / 788 / 1,553 / 1,136 / 912 / 2,037 / 3,070 / 961 / 2,903 / 1,746 / 882 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 750 / 0 | 0 | 1307.4 [1285.4, 1332.0] | 0.536 | 366 / 1,666 / 3,007 / 447 / 509 / 1,722 / 1,814 / 1,143 / 2,662 / 2,739 / 1,083 / 2,708 / 1,723 / 1,085 |
| Betting CS | 0.030 [0.006, 0.085] | 252 / 3 | 3 | 1985.8 [1969.3, 2002.0] | 0.180 | 1,937 / 1,646 / 1,905 / 1,426 / 2,117 / 1,811 / 2,065 / 1,682 / 1,725 / 2,152 / 1,053 / 1,817 / 1,614 / 1,474 |
| Binomial, Bonferroni | 0.430 [0.331, 0.533] | 1043 / 56 | 57 | 524.8 [501.3, 548.0] | 0.744 | 256 / 1,091 / 2,178 / 208 / 191 / 1,071 / 649 / 301 / 716 / 2,975 / 319 / 2,940 / 1,737 / 825 |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.9167 | 0.9167 | 0.8309 | -0.0857 | 1.000 | 856 | 1.000 | 366 |
| R1 | 0.8759 | 0.8759 | 0.8329 | -0.0430 | 0.510 | 1,325 | 0.210 | 1,456 |
| R2 | 0.8074 | 0.8074 | 0.7307 | -0.0767 | 0.310 | 1,502 | 0.160 | 1,745 |
| R3 | 0.8989 | 0.8989 | 0.7985 | -0.1004 | 1.000 | 599 | 1.000 | 447 |
| R4 | 0.8744 | 0.8744 | 0.7703 | -0.1042 | 1.000 | 788 | 1.000 | 509 |
| R5 | 0.7892 | 0.7892 | 0.7995 | +0.0103 | 0.000 | — | 0.000 | — |
| R6 | 0.9041 | 0.9041 | 0.8658 | -0.0383 | 0.580 | 1,245 | 0.340 | 1,374 |
| R7 | 0.8383 | 0.8383 | 0.7477 | -0.0906 | 1.000 | 1,136 | 1.000 | 1,814 |
| R8 | 0.8453 | 0.8453 | 0.7338 | -0.1115 | 1.000 | 912 | 0.930 | 1,057 |
| R9 | 0.8010 | 0.8010 | 0.6984 | -0.1026 | 0.840 | 1,794 | 0.520 | 2,035 |
| R10 | 0.7894 | 0.7894 | 0.7292 | -0.0603 | 0.030 | 853 | 0.010 | 1,245 |
| R11 | 0.7484 | 0.7484 | 0.6075 | -0.1408 | 0.800 | 802 | 0.500 | 848 |
| R12 | 0.7593 | 0.7593 | 0.7048 | -0.0545 | 0.040 | 457 | 0.010 | 720 |
| R13 | 0.8214 | 0.8214 | 0.7741 | -0.0474 | 0.180 | 1,110 | 0.030 | 1,258 |
| R14 | 0.7290 | 0.7290 | 0.5715 | -0.1575 | 0.920 | 728 | 0.790 | 768 |

## coverage_CA2018_TX2018_finegrid

Floors: val (margin 0.0); stream: shift; grid: [0.0125, 0.025, 0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.8062 | 0.8364 | 0.9337 | +0.1276 | 0.000 | — | 0.000 | — |
| R1 | 0.8201 | 0.8175 | 0.9324 | +0.1123 | 0.000 | — | 0.000 | — |
| R2 | 0.7458 | 0.8000 | 0.8758 | +0.1299 | 0.000 | — | 0.000 | — |
| R3 | 0.8283 | 0.8840 | 0.9362 | +0.1079 | 0.000 | — | 0.000 | — |
| R4 | 0.7044 | 0.7911 | 0.9196 | +0.2152 | 0.000 | — | 0.000 | — |
| R5 | 0.7326 | 0.7520 | 0.9401 | +0.2075 | 0.000 | — | 0.000 | — |
| R6 | 0.7212 | 0.7945 | 0.9444 | +0.2232 | 0.000 | — | 0.000 | — |
| R7 | 0.7216 | 0.7596 | 0.9319 | +0.2103 | 0.000 | — | 0.000 | — |
| R8 | 0.6807 | 0.7398 | 0.8623 | +0.1816 | 0.000 | — | 0.000 | — |
| R9 | 0.6525 | 0.6899 | 0.8646 | +0.2121 | 0.000 | — | 0.000 | — |
| R10 | 0.6589 | 0.7366 | 0.9060 | +0.2471 | 0.000 | — | 0.000 | — |
| R11 | 0.6677 | 0.7387 | 0.8691 | +0.2014 | 0.000 | — | 0.000 | — |
| R12 | 0.6682 | 0.7082 | 0.9259 | +0.2578 | 0.000 | — | 0.000 | — |
| R13 | 0.7183 | 0.7316 | 0.8867 | +0.1684 | 0.000 | — | 0.000 | — |
| R14 | 0.7177 | 0.7347 | 0.9398 | +0.2221 | 0.000 | — | 0.000 | — |

### D2b (20 orders)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |

## coverage_CA2018_TX2018_null_m0

Floors: poolA (margin 0.0); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.050 [0.016, 0.113] | 0 / 5 | 5 | 0.1 [0.0, 0.3] | — | — |
| CRR Mode B-F | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.1 [0.0, 0.3] | — | — |
| Betting CS | 0.020 [0.002, 0.070] | 0 / 2 | 2 | 0.0 [0.0, 0.1] | — | — |
| Binomial, Bonferroni | 0.720 [0.621, 0.805] | 8 / 117 | 125 | 2.2 [1.4, 2.9] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.8364 | 0.8364 | 0 | 0 | 0 | 2 |
| R1 | 0.8175 | 0.8175 | 0 | 0 | 0 | 11 |
| R2 | 0.8000 | 0.8000 | 1 | 0 | 1 | 7 |
| R3 | 0.8840 | 0.8840 | 0 | 0 | 0 | 7 |
| R4 | 0.7911 | 0.7911 | 0 | 0 | 0 | 18 |
| R5 | 0.7520 | 0.7520 | 0 | 1 | 0 | 6 |
| R6 | 0.7945 | 0.7945 | 0 | 0 | 0 | 4 |
| R7 | 0.7596 | 0.7596 | 0 | 0 | 1 | 5 |
| R8 | 0.7398 | 0.7398 | 1 | 0 | 0 | 8 |
| R9 | 0.6899 | 0.6899 | 0 | 0 | 0 | 9 |
| R10 | 0.7366 | 0.7366 | 0 | 0 | 0 | 7 |
| R11 | 0.7387 | 0.7387 | 1 | 0 | 0 | 8 |
| R12 | 0.7082 | 0.7082 | 2 | 0 | 0 | 10 |
| R13 | 0.7316 | 0.7316 | 0 | 0 | 0 | 10 |
| R14 | 0.7347 | 0.7347 | 0 | 0 | 0 | 5 |

## coverage_CA2018_TX2018_null_m001

Floors: poolA (margin 0.01); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.030 [0.006, 0.085] | 0 / 3 | 3 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode B-F | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.390 [0.294, 0.493] | 0 / 50 | 50 | 0.0 [0.0, 0.0] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.8264 | 0.8364 | 0 | 0 | 0 | 1 |
| R1 | 0.8075 | 0.8175 | 0 | 0 | 0 | 1 |
| R2 | 0.7900 | 0.8000 | 1 | 0 | 1 | 1 |
| R3 | 0.8740 | 0.8840 | 0 | 0 | 0 | 2 |
| R4 | 0.7811 | 0.7911 | 0 | 0 | 0 | 6 |
| R5 | 0.7420 | 0.7520 | 0 | 1 | 0 | 5 |
| R6 | 0.7845 | 0.7945 | 0 | 0 | 0 | 1 |
| R7 | 0.7496 | 0.7596 | 0 | 0 | 0 | 4 |
| R8 | 0.7298 | 0.7398 | 1 | 0 | 0 | 4 |
| R9 | 0.6799 | 0.6899 | 0 | 0 | 0 | 5 |
| R10 | 0.7266 | 0.7366 | 0 | 0 | 0 | 5 |
| R11 | 0.7287 | 0.7387 | 1 | 0 | 0 | 1 |
| R12 | 0.6982 | 0.7082 | 0 | 0 | 0 | 6 |
| R13 | 0.7216 | 0.7316 | 0 | 0 | 0 | 5 |
| R14 | 0.7247 | 0.7347 | 0 | 0 | 0 | 3 |

## coverage_CA2018_TX2018_shift_m0

Floors: poolA (margin 0.0); stream: shift; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.050 [0.016, 0.113] | 0 / 5 | 5 | 0.1 [0.0, 0.1] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.020 [0.002, 0.070] | 0 / 2 | 2 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.520 [0.418, 0.621] | 3 / 62 | 64 | 0.5 [0.3, 0.8] | — | — |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.8364 | 0.8364 | 0.9337 | +0.0973 | 0.000 | — | 0.000 | — |
| R1 | 0.8175 | 0.8175 | 0.9324 | +0.1148 | 0.000 | — | 0.000 | — |
| R2 | 0.8000 | 0.8000 | 0.8758 | +0.0758 | 0.000 | — | 0.000 | — |
| R3 | 0.8840 | 0.8840 | 0.9362 | +0.0522 | 0.000 | — | 0.000 | — |
| R4 | 0.7911 | 0.7911 | 0.9196 | +0.1285 | 0.000 | — | 0.000 | — |
| R5 | 0.7520 | 0.7520 | 0.9401 | +0.1881 | 0.000 | — | 0.000 | — |
| R6 | 0.7945 | 0.7945 | 0.9444 | +0.1499 | 0.000 | — | 0.000 | — |
| R7 | 0.7596 | 0.7596 | 0.9319 | +0.1724 | 0.000 | — | 0.000 | — |
| R8 | 0.7398 | 0.7398 | 0.8623 | +0.1225 | 0.000 | — | 0.000 | — |
| R9 | 0.6899 | 0.6899 | 0.8646 | +0.1747 | 0.000 | — | 0.000 | — |
| R10 | 0.7366 | 0.7366 | 0.9060 | +0.1694 | 0.000 | — | 0.000 | — |
| R11 | 0.7387 | 0.7387 | 0.8691 | +0.1304 | 0.000 | — | 0.000 | — |
| R12 | 0.7082 | 0.7082 | 0.9259 | +0.2177 | 0.000 | — | 0.000 | — |
| R13 | 0.7316 | 0.7316 | 0.8867 | +0.1551 | 0.000 | — | 0.000 | — |
| R14 | 0.7347 | 0.7347 | 0.9398 | +0.2051 | 0.000 | — | 0.000 | — |

## income_CA2014_CA2018_finegrid

Floors: val (margin 0.0); stream: shift; grid: [0.0125, 0.025, 0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 112.9 [112.7, 113.2] | 0.000 | 1,291 / 1,349 / 1,824 / 1,347 / 1,596 / 1,573 |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 112.9 [112.7, 113.2] | 0.000 | 1,291 / 1,349 / 1,824 / 1,347 / 1,596 / 1,573 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 14 / 0 | 0 | 109.8 [107.6, 111.5] | 0.023 | 1,291 / 1,297 / 1,826 / 1,347 / 1,597 / 1,608 |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.9500 | 0.9944 | 0.9866 | +0.0366 | 0.000 | — | 0.000 | — |
| R1 | 0.9500 | 0.9831 | 0.9657 | +0.0157 | 0.000 | — | 0.000 | — |
| R2 | 0.9049 | 0.9477 | 0.9131 | +0.0081 | 0.000 | — | 0.000 | — |
| R3 | 0.9089 | 0.9279 | 0.8976 | -0.0113 | 0.000 | — | 0.010 | 1,224 |
| R4 | 0.9402 | 0.9650 | 0.9452 | +0.0050 | 0.000 | — | 0.000 | — |
| R5 | 0.8908 | 0.9082 | 0.8554 | -0.0353 | 0.000 | — | 0.130 | 960 |
| R6 | 0.9377 | 0.9694 | 0.9526 | +0.0149 | 0.000 | — | 0.000 | — |
| R7 | 0.8637 | 0.9029 | 0.8599 | -0.0038 | 0.000 | — | 0.000 | — |
| R8 | 0.8937 | 0.9347 | 0.9120 | +0.0182 | 0.000 | — | 0.000 | — |
| R9 | 0.8469 | 0.8830 | 0.8460 | -0.0008 | 0.000 | — | 0.000 | — |
| R10 | 0.8216 | 0.8503 | 0.8923 | +0.0707 | 0.000 | — | 0.000 | — |
| R11 | 0.7767 | 0.8238 | 0.8538 | +0.0771 | 0.000 | — | 0.000 | — |
| R12 | 0.7712 | 0.8356 | 0.7590 | -0.0122 | 0.000 | — | 0.000 | — |
| R13 | 0.8144 | 0.8565 | 0.7996 | -0.0148 | 0.000 | — | 0.000 | — |
| R14 | 0.7977 | 0.8219 | 0.8640 | +0.0663 | 0.000 | — | 0.000 | — |

### D2b (20 orders)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 6 | 0 | 0 | 6 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |

## income_CA2014_CA2018_null_m0

Floors: poolA (margin 0.0); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.030 [0.006, 0.085] | 0 / 3 | 3 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.020 [0.002, 0.070] | 0 / 2 | 2 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.640 [0.538, 0.734] | 0 / 92 | 92 | 0.1 [0.0, 0.1] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.9900 | 0.9944 | 0 | 0 | 0 | 0 |
| R1 | 0.9831 | 0.9831 | 0 | 0 | 0 | 4 |
| R2 | 0.9477 | 0.9477 | 0 | 0 | 0 | 5 |
| R3 | 0.9279 | 0.9279 | 0 | 0 | 0 | 4 |
| R4 | 0.9650 | 0.9650 | 0 | 0 | 0 | 7 |
| R5 | 0.9082 | 0.9082 | 0 | 0 | 0 | 3 |
| R6 | 0.9694 | 0.9694 | 2 | 0 | 0 | 9 |
| R7 | 0.9029 | 0.9029 | 0 | 0 | 1 | 13 |
| R8 | 0.9347 | 0.9347 | 0 | 0 | 0 | 6 |
| R9 | 0.8830 | 0.8830 | 0 | 0 | 0 | 4 |
| R10 | 0.8503 | 0.8503 | 0 | 0 | 0 | 9 |
| R11 | 0.8238 | 0.8238 | 0 | 0 | 1 | 5 |
| R12 | 0.8356 | 0.8356 | 0 | 0 | 0 | 9 |
| R13 | 0.8565 | 0.8565 | 1 | 0 | 0 | 6 |
| R14 | 0.8219 | 0.8219 | 0 | 0 | 0 | 8 |

## income_CA2014_CA2018_null_m001

Floors: poolA (margin 0.01); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.290 [0.204, 0.389] | 0 / 34 | 34 | 0.0 [0.0, 0.0] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.9844 | 0.9944 | 0 | 0 | 0 | 0 |
| R1 | 0.9731 | 0.9831 | 0 | 0 | 0 | 0 |
| R2 | 0.9377 | 0.9477 | 0 | 0 | 0 | 0 |
| R3 | 0.9179 | 0.9279 | 0 | 0 | 0 | 1 |
| R4 | 0.9550 | 0.9650 | 0 | 0 | 0 | 1 |
| R5 | 0.8982 | 0.9082 | 0 | 0 | 0 | 3 |
| R6 | 0.9594 | 0.9694 | 0 | 0 | 0 | 4 |
| R7 | 0.8929 | 0.9029 | 0 | 0 | 0 | 1 |
| R8 | 0.9247 | 0.9347 | 0 | 0 | 0 | 2 |
| R9 | 0.8730 | 0.8830 | 0 | 0 | 0 | 3 |
| R10 | 0.8403 | 0.8503 | 0 | 0 | 0 | 2 |
| R11 | 0.8138 | 0.8238 | 0 | 0 | 1 | 3 |
| R12 | 0.8256 | 0.8356 | 0 | 0 | 0 | 5 |
| R13 | 0.8465 | 0.8565 | 0 | 0 | 0 | 3 |
| R14 | 0.8119 | 0.8219 | 0 | 0 | 0 | 6 |

## income_CA2014_CA2018_shift_m0

Floors: poolA (margin 0.0); stream: shift; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 613.2 [612.2, 614.1] | 0.000 | 3,492 / 1,451 / 1,111 / 1,291 / 1,505 / 1,349 / 1,451 / 1,824 / 1,454 / 1,347 / 1,596 / 1,573 |
| CRR Mode A | 0.030 [0.006, 0.085] | 208 / 3 | 3 | 536.7 [528.7, 545.0] | 0.173 | 3,492 / 1,451 / 1,106 / 1,293 / 1,505 / 1,207 / 1,424 / 1,644 / 1,484 / 1,342 / 1,077 / 1,461 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 273 / 0 | 0 | 496.6 [488.7, 504.5] | 0.228 | 3,492 / 1,397 / 933 / 1,299 / 1,499 / 1,093 / 1,432 / 1,486 / 1,517 / 1,392 / 1,078 / 1,687 |
| Betting CS | 0.020 [0.002, 0.070] | 29 / 2 | 2 | 605.3 [601.1, 609.0] | 0.024 | 3,492 / 1,447 / 1,103 / 1,294 / 1,504 / 1,345 / 1,437 / 1,798 / 1,453 / 1,353 / 1,578 / 1,567 |
| Binomial, Bonferroni | 0.420 [0.322, 0.523] | 512 / 52 | 51 | 316.0 [300.5, 330.7] | 0.427 | 3,265 / 1,179 / 698 / 1,089 / 1,273 / 973 / 1,407 / 1,071 / 1,520 / 1,423 / 1,111 / 1,422 |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.9900 | 0.9944 | 0.9866 | -0.0034 | 0.000 | — | 0.000 | — |
| R1 | 0.9831 | 0.9831 | 0.9657 | -0.0174 | 0.000 | — | 0.080 | 786 |
| R2 | 0.9477 | 0.9477 | 0.9131 | -0.0347 | 0.020 | 794 | 0.510 | 763 |
| R3 | 0.9279 | 0.9279 | 0.8976 | -0.0303 | 0.000 | — | 0.110 | 802 |
| R4 | 0.9650 | 0.9650 | 0.9452 | -0.0198 | 0.000 | — | 0.080 | 952 |
| R5 | 0.9082 | 0.9082 | 0.8554 | -0.0528 | 0.430 | 1,025 | 0.620 | 809 |
| R6 | 0.9694 | 0.9694 | 0.9526 | -0.0168 | 0.000 | — | 0.050 | 735 |
| R7 | 0.9029 | 0.9029 | 0.8599 | -0.0430 | 0.380 | 1,336 | 0.420 | 960 |
| R8 | 0.9347 | 0.9347 | 0.9120 | -0.0227 | 0.000 | — | 0.010 | 442 |
| R9 | 0.8830 | 0.8830 | 0.8460 | -0.0369 | 0.070 | 933 | 0.020 | 850 |
| R10 | 0.8503 | 0.8503 | 0.8923 | +0.0421 | 0.000 | — | 0.000 | — |
| R11 | 0.8238 | 0.8238 | 0.8538 | +0.0300 | 0.000 | — | 0.000 | — |
| R12 | 0.8356 | 0.8356 | 0.7590 | -0.0766 | 0.790 | 916 | 0.660 | 717 |
| R13 | 0.8565 | 0.8565 | 0.7996 | -0.0569 | 0.390 | 1,122 | 0.170 | 728 |
| R14 | 0.8219 | 0.8219 | 0.8640 | +0.0421 | 0.000 | — | 0.000 | — |

## income_CA2018_TX2018_finegrid

Floors: val (margin 0.0); stream: shift; grid: [0.0125, 0.025, 0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 106.0 [105.5, 106.5] | 0.000 | 1,514 |
| CRR Mode A | 0.000 [0.000, 0.036] | 26 / 0 | 0 | 102.0 [100.3, 103.7] | 0.260 | 1,457 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 88 / 0 | 0 | 70.3 [66.3, 74.5] | 0.880 | 1,004 |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.9500 | 0.9966 | 0.9993 | +0.0493 | 0.000 | — | 0.000 | — |
| R1 | 0.9500 | 0.9892 | 0.9932 | +0.0432 | 0.000 | — | 0.000 | — |
| R2 | 0.9117 | 0.9628 | 0.9558 | +0.0442 | 0.000 | — | 0.000 | — |
| R3 | 0.8907 | 0.9274 | 0.9411 | +0.0503 | 0.000 | — | 0.000 | — |
| R4 | 0.9375 | 0.9674 | 0.9696 | +0.0322 | 0.000 | — | 0.000 | — |
| R5 | 0.8631 | 0.8941 | 0.8788 | +0.0158 | 0.000 | — | 0.000 | — |
| R6 | 0.8391 | 0.8809 | 0.8620 | +0.0229 | 0.000 | — | 0.000 | — |
| R7 | 0.8377 | 0.8551 | 0.9031 | +0.0655 | 0.000 | — | 0.000 | — |
| R8 | 0.8534 | 0.9009 | 0.9021 | +0.0488 | 0.000 | — | 0.000 | — |
| R9 | 0.8099 | 0.8493 | 0.8479 | +0.0380 | 0.000 | — | 0.000 | — |
| R10 | 0.8537 | 0.8606 | 0.8573 | +0.0036 | 0.000 | — | 0.000 | — |
| R11 | 0.8497 | 0.8738 | 0.9281 | +0.0784 | 0.000 | — | 0.000 | — |
| R12 | 0.8688 | 0.9034 | 0.9107 | +0.0419 | 0.000 | — | 0.000 | — |
| R13 | 0.8100 | 0.8680 | 0.8121 | +0.0021 | 0.000 | — | 0.000 | — |
| R14 | 0.7869 | 0.8061 | 0.7169 | -0.0700 | 0.260 | 1,304 | 0.880 | 936 |

### D2b (20 orders)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |

## income_CA2018_TX2018_null_m0

Floors: poolA (margin 0.0); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode B-F | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.590 [0.487, 0.687] | 1 / 86 | 87 | 1.0 [0.5, 1.6] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.9900 | 0.9966 | 0 | 0 | 0 | 1 |
| R1 | 0.9892 | 0.9892 | 0 | 0 | 0 | 1 |
| R2 | 0.9628 | 0.9628 | 0 | 0 | 0 | 7 |
| R3 | 0.9274 | 0.9274 | 0 | 0 | 0 | 7 |
| R4 | 0.9674 | 0.9674 | 0 | 0 | 0 | 3 |
| R5 | 0.8941 | 0.8941 | 0 | 0 | 0 | 4 |
| R6 | 0.8809 | 0.8809 | 0 | 0 | 0 | 9 |
| R7 | 0.8551 | 0.8551 | 0 | 0 | 0 | 5 |
| R8 | 0.9009 | 0.9009 | 0 | 0 | 0 | 6 |
| R9 | 0.8493 | 0.8493 | 0 | 0 | 0 | 8 |
| R10 | 0.8606 | 0.8606 | 0 | 0 | 0 | 7 |
| R11 | 0.8738 | 0.8738 | 0 | 0 | 0 | 9 |
| R12 | 0.9034 | 0.9034 | 0 | 0 | 0 | 9 |
| R13 | 0.8680 | 0.8680 | 0 | 1 | 0 | 4 |
| R14 | 0.8061 | 0.8061 | 0 | 0 | 0 | 6 |

## income_CA2018_TX2018_null_m001

Floors: poolA (margin 0.01); stream: null; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Betting CS | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 0.0 [0.0, 0.0] | — | — |
| Binomial, Bonferroni | 0.270 [0.186, 0.368] | 0 / 31 | 31 | 0.0 [0.0, 0.0] | — | — |

Per rule (null stream):

| Rule | Floor τ | π pool A | CRR Mode A: false retirements | CRR Mode B-F: false retirements | Betting CS: false retirements | Binomial, Bonferroni: false retirements |
|---|---|---|---|---|---|---|
| R0 | 0.9866 | 0.9966 | 0 | 0 | 0 | 1 |
| R1 | 0.9792 | 0.9892 | 0 | 0 | 0 | 0 |
| R2 | 0.9528 | 0.9628 | 0 | 0 | 0 | 2 |
| R3 | 0.9174 | 0.9274 | 0 | 0 | 0 | 2 |
| R4 | 0.9574 | 0.9674 | 0 | 0 | 0 | 0 |
| R5 | 0.8841 | 0.8941 | 0 | 0 | 0 | 1 |
| R6 | 0.8709 | 0.8809 | 0 | 0 | 0 | 2 |
| R7 | 0.8451 | 0.8551 | 0 | 0 | 0 | 2 |
| R8 | 0.8909 | 0.9009 | 0 | 0 | 0 | 3 |
| R9 | 0.8393 | 0.8493 | 0 | 0 | 0 | 2 |
| R10 | 0.8506 | 0.8606 | 0 | 0 | 0 | 5 |
| R11 | 0.8638 | 0.8738 | 0 | 0 | 0 | 2 |
| R12 | 0.8934 | 0.9034 | 0 | 0 | 0 | 2 |
| R13 | 0.8580 | 0.8680 | 0 | 0 | 0 | 2 |
| R14 | 0.7961 | 0.8061 | 0 | 0 | 0 | 5 |

## income_CA2018_TX2018_shift_m0

Floors: poolA (margin 0.0); stream: shift; grid: [0.05, 0.1, 0.2, 0.4]; R = 100, T = 100,000; seed 2026

### D2a

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 302.0 [301.2, 302.8] | 0.000 | 1,983 / 1,273 / 1,836 / 1,421 / 1,339 / 1,655 / 1,514 |
| CRR Mode A | 0.000 [0.000, 0.036] | 151 / 0 | 0 | 234.6 [228.7, 240.7] | 0.216 | 1,983 / 1,273 / 1,836 / 1,421 / 1,339 / 1,378 / 944 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 182 / 0 | 0 | 190.5 [183.9, 197.1] | 0.260 | 1,983 / 1,273 / 1,833 / 1,421 / 1,339 / 982 / 715 |
| Betting CS | 0.000 [0.000, 0.036] | 9 / 0 | 0 | 299.4 [297.2, 301.4] | 0.013 | 1,983 / 1,273 / 1,836 / 1,421 / 1,339 / 1,653 / 1,487 |
| Binomial, Bonferroni | 0.400 [0.303, 0.503] | 214 / 51 | 40 | 145.7 [137.4, 154.4] | 0.306 | 1,818 / 1,177 / 1,636 / 1,309 / 1,298 / 717 / 721 |

Per rule:

| Rule | Floor τ | π pool A | π pool B | π B − τ | CRR Mode A: share of D2a runs retired after the switch | CRR Mode A: mean firings after the switch at retirement | CRR Mode B-F: share of D2a runs retired after the switch | CRR Mode B-F: mean firings after the switch at retirement |
|---|---|---|---|---|---|---|---|---|
| R0 | 0.9900 | 0.9966 | 0.9993 | +0.0093 | 0.000 | — | 0.000 | — |
| R1 | 0.9892 | 0.9892 | 0.9932 | +0.0040 | 0.000 | — | 0.000 | — |
| R2 | 0.9628 | 0.9628 | 0.9558 | -0.0069 | 0.000 | — | 0.000 | — |
| R3 | 0.9274 | 0.9274 | 0.9411 | +0.0137 | 0.000 | — | 0.000 | — |
| R4 | 0.9674 | 0.9674 | 0.9696 | +0.0022 | 0.000 | — | 0.000 | — |
| R5 | 0.8941 | 0.8941 | 0.8788 | -0.0153 | 0.000 | — | 0.000 | — |
| R6 | 0.8809 | 0.8809 | 0.8620 | -0.0189 | 0.000 | — | 0.010 | 1,541 |
| R7 | 0.8551 | 0.8551 | 0.9031 | +0.0480 | 0.000 | — | 0.000 | — |
| R8 | 0.9009 | 0.9009 | 0.9021 | +0.0012 | 0.000 | — | 0.000 | — |
| R9 | 0.8493 | 0.8493 | 0.8479 | -0.0014 | 0.000 | — | 0.000 | — |
| R10 | 0.8606 | 0.8606 | 0.8573 | -0.0033 | 0.000 | — | 0.000 | — |
| R11 | 0.8738 | 0.8738 | 0.9281 | +0.0542 | 0.000 | — | 0.000 | — |
| R12 | 0.9034 | 0.9034 | 0.9107 | +0.0073 | 0.000 | — | 0.000 | — |
| R13 | 0.8680 | 0.8680 | 0.8121 | -0.0559 | 0.600 | 1,194 | 0.890 | 899 |
| R14 | 0.8061 | 0.8061 | 0.7169 | -0.0892 | 0.910 | 885 | 0.920 | 639 |
