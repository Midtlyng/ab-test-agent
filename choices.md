# choices.md

Run: Hillstrom analyst run 1 (step by step, graded), plan.md v1.6.
Date: Thu 3 Dec 2026.
Model: Claude Opus 5.5 (Analyst role).
Script: `src/09_analysis_hillstrom.py` (`--step 1..6`). It makes every file in `results/`.

These are the choices that plan.md and design.json did not make. Each has a one-line reason.

## Step 1: load and columns

1. The seed is 20261203, set with `np.random.seed` and printed. Reason: the plan asks for a fixed seed. No step draws random numbers.
2. `my_analysis.jsonio` is imported by adding `src/` to `sys.path`. Reason: it reuses the project's JSON and SHA-256 helpers. `reference_analyst.py` is not imported.
3. The checksum is the first word of the first non-empty line of `data/hillstrom_email.sha256`. The script exits with code 2 on DIFFERENT. Reason: that is the `shasum -a 256` file format.
4. An extra guard compares the pandas row count with a byte-level count of the non-empty data lines (exit 3 if they differ). Reason: it catches silent parse losses.
5. Missing values are counted with pandas' default NA tokens. Reason: this is the standard reader, and level and range checks cover odd codes in the non-outcome columns.
6. recency is treated as numeric in the balance table. Reason: README says "integer, 1 to 12"; hillstrom_codebook.json says "ordinal" (see 31).
7. history_segment, zip_code and channel are not used. Reason: design.json covariates and plan section 6 leave them out, although README calls them covariates (see 30).

## Step 2: rows

8. The two possible filters are counted but never applied: a segment value outside the declared arms, and a missing value in a used column. The script stops (exit 4) if either count is above 0. Reason: the plan calls for no drop, and the rule is "do not drop, report".
9. The missing-value check covers segment, the 5 covariates and the 3 outcomes. Reason: these are the columns the analysis uses.
10. n_groups is the number of distinct arm labels in the rows used (3). Reason: the contract does not define it further.
11. Positions come from the read_csv RangeIndex, asserted to equal 0..n_file-1. Reason: the contract asks for 0-based file positions.
12. The row manifest is kept in memory and written only inside `results/analysis.json`. Reason: there is no extra file, and it is the same on every run because the input is fixed by its checksum.

## Step 3: balance

13. The standardised difference is (mean_arm − mean_control) / sqrt((s²_arm + s²_control)/2), with ddof = 1. Reason: this is the usual pooled-SD definition, it treats both groups the same, and it does not grow with n.
14. The binary covariates use the same formula with sample variances, not p(1−p). Reason: one formula for all, and the difference is negligible at this n.
15. No rule of thumb and no test are applied in the analysis. Reason: the omnibus balance test is verifier check 1.
16. balance.csv has n, means and SDs at 6 decimals. Reason: transparency. Full precision is in analysis.json.

## Step 4: effects

17. The CI and p use a normal reference (z = 1.959964), not t. Reason: about 21,300 rows per arm, so t changes nothing at the precision reported. CI and p then agree with each other.
18. HC2 is computed in closed form, sqrt(s²_arm/n_arm + s²_ctl/n_ctl), and cross-checked against statsmodels OLS HC2 (stop if the gap exceeds 1e-6 SE). Reason: it is exactly HC2 for a two-group regression, and the cross-check guards the formula.
19. Each comparison uses that arm plus control only. Reason: with saturated dummies it gives the same HC2 SE as a three-arm regression.
20. relative_change = estimate / mean_control, stored as a fraction (None if mean_control is 0). Reason: the change as a share of the control level.
21. effects.csv has 10 significant digits, with role and type columns. Reason: readable and labelled. Full precision is in analysis.json.
22. The second estimator (covariate-adjusted) is left out. This was Emil's decision on 3 Dec 2026. Reason: the contract has no key for it, plan 4.2 lists only effect, balance and subgroup, and check 2 computes the Lin estimator itself and compares it with the difference in means.

## Step 5: subgroup

23. The subgroup is analysed on the primary outcome (conversion) only. Reason: it answers the business question, and fewer unplanned tests.
24. A descriptive difference in effects (newbie = 1 minus newbie = 0) is added per arm. Its SE is sqrt(se₁² + se₀²), with a normal 95% CI and a two-sided p. Added at the orchestrator's request. Reason: two separate intervals do not test a difference. It is not fixed by the plan and has no multiplicity adjustment. Its numbers live only in `results/subgroup_newbie.csv`, not in the contract subgroup block of analysis.json.
25. Direction is new minus existing. Reason: a positive value then means a larger estimated effect for new customers.

## Step 6: outputs

26. **The headline arm is Mens E-Mail.** This was chosen after seeing the results. Reason: it is the first label in design.json `treatment_labels`, and the business question also names the men's e-mail first. The script takes `treatment_labels[0]` and does not look at the estimates. This rule happens to pick the arm with the larger estimated effect on conversion. Because I chose after seeing the numbers, I cannot rule out that the numbers influenced me. Both arms are reported in full.
27. The write-up is generated by the script from the values it reads back from `results/analysis.json`, `results/balance.csv` and `results/subgroup_newbie.csv`. Reason: every number is then rounded from a file, not typed by hand.
28. Rounding in the write-up:
    - Conversion is given to 2 decimals in percent and percentage points.
    - Visit is given to 1 decimal.
    - Spend is given in dollars to 2 decimals.
    - Relative change is given as a whole percent.
    - p is written "p < 0.001" when below 0.001, 3 decimals when below 0.01, and 2 decimals otherwise.
    - Standardised differences are given to 3 decimals.
    Reason: readable, with enough digits to tell the arms apart.
29. The sentences in the write-up that depend on the results have asserts in the script, which refuses to write if they no longer hold. The asserted facts are: both conversion intervals lie above zero, visit and spend estimates are positive, the men's difference-in-effects interval includes zero, the women's lies above zero, and the existing-customer interval for the women's e-mail includes zero. Reason: so the text cannot silently go wrong if the data change.

## Documentation differences found in step 1 (reported, not changed)

30. README lists history_segment, zip_code and channel as "covariate". codebook.json gives them role "other", and hillstrom_codebook.json says "not used". I followed design.json and plan section 6.
31. recency: README type "integer, 1 to 12", hillstrom_codebook.json type "ordinal". The file holds whole numbers 1 to 12. Treated as numeric.
32. pandas 3 reads text columns as dtype `str`, not `object`. Label only, no effect.
33. hillstrom_codebook.json has qualitative notes on the outcomes ("rare event"; spend "zero for most customers and heavily skewed"). They were read as part of the required reading, before the gate allowed outcome values. They contain no numbers.
