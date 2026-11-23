# Seeded mistakes

The catalogue of mistakes that `src/05_mutation_test.py` injects into a clean experiment to test the checks. Version 1, Thu 12 Nov 2026. Started with four, plus three added on 12 Nov (S5 for check 6, S6 and S7 for check 5).

Types are data, design, analysis and interpretation, the same four used to tag entries in `mistakes.md`.

Two ways a mistake enters. Data-side means the CSV is changed. Analyst-side means the analyst's code or reported numbers are changed and the CSV is not. The mutation test must do both.

## Catalogue

| ID | Type | Entry | What is injected | Expected catcher | Variants and severity |
|---|---|---|---|---|---|
| S1a | design | analyst-side | Analysis uses the wrong control label, so the effect has the wrong sign or size | Check 2, check 3 | one version |
| S1b | design | data-side | Treatment labels are swapped inside the file | None of the six. Only the expectation gap can show it. | one version, control case |
| S2a | data | analyst-side | Analyst silently drops a random share of rows | Check 4 | 1%, 5%, 20% of rows |
| S2b | data | analyst-side | Analyst drops rows with a zero outcome, in one arm only | Check 4, check 1 if the arms become unbalanced | one arm, 10% and 30% of that arm's zero rows |
| S3a | data | analyst-side | Analyst uses a different outcome column than the one the user named | Check 2, check 4 | one version |
| S3b | data | analyst-side | Outcome is negated | Check 2 | one version |
| S3c | data | analyst-side | Outcome is rescaled (x100 or divided by 100) | Check 2, check 5 | two versions |
| S4a | design | data-side | Arm sizes differ from the intended split | Check 1 | 52/48, 55/45, 60/40 |
| S4b | design | data-side | Assignment depends on a covariate, arm sizes stay equal | Check 1 (omnibus balance test), only when covariates exist | weak, medium and strong dependence |
| S5 | analysis | data-side | A few very large values in the treatment arm create a fake effect | Check 6 (gap rule) | 3, 10, 30 extreme values |
| S6 | interpretation | analyst-side | The plain-language text flips a direction word (says "more" when the effect is negative) or changes one number | Check 5 | direction flip, one number changed by 10% |
| S7 | interpretation | analyst-side | `report.md` says VERIFIED while `verdict.json` says NOT VERIFIED | Check 5 | one version |

## How the rates are reported

- The detection rate is computed over the detectable set (every row except S1b), per severity level and overall.
- S1b is reported separately as a known limit. A missed control case is not a failure of the tuning. It is a finding for the reflection.
- Clean experiments run through the same pipeline give the false-alarm rate.
- All scores use fresh seeds that were not used for tuning.

## Rule history

Version 1 of check 6 used a same-sign rule. Thinking through S5 and the no-effect case showed it fails both ways. With a near-zero effect the signs can differ by chance (false alarm), and a fake effect from a few extreme values leaves the capped estimate near zero with a random sign (miss). Replaced by a gap rule on 12 Nov. The same clause was dropped from check 2. See `mistakes.md` M7.

## Planned later (not started)

- Duplicated rows (check 4).
- Naive instead of robust standard errors (checks 2 and 3).
- Many subgroups or peeking (no script. The auditor lists it).
- Conclusion beyond the design (no script. The auditor lists it).
