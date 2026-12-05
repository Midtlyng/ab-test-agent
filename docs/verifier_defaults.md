# P2 output: verifier defaults, tool list, hosting (Thu 12 Nov 2026)

Starting values from 12 Nov. Loop A changed some; the frozen values are in `src/my_analysis/verifiers/thresholds.json` and plan §7, and the file names in §2 were replaced by `results/analysis.json` (docs/analysis_contract.md).

Rule for this file: every number is marked SOURCED (a page I read says it), CONVENTION (widely used, one source mentions it), or MINE (my design choice, to be tuned on generated data with held-out seeds, then frozen). No real-data outcome was used. Source quality is mixed: three are peer-reviewed (Phipson & Smyth, Lin, Fabijan et al. via a secondary page); the rest are vendor docs and blogs. I could not read Kohavi, Tang & Xu (2020) itself (paywalled); it is cited only through its publisher summary.

## 1. Defaults table

| Check | Default | Status | Source |
|---|---|---|---|
| SRM test | Chi-square goodness of fit, counts per arm vs intended split, df = arms - 1 (Hillstrom: 2) | SOURCED | Spotify Confidence glossary; Mida; MetricGate |
| SRM fail threshold | p < 0.001 | SOURCED (3 vendors agree) | Spotify Confidence ("typically 0.001, deliberately strict"); Kameleoon docs; Mida |
| SRM warning band | 0.001 <= p < 0.01 shown in report, does not fail | MINE (band idea from Mida) | Mida |
| SRM on every experiment | Always run | SOURCED | Kohavi, Tang, Xu 2020, ch. 21 summary (Cambridge page) |
| Intended split | Taken from intake Q5 and `design.json`; equal split unless the user says otherwise | MINE | |
| Balance test (added 12 Nov) | One omnibus test of arm on the pre-declared covariates, fail at p < 0.001, not applicable without covariates | MINE (idea of one omnibus test: Hansen & Bowers 2008) | tune |
| Second estimator | Difference in means (headline) vs OLS with treatment x covariate interactions (Lin), robust (HC) standard errors | SOURCED | Lin 2013, Ann. Appl. Stat. 7(1) |
| Covariates for it | Pre-declared in `plan.md`, few relative to smallest arm | SOURCED (caveat) | Lin 2013; World Bank blog post by Lin (adjustment without a protocol "opens the door to fishing") |
| Estimator agreement tolerance | \|difference\| <= 1.0 x SE of the difference-in-means estimate (starting value). No sign clause, because near-zero estimates can differ in sign by chance | MINE, no published number found | tune on generated data |
| Permutation count | B = 10,000, fixed seed | CONVENTION | FSL randomise docs (5,000 default, 10,000 recommended); Legendre & Legendre via UW notes (~10,000 for final analyses) |
| Monte Carlo error | SE of p <= 0.005 at B = 10,000 (worst case p = 0.5) | SOURCED | aliquote.org post |
| Permutation p-value formula | p = (b + 1) / (B + 1), never 0, smallest possible 1 / (B + 1) | SOURCED | Phipson & Smyth 2010; vegan docs |
| Permutation vs analyst p | Pass if both on the same side of alpha; both reported | MINE | |
| alpha | 0.05, two-sided, stated in `plan.md` before the run | CONVENTION | Spotify page calls 0.05 "the usual" |
| Outlier rule (skewed or zero-heavy outcome) | Headline analysis uncapped. Capped version run as check 6 (see below). Cap = 99.9th percentile, set before looking at results, computed on the pooled arms. No rows dropped. | MINE, built on sources | Spotify metric capping (95/99/99.5 common; cap fixed before results); Eppo 99.9 default (quoted on MLnotes, secondary); Statsig simulation (pooled sample, none / 99th / 99.9th) |
| Percentile on zero-heavy columns | If over 1% of values are zero, the 99th percentile of the whole column is 0 and a cap would erase all spend. Compute the percentile on pooled non-zero values and say so in the report. | MINE (arithmetic, not sourced) | |
| Capped vs uncapped (check 6) | Pass if \|uncapped - capped\| <= 1.0 x SE of the uncapped estimate (starting value). Not applicable for yes/no outcomes (counts as pass). No alpha rule, because capping legitimately shrinks variance. Alternative for Loop A: when the uncapped effect is at least 2 SE, the capped one keeps at least half. | MINE | |
| Row and codebook check | Exact equality, no tolerance | MINE | |
| Narration check | Every number in the plain-language text appears in `results/` or `verdict.json` after rounding to the shown decimals; percentages may be x100 | MINE | |

