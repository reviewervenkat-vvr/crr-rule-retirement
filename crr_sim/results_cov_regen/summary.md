# CRR real-data results

*Methods marked * use thresholds tuned on the synthetic N0 cell; they are not size-matched on these data.*

## Folktables coverage_CA2014_CA2018

Rule base (15 rules; SEX and RAC1P excluded). Degraded after the switch (exact, full rule base): [0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 13, 14]

| Rule | Antecedent → class | Floor τ | Validation n | Share A | π pool A | Share B | π pool B | Ref. label B |
|---|---|---|---|---|---|---|---|---|
| R0 | IF PINCP > 28000 AND ESR == 1 AND MIL == 4 THEN 0 | 0.879 | 1099 | 0.036 | 0.917 | 0.044 | 0.831 | below |
| R1 | IF SCHL > 21 AND AGEP <= 58 AND MIL == 4 THEN 0 | 0.833 | 839 | 0.032 | 0.876 | 0.033 | 0.833 | ambiguous |
| R2 | IF PINCP > 25000 AND AGEP <= 55 THEN 0 | 0.780 | 983 | 0.031 | 0.807 | 0.035 | 0.731 | below |
| R3 | IF SCHL > 20 AND AGEP <= 28 THEN 0 | 0.862 | 887 | 0.029 | 0.899 | 0.032 | 0.798 | below |
| R4 | IF PINCP > 21600 AND ESR == 1 AND SCHL > 15 THEN 0 | 0.834 | 1347 | 0.043 | 0.874 | 0.051 | 0.770 | below |
| R5 | IF ESP == 1 AND CIT == 1 AND MIG == 1 THEN 0 | 0.779 | 942 | 0.032 | 0.789 | 0.034 | 0.799 | above |
| R6 | IF SCHL > 20 AND MAR == 1 AND PINCP <= 10000 THEN 0 | 0.846 | 1034 | 0.031 | 0.904 | 0.036 | 0.866 | above |
| R7 | IF ESR == 1 AND PINCP > 19200 AND SCHL > 14 THEN 0 | 0.813 | 954 | 0.029 | 0.838 | 0.034 | 0.748 | below |
| R8 | IF ESR == 1 AND AGEP <= 24 AND SCHL > 18 THEN 0 | 0.796 | 1168 | 0.035 | 0.845 | 0.036 | 0.734 | below |
| R9 | IF ESR == 1 AND PINCP > 16200 AND FER == 0 THEN 0 | 0.741 | 1140 | 0.038 | 0.801 | 0.033 | 0.698 | below |
| R10 | IF ESR == 1 AND MAR == 1 AND SCHL > 15 THEN 0 | 0.742 | 1405 | 0.049 | 0.789 | 0.043 | 0.729 | ambiguous |
| R11 | IF ESR == 1 AND CIT == 5 AND PINCP > 8400 THEN 0 | 0.692 | 930 | 0.030 | 0.748 | 0.021 | 0.608 | below |
| R12 | IF ESR == 1 AND AGEP <= 24 AND NATIVITY == 1 THEN 0 | 0.704 | 1001 | 0.031 | 0.759 | 0.034 | 0.705 | below |
| R13 | IF MAR == 1 AND PINCP <= 0 AND SCHL > 16 THEN 0 | 0.813 | 1017 | 0.032 | 0.821 | 0.033 | 0.774 | below |
| R14 | IF ESR == 1 AND AGEP <= 34 THEN 0 | 0.643 | 944 | 0.031 | 0.729 | 0.030 | 0.571 | below |

