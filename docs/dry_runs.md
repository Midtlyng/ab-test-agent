# Dry runs A to C of /analyse-test

Build-session document, written by the Orchestrator on 5 Dec 2026. Sources:
- `runs/_dry_a/`, `runs/_dry_b/` and `runs/_dry_c/`: record.md, report.md, audit.md, verdict_core.json,
  verdict.json and results/analysis.json;
- `~/Developer/_dry_truth/`: `_dry_a_truth.json`, `_dry_b_truth.json`, `_dry_c_truth.json`, `_dry_b_plan.md`
  and `_dry_b_analysis_before_mutation.json`.

After this document was committed, all six dry-run folders (`runs/_dry_a`, `_dry_b`, `_dry_c`, `_dry_src_a`,
`_dry_src_b`, `_dry_src_c`) were moved to `~/Developer/_dry_truth/runs/`. They were never in git
(`runs/_dry_*/` is git-ignored).

## Purpose

The dry runs test `/analyse-test` (reuse path) on generated data before any graded run. Each run's data came
from `src/03_make_data.py`, and the dry runs used held-out seeds 7001 to 7003. Each truth file was moved out of
the repo to `~/Developer/_dry_truth/` before its run, and was not read in this project until the run had
finished. The expectation in every dry run was a dummy ("Dummy expectation for dry run X. Not a forecast."), so
the Expectation and result section of each report tests nothing.

How the numbers below were made:
- Estimates come from each run's `results/analysis.json`. Conversion figures are given x100 in percentage points
  (pp). Spend figures are in the outcome's own units, because the generated design gives no unit.
- True effects are `truth.effects` in the truth file.
- "Covers" is my comparison, in this build session, of the stored `ci_low` and `ci_high` with the true value.
  It was a one-off check, not a script in `src/`.

## Dry run A

- Date: 4 Dec 2026 (set-up 11:33). Seed 7001, family shop3, 5,181 rows.
- Scenario: `--effect random`. The generator drew the level null (truth `spec.effect_level`), so every true
  effect is 0.
- Command: `--pauses none`. Mutation: none.
- Verdict: VERIFIED in both verdict_core.json and verdict.json. No failed checks.
- Headline (conversion, email_a versus control): estimated effect 1.42 pp, 95% interval -0.17 to 3.00 pp,
  p = 0.081. The true effect is 0, and the interval covers it.
