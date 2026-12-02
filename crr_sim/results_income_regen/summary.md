# CRR real-data results

*Methods marked * use thresholds tuned on the synthetic N0 cell; they are not size-matched on these data.*

## Folktables CA2014_CA2018

Rule base (15 rules; SEX and RAC1P excluded). Degraded after the switch (exact, full rule base): [3, 5, 7, 9, 12, 13]

| Rule | Antecedent → class | Floor τ | Validation n | Share A | π pool A | Share B | π pool B | Ref. label B |
|---|---|---|---|---|---|---|---|---|
| R0 | IF AGEP <= 21 THEN 0 | 0.950 | 2510 | 0.068 | 0.994 | 0.070 | 0.987 | above |
| R1 | IF AGEP <= 23 AND OCCP > 3600 THEN 0 | 0.950 | 1124 | 0.030 | 0.983 | 0.029 | 0.966 | above |
| R2 | IF SCHL <= 9 AND AGEP <= 50 THEN 0 | 0.905 | 1042 | 0.028 | 0.948 | 0.022 | 0.913 | ambiguous |
| R3 | IF SCHL <= 14 AND OCCP <= 5240 AND WKHP <= 50 THEN 0 | 0.909 | 1147 | 0.031 | 0.928 | 0.026 | 0.898 | ambiguous |
| R4 | IF AGEP <= 26 AND SCHL <= 19 AND WKHP <= 40 THEN 0 | 0.940 | 1131 | 0.032 | 0.965 | 0.030 | 0.945 | ambiguous |
| R5 | IF SCHL <= 14 AND COW == 1 THEN 0 | 0.891 | 1120 | 0.030 | 0.908 | 0.027 | 0.855 | below |
| R6 | IF WKHP <= 20 AND AGEP <= 45 AND OCCP > 1450 THEN 0 | 0.938 | 1145 | 0.030 | 0.969 | 0.029 | 0.953 | above |
| R7 | IF RELP == 2 AND OCCP > 3600 THEN 0 | 0.864 | 1172 | 0.032 | 0.903 | 0.036 | 0.860 | ambiguous |
| R8 | IF WKHP <= 30 AND SCHL <= 18 AND OCCP > 2340 THEN 0 | 0.894 | 1184 | 0.032 | 0.935 | 0.029 | 0.912 | above |
| R9 | IF WKHP <= 30 AND OCCP > 4020 AND SCHL <= 21 THEN 0 | 0.847 | 1111 | 0.031 | 0.883 | 0.027 | 0.846 | ambiguous |
| R10 | IF SCHL > 22 AND WKHP > 36 AND OCCP <= 3060 THEN 1 | 0.822 | 1180 | 0.032 | 0.850 | 0.028 | 0.892 | above |
| R11 | IF OCCP <= 230 AND SCHL > 20 AND AGEP > 26 THEN 1 | 0.777 | 1098 | 0.029 | 0.824 | 0.033 | 0.854 | above |
| R12 | IF AGEP <= 28 AND OCCP > 2200 AND SCHL <= 21 THEN 0 | 0.771 | 1114 | 0.030 | 0.836 | 0.032 | 0.759 | below |
| R13 | IF SCHL <= 16 AND POBP > 243 AND OCCP > 3060 THEN 0 | 0.814 | 1141 | 0.031 | 0.857 | 0.031 | 0.800 | ambiguous |
| R14 | IF SCHL > 21 AND WKHP > 36 AND AGEP > 42 THEN 1 | 0.798 | 1261 | 0.036 | 0.822 | 0.041 | 0.864 | above |

