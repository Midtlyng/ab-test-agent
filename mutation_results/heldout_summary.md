# Mutation test: heldout

Clean experiments: 400. False-alarm rate 5.2%. Warning rate 0.2%.

Per-check fail rate on clean experiments: check_assignment 0.8%, check_capped 2.2%, check_estimators 0.8%, check_narration 0.0%, check_permutation 2.0%, check_rows_codebook 0.0%

VERIFIED clean runs: 379. The 95% interval misses the true effect in 6.4% of arm comparisons (7.4% of runs).

## Detection by seeded mistake

| ID | n | detected | expected check fired |
|---|---|---|---|
| S1a | 400 | 100.0% | 100.0% |
| S1b | 320 | 6.2% | n/a |
| S2a | 1200 | 100.0% | 100.0% |
| S2b | 800 | 100.0% | 100.0% |
| S3a | 400 | 100.0% | 100.0% |
| S3b | 400 | 99.5% | 99.5% |
| S3c | 800 | 100.0% | 100.0% |
| S4a | 960 | 66.7% | 65.1% |
| S4b | 480 | 97.7% | 97.3% |
| S5 | 1200 | 100.0% | 100.0% |
| S6 | 800 | 99.4% | 99.4% |
| S7 | 398 | 100.0% | 100.0% |

Macro detection over the detectable set (all except S1b): 96.7%.

## Detection by severity

| key | n | detected | expected check | assignment | capped | estimators | narration | permutation | rows_codebook |
|---|---|---|---|---|---|---|---|---|---|
| S1a | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 2.0% | 0.0% |
| S1b | 320 | 6.2% | n/a | 0.9% | 2.2% | 0.9% | 0.0% | 2.5% | 0.0% |
| S2a@1% | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 94.8% | 0.0% | 3.8% | 100.0% |
| S2a@5% | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 7.8% | 100.0% |
| S2a@20% | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 12.2% | 100.0% |
| S2b@10% | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 20.8% | 100.0% |
| S2b@30% | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 69.8% | 100.0% |
| S3a | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 20.8% | 0.0% |
| S3b | 400 | 99.5% | 99.5% | 0.8% | 2.2% | 99.5% | 0.0% | 2.0% | 0.0% |
| S3c@x100 | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 2.0% | 0.0% |
| S3c@/100 | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 100.0% | 0.0% | 2.0% | 0.0% |
| S4a@52/48 | 320 | 18.4% | 14.7% | 14.7% | 3.1% | 0.6% | 0.0% | 1.6% | 0.0% |
| S4a@55/45 | 320 | 82.2% | 81.2% | 81.2% | 3.4% | 0.6% | 0.0% | 2.5% | 0.0% |
| S4a@60/40 | 320 | 99.4% | 99.4% | 99.4% | 4.4% | 0.3% | 0.0% | 4.1% | 0.0% |
| S4b@weak | 160 | 93.1% | 91.9% | 91.9% | 1.9% | 54.4% | 0.0% | 1.9% | 0.0% |
| S4b@medium | 160 | 100.0% | 100.0% | 100.0% | 6.9% | 89.4% | 0.0% | 4.4% | 0.0% |
| S4b@strong | 160 | 100.0% | 100.0% | 100.0% | 11.2% | 93.1% | 0.0% | 3.8% | 0.0% |
| S5@3 | 400 | 100.0% | 100.0% | 0.8% | 100.0% | 0.2% | 0.0% | 27.0% | 0.0% |
| S5@10 | 400 | 100.0% | 100.0% | 0.8% | 100.0% | 0.2% | 0.0% | 1.5% | 0.0% |
| S5@30 | 400 | 100.0% | 100.0% | 0.8% | 100.0% | 0.2% | 0.0% | 1.2% | 0.0% |
| S6@direction | 400 | 100.0% | 100.0% | 0.8% | 2.2% | 0.8% | 100.0% | 2.0% | 0.0% |
| S6@number+10% | 400 | 98.8% | 98.8% | 0.8% | 2.2% | 0.8% | 98.8% | 2.0% | 0.0% |
| S7 | 398 | 100.0% | 100.0% | 0.8% | 2.3% | 100.0% | 100.0% | 2.0% | 0.0% |

## Undetected cases

S1b (labels swapped in the file, known limit): 320 runs, 93.8% VERIFIED. Among VERIFIED runs with a true effect of at least one SE, the reported sign is wrong in 92.2%.
S4b (assignment depends on a covariate): 480 runs, 2.3% VERIFIED. Among those, wrong sign 0.0%, interval misses the truth 0.0%.

## By family

| family | clean n | false alarms | injected n | detection |
|---|---|---|---|---|
| app | 80 | 3.8% | 1520 | 95.3% |
| app_small | 80 | 2.5% | 1519 | 91.6% |
| shop | 80 | 7.5% | 1759 | 95.5% |
| shop3 | 80 | 3.8% | 1280 | 99.8% |
| shop_heavy | 80 | 8.8% | 1760 | 96.8% |

## Kill-criteria flags

- S4a detection below 75%

Thresholds: `{"alpha": 0.05, "srm_p_fail": 0.001, "srm_p_warn": 0.01, "balance_p_fail": 0.01, "est_gap_se": 0.5, "est_match_se": 0.01, "se_rel_tol": 0.02, "perm_B": 10000, "perm_border_margin": 0.0, "p_consistency_tol": 0.01, "cap_percentile": 99.9, "cap_gap_se": 1.0, "cap_rule": "gap", "cap_reference": "control"}`
