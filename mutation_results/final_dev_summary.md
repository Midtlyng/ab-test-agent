# Mutation test: final_dev

Clean experiments: 240. False-alarm rate 1.7%. Warning rate 0.4%.

Per-check fail rate on clean experiments: check_assignment 0.4%, check_capped 0.8%, check_estimators 0.4%, check_narration 0.0%, check_permutation 0.0%, check_rows_codebook 0.0%

VERIFIED clean runs: 236. The 95% interval misses the true effect in 5.1% of arm comparisons (5.1% of runs).

## Detection by seeded mistake

| ID | n | detected | expected check fired |
|---|---|---|---|
| S1a | 240 | 100.0% | 100.0% |
| S1b | 240 | 2.1% | n/a |
| S2a | 720 | 100.0% | 100.0% |
| S2b | 480 | 100.0% | 100.0% |
| S3a | 240 | 100.0% | 100.0% |
| S3b | 240 | 100.0% | 100.0% |
| S3c | 480 | 100.0% | 100.0% |
| S4a | 720 | 69.7% | 68.9% |
| S4b | 360 | 95.0% | 94.7% |
| S5 | 720 | 100.0% | 100.0% |
| S6 | 480 | 99.6% | 99.6% |
| S7 | 240 | 100.0% | 100.0% |

Macro detection over the detectable set (all except S1b): 96.8%.

## Detection by severity

| key | n | detected | expected check | assignment | capped | estimators | narration | permutation | rows_codebook |
|---|---|---|---|---|---|---|---|---|---|
| S1a | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 0.0% | 0.0% |
| S1b | 240 | 2.1% | n/a | 0.4% | 0.8% | 0.4% | 0.0% | 0.4% | 0.0% |
| S2a@1% | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 99.6% | 0.0% | 4.2% | 100.0% |
| S2a@5% | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 6.2% | 100.0% |
| S2a@20% | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 10.8% | 100.0% |
| S2b@10% | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 28.7% | 100.0% |
| S2b@30% | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 78.8% | 100.0% |
| S3a | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 20.0% | 0.0% |
| S3b | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 0.0% | 0.0% |
| S3c@x100 | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 0.0% | 0.0% |
| S3c@/100 | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 0.0% | 0.0% | 0.0% |
| S4a@52/48 | 240 | 14.6% | 12.1% | 12.1% | 0.8% | 0.8% | 0.0% | 0.8% | 0.0% |
| S4a@55/45 | 240 | 94.6% | 94.6% | 94.6% | 0.8% | 0.4% | 0.0% | 2.9% | 0.0% |
| S4a@60/40 | 240 | 100.0% | 100.0% | 100.0% | 1.7% | 0.4% | 0.0% | 4.6% | 0.0% |
| S4b@weak | 120 | 85.0% | 84.2% | 84.2% | 0.8% | 72.5% | 0.0% | 2.5% | 0.0% |
| S4b@medium | 120 | 100.0% | 100.0% | 100.0% | 0.8% | 96.7% | 0.0% | 0.0% | 0.0% |
| S4b@strong | 120 | 100.0% | 100.0% | 100.0% | 2.5% | 99.2% | 0.0% | 1.7% | 0.0% |
| S5@3 | 240 | 100.0% | 100.0% | 0.4% | 100.0% | 0.4% | 0.0% | 12.9% | 0.0% |
| S5@10 | 240 | 100.0% | 100.0% | 0.4% | 100.0% | 0.4% | 0.0% | 0.0% | 0.0% |
| S5@30 | 240 | 100.0% | 100.0% | 0.4% | 100.0% | 0.4% | 0.0% | 0.0% | 0.0% |
| S6@direction | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 0.4% | 100.0% | 0.0% | 0.0% |
| S6@number+10% | 240 | 99.2% | 99.2% | 0.4% | 0.8% | 0.4% | 99.2% | 0.0% | 0.0% |
| S7 | 240 | 100.0% | 100.0% | 0.4% | 0.8% | 100.0% | 100.0% | 0.0% | 0.0% |

## Undetected cases

S1b (labels swapped in the file, known limit): 240 runs, 97.9% VERIFIED. Among VERIFIED runs with a true effect of at least one SE, the reported sign is wrong in 94.1%.
S4b (assignment depends on a covariate): 360 runs, 5.0% VERIFIED. Among those, wrong sign 0.0%, interval misses the truth 0.0%.

## By family

| family | clean n | false alarms | injected n | detection |
|---|---|---|---|---|
| app | 120 | 0.8% | 2280 | 95.1% |
| shop | 120 | 2.5% | 2640 | 95.2% |

## Kill-criteria flags

- S4a detection below 75%

Thresholds: `{"alpha": 0.05, "srm_p_fail": 0.001, "srm_p_warn": 0.01, "balance_p_fail": 0.01, "est_gap_se": 0.5, "est_match_se": 0.01, "se_rel_tol": 0.02, "perm_B": 10000, "perm_border_margin": 0.0, "p_consistency_tol": 0.01, "cap_percentile": 99.9, "cap_gap_se": 1.0, "cap_rule": "gap", "cap_reference": "control"}`