Cautions from the sources, kept for the reflection:
- SRM does not go away with more data. If the cause is systematic, more data makes it more significant (Spotify). SRM hit about 4.5% of Kameleoon experiments and about 6% at Microsoft (Fabijan et al. 2019, seen through atticusli.com), so a "fail" is common enough to be worth a plain explanation to the user.
- Adjustment can help or hurt precision when the model is plain OLS without interactions (Lin 2013, intro). That is why the second estimator uses interactions.
- Capping choices made after seeing results are a researcher degree of freedom (Spotify). Kameleoon warns a bad threshold biases the mean. Hence the cap is fixed in advance and the capped run only has to stay within a set gap.

Decided (Thu 12 Nov 14:45): option c. The capped-vs-uncapped comparison is a sixth check (rule changed to a gap rule at 15:00, see Amendments). Verdict rule becomes "all applicable checks pass".

## 2. Tool list (six scripts, deterministic, no LLM)

Shared: all read `design.json` (made at intake: file, group column, control label, intended split, outcome columns, pre-declared covariates, alpha, cap rule). All write one entry to `verdict.json` with `check`, `status` (pass/fail/warn), `numbers`, `threshold`, `explain` (one plain sentence). File names are proposals until P3.

1. `check_assignment.py` (was `check_srm.py`)
   - In: data CSV, `design.json`.
   - Out: observed and expected counts per arm, chi-square, df, p; omnibus balance statistic and p; status.
   - Fail: sample ratio p < 0.001, or balance p < 0.001. Warn: sample ratio 0.001 to 0.01. Balance is not applicable without covariates.
   - Catches: broken assignment, rows lost per arm, assignment that depends on a covariate.
2. `check_estimators.py`
   - In: data CSV, `design.json`, analyst's `results/estimates.json`.
   - Out: difference in means and Lin-adjusted estimate with robust SEs, difference between them in SE units, and whether the analyst's reported estimate matches the recomputation to rounding.
   - Fail: gap over tolerance, or analyst number does not match recomputation.
   - Catches: wrong standard errors, wrong sign, hand-typed numbers, swapped labels.
3. `check_permutation.py`
   - In: data CSV, `design.json`, analyst's reported p.
   - Out: observed statistic, B, count b at least as extreme, p = (b+1)/(B+1), MC SE, analyst's p, same-side flag.
   - Fail: sides of alpha disagree.
   - Catches: claims of significance the data do not support, bad variance formulas.
4. `check_rows_codebook.py`
   - In: data CSV, `data/hillstrom_codebook.json` (or equivalent), analyst's `results/run_meta.json`.
   - Out: rows in file, rows used, duplicates, missing per column, columns not in codebook, unexpected category levels, group labels present, SHA-256 of the raw file versus `data/*.sha256` (real data only).
   - Fail: any mismatch between file and rows used, or schema surprise.
   - Catches: silent row drops, duplicated rows, outcome misread.
5. `check_narration.py`
   - In: `report.md` plain-language block, `results/`, `verdict.json`, `design.json`.
   - Out: every number found, matched or unmatched; verdict word in the report versus `verdict.json`; direction words versus the sign of the headline estimate.
   - Fail: any unmatched number, a different verdict word, or a direction word that contradicts the sign.
   - Catches: narration that does not match the tables.

6. `check_capped.py`
   - In: data CSV, `design.json` (outcome type, cap rule fixed before the run), analyst's `results/estimates.json`.
   - Out: cap value, uncapped estimate and SE, capped estimate, gap in SE units, status. Yes/no outcomes return "not applicable".
   - Fail: gap over tolerance.
   - Catches: a result driven by a few extreme values.
   - Cap is the 99.9th percentile of pooled non-zero values, never of one arm.

