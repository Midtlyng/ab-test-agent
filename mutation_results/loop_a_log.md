# Loop A log (tuning on generated data)

Thu 12 Nov 2026. Protocol: `docs/loop_a_protocol.md` (written before the tuning runs; see M14 for the smoke test that came first).
Dev seeds 1000 to 1119, families shop and app. 240 clean experiments. No held-out seed or variant used for tuning.
Selection rule: drop settings with clean false alarms above 5%, then take the highest detection, ties toward the default.

## Round 1. Defaults, full run (`the round 1 summary, kept outside this repo`)

False alarms 0.4% (1 of 240, check 1). The 95% interval missed the true effect in 5.0% of arm comparisons.
Detection: S1a, S2a, S2b, S3a, S3b, S3c, S7 all 100%. S4b 91.1%. **S4a 69.2%. S5 15.0%.** S1b 0.8% (known limit).
S6 (97.7%) is superseded: the number fault used one position in every experiment (M16), and check 5 matched numbers too loosely (M17).
Both were fixed after round 1 and before round 2. The confirmation run below has the corrected S6.

## Round 2. Check 6, restricted to S5 plus the 240 clean experiments

| variant | false alarms (all checks) | check 6 false alarms | S5 with 3 / 10 / 30 extreme values | S5 pooled |
|---|---|---|---|---|
| default: pooled percentile, gap 1.0 | 0.4% | 0.0% | 44.2 / 0.4 / 0.4 | 15.0% |
| A: control-arm percentile, gap 1.0 | 1.2% | 0.8% | 100 / 100 / 100 | 100% |
| B: control-arm percentile, gap 0.5 | **10.0%** | 9.6% | 100 / 100 / 100 | 100% |
| C: control-arm percentile, keep half | 0.8% | 0.4% | 22.5 / 100 / 100 | 74.2% |
| D: pooled percentile, gap 0.5 | 4.2% | 3.8% | 47.9 / 0.4 / 0.4 | 16.2% |
| E: pooled percentile, keep half | 0.4% | 0.0% | 17.5 / 0.4 / 0.4 | 6.1% |

B is out (above 5%). Of the rest, A detects most. **Chosen: A (cap_reference = control, cap_rule = gap, cap_gap_se = 1.0).**
Why the pooled percentile fails: extreme values in one arm raise the pooled cap and hide themselves.
`cap_reference` was not in the plan. It was added to the grid before the run (protocol) and goes into plan v1.3.

## Round 3. Check 2 and the balance test, restricted to S4b, S4a at 52/48 and the clean experiments (all with variant A)

| variant | false alarms | S4a 52/48 | S4b weak | S4b medium | S4b strong |
|---|---|---|---|---|---|
| A alone (defaults for check 1 and 2) | 1.2% | (round 1: 12.9%) | (round 1: 73.3%) | (100%) | (100%) |
| G: est_gap_se 0.75 | 1.2% | 13.8% | 75.0% | 100% | 100% |
| H: est_gap_se 0.5 | 1.7% | 14.6% | 81.7% | 100% | 100% |
| I: balance_p_fail 0.01 | 1.2% | 13.8% | 84.2% | 100% | 100% |
| J: est_gap_se 0.5 and balance_p_fail 0.01 | 1.7% | 14.6% | 85.0% | 100% | 100% |

All under 5%. **Chosen: J.** Unchanged (no false alarms or detection difference on dev data, so the default stays by the tie rule):
se_rel_tol 0.02, perm_border_margin 0, srm_p_warn 0.01, p_consistency_tol 0.01. Fixed by source: srm_p_fail 0.001, 10,000 permutations, cap percentile 99.9.
Expected false alarms from the balance test alone are about 1% under random assignment. The dev data showed 0 extra in 120 shop experiments, which is within chance (probability about 0.3).

## Confirmation run on the chosen settings (`final_dev_summary.md`)