### D2a, resampled stream (R = 100, T = 100,000, switch at 50,000)

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 1037.0 [1035.9, 1038.2] | 0.000 | 2,199 / 1,638 / 1,733 / 1,611 / 2,551 / 1,727 / 1,783 / 1,645 / 2,132 / 1,042 / 1,636 / 1,520 |
| CRR Mode A | 0.000 [0.000, 0.036] | 48 / 0 | 0 | 1029.3 [1026.1, 1032.5] | 0.040 | 2,199 / 1,638 / 1,733 / 1,602 / 2,541 / 1,671 / 1,783 / 1,684 / 2,142 / 1,041 / 1,620 / 1,529 |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 327 / 0 | 0 | 828.1 [811.3, 843.1] | 0.273 | 1,365 / 1,676 / 2,257 / 1,058 / 1,503 / 2,418 / 1,900 / 2,074 / 2,227 / 1,059 / 1,602 / 1,602 |
| Betting CS | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 1036.9 [1035.7, 1038.1] | 0.000 | 2,199 / 1,638 / 1,715 / 1,612 / 2,562 / 1,728 / 1,783 / 1,646 / 2,132 / 1,043 / 1,636 / 1,520 |
| Binomial, Bonferroni | 0.090 [0.042, 0.164] | 629 / 9 | 6 | 529.9 [503.9, 557.7] | 0.523 | 1,161 / 1,627 / 1,999 / 634 / 903 / 1,644 / 1,335 / 2,806 / 2,499 / 838 / 1,332 / 1,452 |
| Binomial, size-matched* | 0.000 [0.000, 0.036] | 195 / 0 | 0 | 908.8 [887.9, 928.5] | 0.163 | 1,954 / 1,649 / 1,847 / 1,309 / 1,988 / 1,940 / 1,674 / 1,944 / 2,211 / 974 / 1,599 / 1,547 |
| Page–Hinkley, default | 0.480 [0.379, 0.582] | 1041 / 58 | 2 | 311.9 [303.2, 319.8] | 0.860 | 673 / 1,532 / 1,779 / 585 / 480 / 822 / 456 / 625 / 1,697 / 458 / 1,359 / 294 |
| Page–Hinkley, size-matched* | 0.590 [0.487, 0.687] | 1071 / 75 | 3 | 273.7 [265.7, 281.4] | 0.884 | 600 / 1,381 / 1,619 / 524 / 425 / 724 / 418 / 546 / 1,619 / 401 / 1,286 / 255 |
| ADWIN (default) | 0.140 [0.079, 0.224] | 817 / 14 | 0 | 338.5 [322.8, 354.6] | 0.681 | 485 / 1,660 / 2,846 / 440 / 383 / 1,818 / 496 / 1,216 / 2,628 / 615 / 1,638 / 308 |
| HDDM-A (default) | 0.380 [0.285, 0.483] | 866 / 47 | 33 | 300.5 [286.5, 313.8] | 0.720 | 709 / 1,653 / 1,899 / 507 / 400 / 1,342 / 437 / 1,112 / 2,435 / 286 / 1,534 / 290 |

### D2b, natural stream (R = 20 orders, T = 99,813, switch at 30,536)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 81 | 0 | 0 | 81 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 78 | 0 | 0 | 78 / 0 / 0 |
| Betting CS | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Binomial, Bonferroni | 0/20 [0.000, 0.168] | 141 | 0 | 0 | 141 / 0 / 0 |
| Binomial, size-matched* | 0/20 [0.000, 0.168] | 50 | 0 | 0 | 50 / 0 / 0 |
| Page–Hinkley, default | 6/20 [0.119, 0.543] | 183 | 6 | 19 | 183 / 6 / 19 |
| Page–Hinkley, size-matched* | 10/20 [0.272, 0.728] | 185 | 10 | 28 | 185 / 10 / 28 |
| ADWIN (default) | 0/20 [0.000, 0.168] | 141 | 0 | 6 | 141 / 0 / 6 |
| HDDM-A (default) | 9/20 [0.231, 0.685] | 150 | 11 | 14 | 153 / 2 / 11 |

## Folktables coverage_CA2018_TX2018

Rule base (15 rules; SEX and RAC1P excluded). Degraded after the switch (exact, full rule base): []

| Rule | Antecedent → class | Floor τ | Validation n | Share A | π pool A | Share B | π pool B | Ref. label B |
|---|---|---|---|---|---|---|---|---|
| R0 | IF SCHL > 21 AND AGEP <= 50 THEN 0 | 0.806 | 787 | 0.028 | 0.836 | 0.023 | 0.934 | above |
| R1 | IF PINCP > 28100 AND NATIVITY == 1 THEN 0 | 0.820 | 843 | 0.031 | 0.818 | 0.040 | 0.932 | above |
| R2 | IF ESP == 1 AND CIT == 1 THEN 0 | 0.746 | 992 | 0.038 | 0.800 | 0.042 | 0.876 | above |
| R3 | IF SCHL > 20 AND MAR == 1 AND CIT == 1 THEN 0 | 0.828 | 1009 | 0.035 | 0.884 | 0.047 | 0.936 | above |
| R4 | IF PINCP > 23000 AND AGEP <= 30 THEN 0 | 0.704 | 928 | 0.032 | 0.791 | 0.029 | 0.920 | above |
| R5 | IF PINCP > 25000 AND ESR == 1 AND AGEP > 33 THEN 0 | 0.733 | 866 | 0.032 | 0.752 | 0.030 | 0.940 | above |
| R6 | IF SCHL > 20 AND AGEP <= 30 THEN 0 | 0.721 | 880 | 0.030 | 0.795 | 0.021 | 0.944 | above |
| R7 | IF PINCP > 23000 AND ESR == 1 THEN 0 | 0.722 | 857 | 0.031 | 0.760 | 0.031 | 0.932 | above |
| R8 | IF ESR == 1 AND AGEP <= 20 AND CIT == 1 THEN 0 | 0.681 | 1083 | 0.037 | 0.740 | 0.044 | 0.862 | above |
| R9 | IF SCHL > 20 AND PINCP <= 10700 THEN 0 | 0.652 | 823 | 0.031 | 0.690 | 0.020 | 0.865 | above |
| R10 | IF PINCP > 18000 AND ESR == 1 AND PINCP <= 20000 THEN 0 | 0.659 | 963 | 0.035 | 0.737 | 0.034 | 0.906 | above |
| R11 | IF ESR == 1 AND ANC == 4 AND MIL == 4 THEN 0 | 0.668 | 797 | 0.030 | 0.739 | 0.033 | 0.869 | above |
| R12 | IF ESR == 1 AND SCHL > 18 AND AGEP <= 30 THEN 0 | 0.668 | 815 | 0.030 | 0.708 | 0.026 | 0.926 | above |
| R13 | IF MAR == 1 AND SCHL > 18 AND PINCP <= 6200 THEN 0 | 0.718 | 906 | 0.030 | 0.732 | 0.033 | 0.887 | above |
| R14 | IF AGEP <= 22 AND SCHL > 18 THEN 0 | 0.718 | 880 | 0.032 | 0.735 | 0.023 | 0.940 | above |