- RECALL: dry run A predates the three-line RECALL format (f2032f1).
  - The analyst wrote a free-text RECALL heading ("I have no memory of published results for this file ...
    I know Hillstrom results exist in general, but I did not use them"). The Orchestrator treated it as no
    recall.
  - The auditor wrote that the data look like Hillstrom and that it remembers published results exist,
    with no numbers.
- Stops:
  1. A first attempt stopped at stage 1, because `10_prepare_run.py` refused the name `_dry_a` (leading
     underscore). Nothing was written. Fixed in e9424ae, then the run was started again.
  2. The run stopped at stage 9 on the auditor's RECALL. Emil said "go" and the run was finished.
- MISTAKE: none was raised under that heading. The analyst reported that it had listed `runs/_dry_src_a/` while
  looking for the data file. The listing showed that an expectation.md existed there, and the analyst did not
  open it. Logged later as M49.
- Audit: 3 flags (F1 to F3) and 12 notes (N1 to N12). The auditor's reply listed only 9 of the 12 notes; the
  gap was in the reply, not in audit.md.

## Dry run B

- Date: 4 Dec 2026 (set-up 12:07). Seed 7002, family shop3, 5,431 rows.
- Scenario: `--effect random`. The generator drew the level small. Both arms have non-zero true effects on both
  outcomes.
- Command: `--pauses all`. The analyst ran step by step, and Emil gave a "go" between stages.
- Mutation: S3b "negate", on conversion / email_a (the headline).
  - The mutation was planted by Emil from a separate terminal at 12:48, after stage 5 and before stage 6. The
    plan for it was kept outside the repo in `_dry_b_plan.md`, and the Orchestrator was not told.
  - It flipped the sign of the estimate and the relative change and mirrored the interval. The SE and p were
    unchanged.
  - The pre-mutation file was saved as `_dry_b_analysis_before_mutation.json`.
- The mutation was caught twice:
  1. check_estimators failed with "conversion/email_a: reported estimate 0.003496 vs recomputed -0.003496".
  2. Before Emil explained, the Orchestrator found the change itself and stopped. It compared file times
     (analysis.json written at 12:48:11, after the analyst's last reply and the Orchestrator's key check at
     12:47:33, and before stage 6 at 12:48:37). It also found that the analyst's own derived/effects_block.json,
     results/effects.csv and results/writeup.md still carried the negative value.
- check_permutation passed, as the plan predicted (p unchanged).
- Verdict: NOT VERIFIED.
  - verdict_core.json: failed check_estimators only, the result the mutation plan expected.
  - verdict.json: failed check_estimators and check_narration. check_narration failed on seven subgroup interval
    bounds written without a unit after them (M52), which is unrelated to the mutation.
- Headline (conversion, email_a versus control), from the pre-mutation backup: estimated effect -0.35 pp,
  95% interval -2.46 to 1.76 pp, p = 0.745. The true effect is 0.77 pp, and the interval covers it.
  - The report carries the mutated figure: +0.35 pp, interval -1.76 to 2.46 pp. That interval also covers
    0.77 pp.
  - Coverage in the table below uses the pre-mutation backup.
- RECALL: every analyst step and the auditor began "RECALL: dataset recognised, no numbers recalled".
- Stops and MISTAKEs:
  1. After step 1: MISTAKE. The analyst opened `runs/_dry_b/expectation.md` (the dummy). Its content reached the
     Orchestrator through the reply. Logged by Emil's instruction (M51).
  2. At stage 6: the run stopped on the unexplained change to analysis.json (the mutation). Emil explained it
     and said to go on.
  3. At stage 8: MISTAKE (Orchestrator). check_narration failed on the Orchestrator's own subgroup wording. It
     was not fixed, because the command forbids editing the plain-words section after stage 8.
- Audit: 6 flags (F1 to F6) and 10 notes (N1 to N10).
  - F1: writeup.md and report.md give the headline with opposite signs, which is the mutation showing.
  - F2: only one failed check was named in the plain words (M53).

## Dry run C

- Date: 5 Dec 2026 (set-up 00:07). Seed 7003, family shop3, 5,929 rows.
- Scenario: `--effect medium`. Both arms have non-zero true effects. The sign for email_a on conversion is
  negative.
- Command: `--pauses none`. Mutation: none.
- Verdict: VERIFIED in both verdict_core.json and verdict.json. No failed checks.
- Headline (conversion, email_a versus control): estimated effect -0.90 pp, 95% interval -2.37 to 0.58 pp,
  p = 0.235. The true effect is -0.99 pp, and the interval covers it.
- RECALL: the analyst and the auditor both began "RECALL: dataset recognised, no numbers recalled".
- Stops: none. MISTAKE: none.
- Hook log: 57 lines at stage 0 and 57 at stage 10. No call was blocked.
- Audit: 3 flags (F1 to F3) and 8 notes (N1 to N8).
  - F1: the size word "small".
  - F2: the subgroup outcome was not fixed in advance.
  - F3: the email_b result is not corrected for several comparisons.

## Coverage of the true effects

| run | outcome | arm | estimate | 95% interval | p | true effect | covered |
|---|---|---|---|---|---|---|---|
| A | conversion (pp) | email_a | 1.42 | -0.17 to 3.00 | 0.081 | 0 | yes |
| A | conversion (pp) | email_b | 1.95 | 0.31 to 3.59 | 0.020 | 0 | **no** |
| A | spend | email_a | 0.00 | -0.94 to 0.94 | 0.994 | 0 | yes |
| A | spend | email_b | 0.10 | -0.88 to 1.09 | 0.839 | 0 | yes |
| B (pre-mutation) | conversion (pp) | email_a | -0.35 | -2.46 to 1.76 | 0.745 | 0.77 | yes |
| B (pre-mutation) | conversion (pp) | email_b | -0.51 | -2.61 to 1.58 | 0.631 | 0.90 | yes |
| B (pre-mutation) | spend | email_a | -0.47 | -2.75 to 1.82 | 0.688 | 1.16 | yes |
| B (pre-mutation) | spend | email_b | -0.36 | -2.85 to 2.13 | 0.777 | -0.09 | yes |
| C | conversion (pp) | email_a | -0.90 | -2.37 to 0.58 | 0.235 | -0.99 | yes |
| C | conversion (pp) | email_b | 1.72 | 0.09 to 3.36 | 0.039 | 1.72 | yes |
| C | spend | email_a | 1.85 | -0.45 to 4.15 | 0.115 | 0.76 | yes |
| C | spend | email_b | 1.98 | -0.18 to 4.14 | 0.072 | 3.80 | yes |

Eleven of the twelve intervals cover the true effect. With twelve intervals, one miss is about what 95%
intervals are expected to give. These three runs are far too few to say anything about how well the intervals
are calibrated.

## Findings and fixes

| finding | where found | fixed in | M |
|---|---|---|---|
| Run name with a leading "_" refused by `runprep.py` | A, stage 1 | e9424ae | M46 |
| Any RECALL stopped the run, so a Hillstrom run would always stop | A, stage 9 | f2032f1 | M47 |
| Write-up led with the arm that crossed alpha, not the headline arm | A, audit F2 | f2032f1 | M48 |
| Analyst listed a folder outside its run folder | A, stage 5 | f2032f1 | M49 |
| Headline rule worded two ways in writeup.md and report.md | A, audit N6 | f2032f1 | M50 |
| No fixed sentence saying no multiple-testing correction was made | after A, by Emil's instruction | c237612 | none |
| Analyst opened the run's expectation.md; only an instruction forbade it | B, step 1 | 2dcb0cd | M51 |
| Subgroup interval bounds without a unit failed check 5 | B, stage 8 | 2dcb0cd | M52 |
| Plain words named only one of two failed checks | B, audit F2 | 2dcb0cd | M53 |
| Contract left n_groups, pooled_sd, the balance control column, relative_change scale and a missing checksum_file undefined; conclusions typed as fixed text | B, audit N4, N5, F4 | 2dcb0cd | M54 |
| Hook unit tests wrote to the tracked hook log | build session after B | 53df896 | M55 |
| Contract's fixed check_narration sentence quoted the plain-words heading | C, audit N1 (also noted by the Orchestrator in B, stage 7 choice 4, and present in A's report) | 431fecd | M56 |
| Size word "small" with no definition | C, audit F1 | 431fecd | M57 |
| Helper modules in the run's src/ not numbered | C, audit N6 | 431fecd | none |
| Unit name "spend units" invented where design.json gives none | C, record.md (Orchestrator choice) and audit | 431fecd | none |

