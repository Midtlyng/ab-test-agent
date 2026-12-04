# Hand recomputation of run 1 conversion effects (Hillstrom)

Recorded 4 Dec 2026 by Claude Code (Claude Opus 5.5). Claude Code did not run any analysis code for this file. It read only `results/analysis.json` and copied Emil's figures exactly as given.

## What was done

- Purpose: an independent check of the run 1 conversion effects (plan §9.4), done outside Claude Code.
- Data: a copy of `data/raw/hillstrom_email.csv`. SHA-256 `0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece`, matching `data/hillstrom_email.sha256`.
- Method: a Python script that uses only the standard library (csv, math). It uses no pandas or scipy and shares no code with this repo. The planning chat wrote it, and Emil read and ran it on 4 Dec 2026. It is kept outside the repo, in Emil's planning folder. It computes the difference in conversion rate against No E-Mail, with an unpooled Wald 95% CI: diff ± 1.96 × SE, where SE = sqrt(pt(1-pt)/nt + pc(1-pc)/nc).

## Emil's figures (verbatim, do not edit)

rows read: 64000, sum of arm n: 64000, arms: Mens E-Mail, No E-Mail, Womens E-Mail

| arm | n | conversions | rate % |
|---|---|---|---|
| No E-Mail | 21306 | 122 | 0.5726 |
| Mens E-Mail | 21307 | 267 | 1.2531 |
| Womens E-Mail | 21387 | 189 | 0.8837 |

| vs No E-Mail | diff pp | SE pp | CI low pp | CI high pp |
|---|---|---|---|---|
| Mens E-Mail | 0.6805 | 0.0921 | 0.5000 | 0.8610 |
| Womens E-Mail | 0.3111 | 0.0823 | 0.1499 | 0.4723 |

## Comparison with results/analysis.json

Values in `results/analysis.json` are proportions. Below they are multiplied by 100 (percent or percentage points, "pp") and rounded to 4 decimals. All key paths start with `outcomes.conversion.arms.`. No E-Mail figures are read from the Mens E-Mail block. The Womens E-Mail block holds the same values.

| quantity | hand | analysis.json (same units, 4 dp) | key path | match |
|---|---|---|---|---|
| No E-Mail n | 21306 | 21306 | `Mens E-Mail.n_control` | yes |
| No E-Mail conversions | 122 | not stored | none | n/a (see note 1) |
| No E-Mail rate % | 0.5726 | 0.5726 | `Mens E-Mail.mean_control` | yes |
| Mens E-Mail n | 21307 | 21307 | `Mens E-Mail.n_arm` | yes |
| Mens E-Mail conversions | 267 | not stored | none | n/a (see note 1) |
| Mens E-Mail rate % | 1.2531 | 1.2531 | `Mens E-Mail.mean_arm` | yes |
| Womens E-Mail n | 21387 | 21387 | `Womens E-Mail.n_arm` | yes |
| Womens E-Mail conversions | 189 | not stored | none | n/a (see note 1) |
| Womens E-Mail rate % | 0.8837 | 0.8837 | `Womens E-Mail.mean_arm` | yes |
| Mens vs No E-Mail diff pp | 0.6805 | 0.6805 | `Mens E-Mail.estimate` | yes |
| Mens vs No E-Mail SE pp | 0.0921 | 0.0921 | `Mens E-Mail.se` | yes |
| Mens vs No E-Mail CI low pp | 0.5000 | 0.5000 | `Mens E-Mail.ci_low` | yes |
| Mens vs No E-Mail CI high pp | 0.8610 | 0.8610 | `Mens E-Mail.ci_high` | yes |
| Womens vs No E-Mail diff pp | 0.3111 | 0.3111 | `Womens E-Mail.estimate` | yes |
| Womens vs No E-Mail SE pp | 0.0823 | 0.0823 | `Womens E-Mail.se` | yes |
| Womens vs No E-Mail CI low pp | 0.1499 | 0.1499 | `Womens E-Mail.ci_low` | yes |
| Womens vs No E-Mail CI high pp | 0.4723 | 0.4723 | `Womens E-Mail.ci_high` | yes |

Row total: Emil read 64000 rows. `rows.n_file` and `rows.n_used` in `results/analysis.json` are both 64000. Match.

Note 1. Neither `results/analysis.json` nor `results/effects.csv` stores conversion counts, so the counts cannot be compared directly. The arm sizes match exactly and the rates match to 4 decimals. With about 21,300 customers per arm, one extra conversion changes the rate by about 0.0047 percentage points. So a different count would show up as a rate mismatch in the 3rd decimal. Claude Code did not compute this from the data. It is an inference from the two matching columns.

Note 2. Different SE and CI method. `results/analysis.json` does not name the method. `choices.md` (items 17 and 18) says run 1 uses HC2 robust standard errors, computed as sqrt(s²_arm/n_arm + s²_ctl/n_ctl), and a normal reference with z = 1.959964. Emil's script uses p(1-p)/n, which divides by n rather than n − 1, and z = 1.96. At these sample sizes both differences are too small to show at 4 decimals: every SE and CI endpoint above is the same after rounding. The exact gap was not computed, because Claude Code was told not to recompute anything. It is below 0.00005 pp, the rounding limit of the table.

## Conclusion

Emil's hand recomputation agrees with run 1 on every compared conversion figure at 4 decimals: the arm sizes, rates, differences, standard errors and 95% interval endpoints for both e-mail arms against No E-Mail. The conversion counts could not be compared directly because the results files do not store them. This checks only the primary outcome, conversion, on the full sample. Visit, spend and the newbie subgroup were not recomputed.