Verdict (code, amended): VERIFIED only if all applicable checks pass (not applicable counts as pass); otherwise NOT VERIFIED and names the failed check. Warns are shown but do not fail.

## 3. Hosting (settled)

One Claude Code session is the orchestrator. Expectation agent, analyst and auditor are sub-agents defined as files (check `/agents`). Hand-offs go through files. Verifiers are plain Python run by the orchestrator, outside any agent's control.

## 4. Course link
- Errors compound (0.95^n): six independent scripts instead of one agent grading itself.
- Clean context: expectation agent and auditor see only what they need.
- State outside the window: `verdict.json`, `design.json`, `plan.md`.
- Read / compute / write risk levels: scripts only read and compute; only the orchestrator writes `report.md`.
- Freeze principle: tune the MINE rows on generated data with held-out seeds, then lock before any real-data run.

## 5. Sources
- Spotify Confidence, Sample ratio mismatch: https://confidence.spotify.com/glossary/sample-ratio-mismatch
- Spotify Confidence, Metric capping: https://confidence.spotify.com/glossary/metric-capping
- Kameleoon docs, Sample ratio mismatch: https://docs.kameleoon.com/user-manual/experiment-analytics/statistical-methods/sample-ratio-mismatch
- Mida, Sample ratio mismatch: https://www.mida.so/ab-testing-terms/sample-ratio-mismatch
- MetricGate, SRM test: https://metricgate.com/docs/sample-ratio-mismatch-test/
- Atticus Li on SRM (secondary for Fabijan et al. 2019, KDD): https://www.atticusli.com/replication-crisis/ab-testing-sample-ratio-mismatch/
- Kohavi, Tang, Xu (2020), ch. 21 summary: https://www.cambridge.org/core/books/trustworthy-online-controlled-experiments/sample-ratio-mismatch-and-other-trustrelated-guardrail-metrics/8DBB0F59AC7729D7BC6B94690DB9CCD5
- Phipson & Smyth (2010), Permutation p-values should never be zero: https://arxiv.org/abs/1603.05766
- vegan permutations docs: https://rdrr.io/cran/vegan/man/permutations.html
- FSL randomise theory: https://FSL.fmrib.ox.ac.uk/fsl/fslwiki/Randomise/Theory
- UW applied multivariate statistics, permutation tests: https://uw.pressbooks.pub/appliedmultivariatestatistics/chapter/permutation-tests/
- aliquote, How many permutations: https://aliquote.org/post/how-many-permutations/
- Lin (2013), Agnostic notes on regression adjustments: https://arxiv.org/abs/1208.2301
- Lin, World Bank Development Impact blog: https://blogs.worldbank.org/impactevaluations/regression-adjustment-in-randomized-experiments-is-the-cure-really-worse-than-the-disease
- Statsig, Tracking outliers in A/B testing: https://statsig.com/blog/tracking-outliers-ab-testing
- Kameleoon, Winsorization: https://help.kameleoon.com/?p=23244
- MLnotes, A/B test design with outliers (Eppo quote): https://mlnotes.substack.com/p/ab-test-design-with-outliers-f8d

## Amendments
- Thu 12 Nov, about 15:00. Found while writing the seeded-mistake catalogue (see `mistakes.md` M7, M9). (1) The same-sign rule in checks 2 and 6 is dropped. When the true effect is near zero, two estimates can differ in sign by chance, which gives false alarms, and a fake effect from a few extreme values leaves the capped estimate near zero with a random sign, which misses it. Both now use a gap in SE units. Rough arithmetic, to be checked in Loop A: k extreme values move the estimate by about the square root of k standard errors, so one or two will not trigger the check and about four or more should. (2) A balance test is added to check 1, which is renamed. (3) Check 4 gains a checksum of the raw file. (4) Check 5 gains the verdict word and direction words.
- Additional source: Hansen & Bowers (2008), Covariate balance in simple, stratified and clustered comparative studies, Statistical Science 23(2): https://arxiv.org/abs/0808.3857