## What the dry runs show

In dry run A, email_b on conversion had p = 0.020 and an interval above zero, but its true effect is 0. In dry
run C, email_b on conversion had p = 0.039 and an interval above zero, and its true effect is 1.72 pp. Both
p-values are below 0.05 and both runs are VERIFIED, so the tool's output does not tell these two cases apart.
Nothing in a single run could. The reports say so:
- Dry run A's report: "There are four main comparisons with no adjustment for testing several at once, so one
  clear result among them should be read with care."
- Dry run C's report: the fixed sentence "No correction was made for testing several arms and outcomes. With
  several comparisons, one of them can cross the significance line by chance alone", followed by "The result
  for email_b is close to the line, so it could be one of those". Its audit flag F3 adds that VERIFIED is not
  support for email_b.

VERIFIED means that the listed checks passed, so that the numbers were computed correctly from the file. It
does not mean that an estimated effect is real.

The mutation in dry run B shows the other side. A wrong sign on the headline was caught by check_estimators,
which recomputes from the raw file. It was also caught by the Orchestrator's own check of file times.

## Limits

- The generated data are Hillstrom-shaped (family shop3: control, email_a, email_b; conversion and spend). The
  dry runs do not test the tool on a different domain. Both sub-agents recognised the shape in every run (the
  RECALL lines).
- Three runs, one mutation (S3b) and only the reuse path. Fresh intake, Emil's guess and a fresh expectation are
  not built, so they were not tested.
- The hook's known gaps: a Grep over a folder that holds an expectation.md, and a Bash command that names the
  file by wildcard, are not blocked (plan v1.7, M51). In dry run B the hook did not yet act on the analyst; in
  dry run C it did, and blocked nothing.
- The close check (`git status --porcelain`) is blind inside the git-ignored `runs/_dry_*/` folders. It shows
  only writes outside them. Graded runs, in folders that are not ignored, do not have this gap.
- Dry run A ran before the three-line RECALL format, so its RECALL handling is not comparable with B and C.
- The true effects are population values. `src/my_analysis/datagen.py` computes them in closed form over the
  covariate distribution, with no simulation noise (module docstring and `_truth_shop`). They are not the
  effects in the drawn sample, so an interval can miss the population value even when the analysis is
  computed correctly.