False alarms 1.7% (4 of 240: check 6 on 2, check 1 on 1, check 2 on 1). Interval misses 5.1%.
Detection: S1a, S2a, S2b, S3a, S3b, S3c, S7 100%. S5 100%. S6 99.6% (number change 99.2%, direction 100%). S4b 95.0%. **S4a 69.7%.**
Macro detection over the detectable set 96.8%. S1b 2.1% detected (known limit; the reported sign is wrong in 94.1% of VERIFIED runs with a material effect).
Kill-criteria flag: S4a below 75%. By severity it is 14.6% at 52/48, 94.6% at 55/45, 100% at 60/40. The 52/48 level is below what the sourced
threshold (p < 0.001) can see at 600 to 5,000 customers (power about 15% at 3,000). The catalogue was not changed.

## Freeze

thresholds.json frozen, SHA-256 `61e5dba8ee0d4a9ba67b23ef7040e9a3b9c05b5a26f68bf3cada7b545fee8e53`. The verifiers refuse to run if the file changes.
Held-out scoring: seeds 5000 to 5079, families shop, app, shop3, shop_heavy, app_small. Run once (`heldout_summary.md`).

## Held-out scoring (once; `heldout_summary.md`, `heldout_scored.json`)

Seeds 5000 to 5079 for shop, app (dev families, new seeds) and for the three held-out variants shop3, shop_heavy and app_small.
400 clean experiments. Thresholds frozen (SHA-256 above). Nothing was changed afterwards.

| | dev (tuned on) | held-out |
|---|---|---|
| clean false alarms | 1.7% (4 of 240) | **5.2% (21 of 400)** |
| 95% interval misses the truth (VERIFIED clean runs, per arm) | 5.1% | **6.4%** (7.4% of runs) |
| macro detection, detectable set | 96.8% | **96.7%** |
| S4a (arm sizes off) | 69.7% | **66.7%** (52/48: 18.4%, 55/45: 82.2%, 60/40: 99.4%) |
| S4b (assignment depends on a covariate) | 95.0% | 97.7% |
| S5 (extreme values) | 100% | 100% |
| S6 (narration) | 99.6% | 99.4% |
| S1a, S2a, S2b, S3a, S3c, S7 | 100% | 100% |
| S3b (negated) | 100% | 99.5% |

Plan section 9 lines on generated data: detection under 75% for a mistake: **S4a, yes** (the 52/48 level, see below). False alarms over 10%: no (5.2%).
Interval misses over 10%: no (6.4%). The fourth line (five reruns on real data disagree) is for P8.

What to say about it:

- **False alarms are higher on held-out data than on dev data** (5.2% against 1.7%), as expected after tuning. By family: shop 7.5%, shop_heavy 8.8%,
  app 3.8%, shop3 3.8%, app_small 2.5% (80 clean experiments each, so each figure is rough). By check: check 6 on 9 experiments (2.2%, five of them in shop_heavy),
  check 3 on 8 (2.0%, three in shop_heavy and three in shop3), checks 1 and 2 on 3 each. Heavy tails and rare yes/no outcomes cost false alarms. Nothing is retuned.
  Expect roughly one clean real-data run in twenty to come out NOT VERIFIED, and more on a dataset with a heavy-tailed outcome.
- **S4a at 52/48 is below the sensitivity of the sourced threshold**, not a bug: with 3,000 customers a 2-point imbalance has about 15% power at p < 0.001. Detection rises to 82% (55/45) and 99% (60/40).
  The catalogue was fixed before any run and was not changed.
- **S3b**: 2 of 400 misses. In both, the true primary estimate is within 0.003 SE of zero (conversion differs by about one customer), so negating it is inside the 0.01 SE rounding tolerance of check 2.
- **S1b** (labels swapped in the file): 93.8% VERIFIED, reported sign wrong in 92.2% of those with a material effect. Known limit. Only the expectation gap can show it.
- Check 5 (dev measurement, 1,440 altered texts): a changed number goes unseen in 0.28%, all gaps near zero where the new value coincides with a neighbour.

Rounds 1 to 3 were produced by earlier versions of the code (round 1 before the check 5 and S6 fixes). Their summaries (`round1`, `r2A` to `r2E`, `r3G` to `r3J`) are the record. The per-run files of those rounds are not kept in the repo. `final_dev.jsonl` and `heldout.jsonl` are, one JSON record per run.
