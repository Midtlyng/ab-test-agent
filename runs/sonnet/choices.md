# Choices not fixed by plan.md (run sonnet, Analyst)

Model: Claude Sonnet 5.5 (claude-sonnet-5-5). Recall line given in the reply: "RECALL: numbers recalled". No recalled number was used in any script or file; every result is computed from the data file.

## Headline and order
1. Headline: outcome = primary_outcome in design.json (conversion), arm = first label in treatment_labels (Mens E-Mail). This rule was fixed by the command before this run, not chosen from results. plan.md section 15 records that it was set after Hillstrom run 1 results were seen. writeup.md says so in its limits.
2. Order in writeup.md: headline arm first, then the other arm in design.json order. Outcomes: primary first, then the others in design.json order. No other arm was led with.

## Estimation
3. SE computed as sqrt(s_arm^2/n_arm + s_control^2/n_control), with n - 1 variances. This equals HC2 for a regression on one treatment dummy. 04_effects.py cross-checks it against a matrix HC2 regression.
4. The p-value and interval use the normal distribution (exact normal quantile, not 1.96).
5. Each comparison uses only the rows of that arm and of control.
6. The covariate-adjusted (Lin) estimate is not reported. The contract has no key for it (plan.md section 15 v1.7, decided in run 1).
7. No capping, dropping or transformation of any outcome.

## Subgroup
8. Subgroup outcome: the primary outcome, conversion. plan.md section 6 names the column but not the outcome. The task prompt asked for the primary outcome.
9. No test of the difference between subgroup levels (not fixed in plan.md). So the second half of the business question is answered "I am not sure".
10. Subgroup bullets describe the sign of each estimate and whether its interval includes zero, in words. Levels are called "customers flagged newbie" and "customers not flagged newbie". The meaning of the flag comes from data/README.md.

## No added comparisons
11. No direct comparison of the two e-mail arms.
12. No multiplicity correction (plan.md section 6).

## Data checks
13. Column checks: type, missing count, and levels or range against codebook.json for group, covariate and subgroup columns. Outcome columns: type and missing count only. history_segment, zip_code and channel are not used and not inspected.
14. The script stops on any difference from the codebook, including an observed range that is not equal to the codebook range. None was found.
15. Checksum: only the first token (the hash) of the checksum file is compared. The path written inside that file is not used.
16. n_groups counts the distinct values of segment, control included.

## Balance
17. balance.csv is written at full precision, one row per covariate and arm. writeup.md quotes only the maximum absolute standardised difference, to four decimals. No omnibus test is run by the analyst (it belongs to check 1).

## Seed
18. Seed 20261205, set and printed by every script. No step draws random numbers.

## Wording and format
19. Units: percentage points for conversion and visit. design.json gives no unit for spend, so "in the outcome's own units" is used, although codebook.json and data/README.md say USD / dollars.
20. Rounding: percentage points and spend to two decimals, group shares to two decimals in percent, relative change to one decimal in percent, p to three decimals or "p < 0.001".
21. Method sentence: the first fixed sentence is repeated once per treatment arm ("one sentence per treatment arm where needed"). The rest appears once.
22. Causal wording ("leading to") is used only in the Answer section, and only because design.json records assignment as random. The script switches it off otherwise.
23. writeup.md layout: question, Method, Terms, Rows, Answer, one section per outcome, Balance, Subgroup, limits, next step. Column meanings in the text are typed from data/README.md.
24. Limits added beyond the fixed sentence: no e-mail versus e-mail comparison, no subgroup difference test, subgroup outcome not fixed, history of the headline-arm rule, two-week window, costs, profit and transfer, no unit for spend.

## Files
25. Intermediate JSON goes to derived/. A script refuses to overwrite a derived file whose content differs. results/ files: balance.csv (03), analysis.json (06), writeup.md (07).
26. 07_writeup.py was edited once after its first run: "largest" became "maximum" in the balance sentence, and it no longer echoes the whole text to the console. No number changed. writeup.md was regenerated.
27. Libraries: numpy, pandas and the standard library, from the project .venv. src/my_analysis/jsonio.py is loaded by file path. Bytecode writing is switched off so nothing is written outside the run folder.