### D2a, resampled stream (R = 100, T = 100,000, switch at 50,000)

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 112.9 [112.7, 113.2] | 0.000 | 1,291 / 1,349 / 1,824 / 1,347 / 1,596 / 1,573 |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 112.9 [112.7, 113.2] | 0.000 | 1,291 / 1,349 / 1,824 / 1,347 / 1,596 / 1,573 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 16 / 0 | 0 | 109.2 [106.9, 111.1] | 0.027 | 1,291 / 1,287 / 1,827 / 1,347 / 1,597 / 1,614 |
| Betting CS | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 112.9 [112.7, 113.2] | 0.000 | 1,291 / 1,349 / 1,824 / 1,347 / 1,596 / 1,573 |
| Binomial, Bonferroni | 0.020 [0.002, 0.070] | 65 / 2 | 1 | 89.3 [83.9, 94.5] | 0.108 | 1,276 / 996 / 1,785 / 1,342 / 1,574 / 1,794 |
| Binomial, size-matched* | 0.000 [0.000, 0.036] | 8 / 0 | 0 | 109.7 [106.8, 112.0] | 0.013 | 1,291 / 1,300 / 1,826 / 1,347 / 1,584 / 1,606 |
| Page–Hinkley, default | 0.020 [0.002, 0.070] | 277 / 2 | 0 | 87.7 [85.7, 89.5] | 0.462 | 1,287 / 1,232 / 1,546 / 1,329 / 779 / 1,175 |
| Page–Hinkley, size-matched* | 0.040 [0.011, 0.099] | 326 / 4 | 1 | 81.1 [78.8, 83.2] | 0.543 | 1,276 / 1,164 / 1,418 / 1,298 / 687 / 1,062 |
| ADWIN (default) | 0.130 [0.071, 0.212] | 143 / 13 | 0 | 90.2 [86.6, 93.7] | 0.238 | 1,291 / 1,225 / 1,609 / 1,364 / 1,138 / 1,491 |
| HDDM-A (default) | 0.140 [0.079, 0.224] | 123 / 15 | 13 | 95.6 [92.8, 98.0] | 0.205 | 1,284 / 1,301 / 1,730 / 1,356 / 923 / 1,378 |

### D2b, natural stream (R = 20 orders, T = 134,621, switch at 36,789)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |
| Betting CS | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Binomial, Bonferroni | 0/20 [0.000, 0.168] | 17 | 0 | 4 | 17 / 0 / 4 |
| Binomial, size-matched* | 0/20 [0.000, 0.168] | 2 | 0 | 0 | 2 / 0 / 0 |
| Page–Hinkley, default | 0/20 [0.000, 0.168] | 40 | 0 | 39 | 40 / 0 / 39 |
| Page–Hinkley, size-matched* | 0/20 [0.000, 0.168] | 40 | 0 | 43 | 40 / 0 / 43 |
| ADWIN (default) | 0/20 [0.000, 0.168] | 21 | 0 | 3 | 21 / 0 / 3 |
| HDDM-A (default) | 4/20 [0.057, 0.437] | 20 | 4 | 3 | 20 / 2 / 3 |

## Folktables CA2018_TX2018

Rule base (15 rules; SEX and RAC1P excluded). Degraded after the switch (exact, full rule base): [14]

