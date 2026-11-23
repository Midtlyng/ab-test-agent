# Loop A protocol (written before the tuning run)

Written Thu 12 Nov 2026, before any full tuning run. A 12-experiment smoke test of the harness had been run
(seeds 1000 to 1005); it showed S5 (many extreme values) and S4a at 52/48 as weak spots. The protocol below was
fixed after that smoke test and before the full run on seeds 1000 to 1119. No real-data outcome is used.

## What may change

Only the rows marked "tune" in plan.md section 7. The grid is closed. Nothing outside it is tried.

| setting | grid | default |
|---|---|---|
| est_gap_se (check 2) | 0.5, 0.75, 1.0 | 1.0 |
| se_rel_tol (check 2) | 0.01, 0.02, 0.05 | 0.02 |
| balance_p_fail (check 1b) | 0.001, 0.01 | 0.001 |
| srm_p_warn (check 1a, no effect on the verdict) | 0.01, 0.05 | 0.01 |
| perm_border_margin (check 3) | 0, 0.005, 0.01 | 0 |
| cap_rule and cap_gap_se (check 6) | gap with 0.5 or 1.0, or keep_half | gap, 1.0 |
| cap_reference (check 6) | pooled, control | pooled |

Fixed (sourced): srm_p_fail 0.001, permutations 10,000, cap percentile 99.9, alpha 0.05, est_match_se 0.01.

`cap_reference` is new. The plan named two cap rules (gap, keep half). The smoke test showed that with a pooled
percentile, extreme values in one arm raise the cap and hide themselves. Taking the percentile from the control arm
is a third option. It is added to the grid here, on generated data, before freezing. Log it in plan.md v1.3.

## Data

Tuning seeds 1000 to 1119 for families shop and app (240 clean experiments, 360 S4b runs, at least 240 per other
mistake). Held-out seeds 5000 to 5079 for all five families, scored once after the freeze.

## Selection rule

1. Discard settings with a clean false-alarm rate above 5%.
2. Among the rest, take the highest macro detection over the detectable set (all mistakes except S1b).
3. Break ties toward the default.
Up to three rounds. Round 1 is the defaults. Rounds 2 and 3 change one group of settings each (check 2 and 3 first,
then check 6, then check 1b). Every round and its result is logged in mutation_results/loop_a_log.md.

## What is not tuned

The severity levels of the catalogue (S4a at 52/48 included). The 52/48 level is below what the sourced
threshold can see at these sample sizes: with 3,000 customers its power is about 15%. If S4a ends below the 75%
kill line the result is reported as it is. Changing the catalogue after seeing results would be moving the goalposts.