### D2a, resampled stream (R = 100, T = 100,000, switch at 50,000)

| Method | Runs with a false retirement | Retirements (justified / false) | Before the switch | EE | Recall (degraded rules) | Mean firings to retirement, degraded rules |
|---|---|---|---|---|---|---|
| No maintenance | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| CRR Mode A | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| CRR Mode B-F | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| Betting CS | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 3.9 [3.9, 4.0] | — | — |
| Binomial, Bonferroni | 0.040 [0.011, 0.099] | 8 / 4 | 12 | 3.8 [3.7, 3.9] | — | — |
| Binomial, size-matched* | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| Page–Hinkley, default | 0.010 [0.000, 0.054] | 0 / 1 | 1 | 3.9 [3.9, 4.0] | — | — |
| Page–Hinkley, size-matched* | 0.050 [0.016, 0.113] | 1 / 5 | 6 | 3.9 [3.9, 4.0] | — | — |
| ADWIN (default) | 0.000 [0.000, 0.036] | 0 / 0 | 0 | 3.9 [3.9, 4.0] | — | — |
| HDDM-A (default) | 0.420 [0.322, 0.523] | 4 / 56 | 54 | 3.9 [3.8, 3.9] | — | — |

### D2b, natural stream (R = 20 orders, T = 77,177, switch at 27,713)

| Method | Runs with a false retirement | Justified | False | Ambiguous | Retired after the switch, by reference label of the rule (below / above / ambiguous) |
|---|---|---|---|---|---|
| No maintenance | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode A | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| CRR Mode B-F | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Betting CS | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Binomial, Bonferroni | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Binomial, size-matched* | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Page–Hinkley, default | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| Page–Hinkley, size-matched* | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| ADWIN (default) | 0/20 [0.000, 0.168] | 0 | 0 | 0 | 0 / 0 / 0 |
| HDDM-A (default) | 1/20 [0.001, 0.249] | 0 | 1 | 0 | 0 / 0 / 0 |

## Stream elec2 (descriptive; 36,250 monitored records, 15 rules)

| Method | Retirements | Rules retired | First retirement (stream step) |
|---|---|---|---|
| CRR Mode A | 9 | R10, R11, R12, R1, R8, R6, R0, R3, R5 | 6599 |
| CRR Mode B-F | 10 | R12, R10, R11, R1, R8, R0, R6, R3, R5, R9 | 2502 |
| Betting CS | 6 | R6, R0, R3, R10, R8, R1 | 11146 |
| Binomial, Bonferroni | 11 | R12, R10, R11, R1, R0, R8, R3, R6, R5, R9, R13 | 2828 |
| Binomial, size-matched* | 9 | R12, R10, R11, R1, R8, R0, R6, R3, R5 | 6431 |
| Page–Hinkley, default | 9 | R12, R11, R1, R8, R0, R6, R3, R5, R10 | 2819 |
| Page–Hinkley, size-matched* | 9 | R12, R11, R1, R8, R0, R6, R3, R5, R10 | 2505 |
| ADWIN (default) | 10 | R12, R11, R10, R1, R8, R0, R6, R5, R3, R9 | 2290 |
| HDDM-A (default) | 13 | R12, R14, R11, R13, R10, R8, R1, R0, R5, R6, R3, R7, R9 | 2025 |