| Rule | Antecedent → class | Floor τ | Validation n | Share A | π pool A | Share B | π pool B | Ref. label B |
|---|---|---|---|---|---|---|---|---|
| R0 | IF AGEP <= 20 AND WKHP <= 32 THEN 0 | 0.950 | 1559 | 0.037 | 0.997 | 0.041 | 0.999 | above |
| R1 | IF AGEP <= 23 AND WKHP <= 38 THEN 0 | 0.950 | 1268 | 0.033 | 0.989 | 0.028 | 0.993 | above |
| R2 | IF AGEP <= 23 AND OCCP > 2014 THEN 0 | 0.912 | 1178 | 0.030 | 0.963 | 0.040 | 0.956 | above |
| R3 | IF SCHL <= 11 AND WKHP <= 40 AND POBP > 233 THEN 0 | 0.891 | 1362 | 0.035 | 0.927 | 0.023 | 0.941 | above |
| R4 | IF WKHP <= 20 AND AGEP <= 39 THEN 0 | 0.937 | 1139 | 0.027 | 0.967 | 0.022 | 0.970 | above |
| R5 | IF SCHL > 22 AND WKHP > 38 AND AGEP > 32 THEN 1 | 0.863 | 1303 | 0.032 | 0.894 | 0.025 | 0.879 | ambiguous |
| R6 | IF SCHL <= 15 AND AGEP <= 47 AND OCCP > 220 THEN 0 | 0.839 | 1328 | 0.032 | 0.881 | 0.037 | 0.862 | above |
| R7 | IF AGEP <= 25 AND WKHP <= 40 AND OCCP > 220 THEN 0 | 0.838 | 1106 | 0.030 | 0.855 | 0.027 | 0.903 | above |
| R8 | IF WKHP <= 20 AND OCCP > 3300 AND SCHL <= 21 THEN 0 | 0.853 | 1236 | 0.031 | 0.901 | 0.029 | 0.902 | above |
| R9 | IF OCCP <= 220 AND SCHL > 19 AND AGEP > 28 THEN 1 | 0.810 | 1179 | 0.031 | 0.849 | 0.028 | 0.848 | above |
| R10 | IF SCHL > 21 AND OCCP <= 1108 AND WKHP > 24 THEN 1 | 0.854 | 1146 | 0.029 | 0.861 | 0.027 | 0.857 | ambiguous |
| R11 | IF RELP == 2 AND OCCP > 3300 AND WKHP <= 45 THEN 0 | 0.850 | 1258 | 0.033 | 0.874 | 0.024 | 0.928 | above |
| R12 | IF WKHP <= 30 AND SCHL <= 19 AND OCCP > 2014 THEN 0 | 0.869 | 1236 | 0.031 | 0.903 | 0.029 | 0.911 | above |
| R13 | IF OCCP <= 2014 AND WKHP > 40 AND SCHL > 19 THEN 1 | 0.810 | 1254 | 0.033 | 0.868 | 0.033 | 0.812 | ambiguous |
| R14 | IF SCHL > 21 AND WKHP > 38 AND AGEP > 32 THEN 1 | 0.787 | 1266 | 0.032 | 0.806 | 0.030 | 0.717 | below |

### D2a, resampled stream (R = 100, T = 100,000, switch at 50,000)

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 106.0 [105.5, 106.5] | 0.000 | 1,514 |
| CRR Mode A | 0.000 [0.000, 0.036] | 25 / 0 | 0 | 102.1 [100.3, 103.8] | 0.250 | 1,458 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 88 / 0 | 0 | 69.0 [65.0, 73.4] | 0.880 | 985 |
| Betting CS | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 106.0 [105.5, 106.5] | 0.000 | 1,514 |
| Binomial, Bonferroni | 0.130 [0.071, 0.212] | 80 / 13 | 9 | 49.5 [43.3, 55.8] | 0.800 | 778 |
| Binomial, size-matched* | 0.000 [0.000, 0.036] | 28 / 0 | 0 | 92.6 [87.6, 97.6] | 0.280 | 1,323 |
| Page–Hinkley, default | 0.820 [0.731, 0.890] | 100 / 86 | 0 | 43.0 [40.0, 46.1] | 1.000 | 621 |
| Page–Hinkley, size-matched* | 0.910 [0.836, 0.958] | 100 / 103 | 0 | 37.7 [34.8, 40.8] | 1.000 | 547 |
| ADWIN (default) | 0.450 [0.350, 0.553] | 82 / 45 | 0 | 59.8 [54.5, 65.3] | 0.820 | 883 |
| HDDM-A (default) | 0.500 [0.398, 0.602] | 93 / 56 | 7 | 44.8 [40.1, 49.9] | 0.930 | 685 |

### D2b, natural stream (R = 20 orders, T = 107,095, switch at 39,133)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |
| Betting CS | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Binomial, Bonferroni | 0/20 [0.000, 0.168] | 20 | 0 | 3 | 20 / 0 / 3 |
| Binomial, size-matched* | 0/20 [0.000, 0.168] | 9 | 0 | 0 | 9 / 0 / 0 |
| Page–Hinkley, default | 0/20 [0.000, 0.168] | 20 | 0 | 20 | 20 / 0 / 20 |
| Page–Hinkley, size-matched* | 1/20 [0.001, 0.249] | 20 | 1 | 20 | 20 / 1 / 20 |
| ADWIN (default) | 0/20 [0.000, 0.168] | 20 | 0 | 0 | 20 / 0 / 0 |
| HDDM-A (default) | 1/20 [0.001, 0.249] | 19 | 1 | 3 | 19 / 0 / 2 |
