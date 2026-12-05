# Files the checks read (the contract)

The verifier scripts do not trust the analyst. They recompute from `data.csv` and compare with what the
analyst wrote. For that they need a fixed set of files with fixed keys. The reference analyst
(`src/my_analysis/reference_analyst.py`) writes them for generated data. The real analyst (Claude Code) must
write the same keys. If a key is missing the matching check fails; it never guesses.

## Folder

```
<run>/
  data.csv           the data (or the path named in design.json data_file)
  design.json        written by intake, see below
  codebook.json      columns, roles, levels, ranges
  results/analysis.json   written by the analyst, see below
  report.md          written by the orchestrator after checks 1-4 and 6
  verdict.json       written by src/04_run_checks.py (all six checks)
```

## design.json

| key | meaning |
|---|---|
| data_file | file name, default data.csv |
| id_col | id column, or null if the data have none (duplicates are then not tested) |
| group_col, control_label, treatment_labels | the arm column, the control value, the list of treatment values |
| intended_split | share per arm label, or null if unknown (then the sample-ratio test is skipped) |
| outcomes | list of `{name, type}`, type `binary` or `numeric`. The first listed binary or numeric outcome named in `primary_outcome` is the headline. |
| primary_outcome | one of the outcome names |
| covariates | pre-declared covariates for the balance test and the second estimator. Empty list if none. |
| subgroup | one pre-declared binary column, or null |
| alpha | 0.05 |
| checksum_file | real data only: path (relative to the run folder) of the file holding the raw file's SHA-256 |

## results/analysis.json

```
constants:   {ci_level: 95, alpha: 0.05}
design_echo: {primary_outcome, control_label, treatment_labels, covariates}
rows:        {n_file, n_used, n_groups, positions_sha256}
outcomes:    {<name>: {type, role: "primary"|"secondary",
                       arms: {<arm>: {n_control, n_arm, mean_control, mean_arm,
                                      estimate, se, ci_low, ci_high, p, relative_change}}}}
subgroup:    {variable, outcome, levels: {"0": {<arm>: <same stats>}, "1": {...}}}   or null
balance:     {<covariate>: {std_diff: {<arm>: x}, mean_control: x}}
headline:    {outcome, arm}
```

- `estimate` is treatment minus control, in the outcome's own units. `se` is the HC2 robust standard error.
  `p` is two-sided. `ci_low` and `ci_high` are the 95% interval.
- Every outcome the analyst reports (primary and secondary) is checked by checks 2, 3 and 6. Report only what
  you want checked.
- **Row manifest.** `n_file` is the number of data rows the analyst read. `n_used` is the number it analysed.
  `positions_sha256` is the SHA-256 (hex) of the 0-based row positions it analysed, sorted, written as decimal
  integers joined by commas with no spaces: `"0,1,2,3"`. Check 4 requires all rows to be used. A reason to drop
  rows is a design decision for intake, not something the analyst does silently.
- **Definitions** (fixed after dry run B, as it did them):
  - `n_groups` counts every arm present in the data, control included.
  - `relative_change` is `estimate / mean_control`, stored as a ratio (0.26, not 26), and shown x100 as a
    percent in writeup.md and report.md. It is null when `mean_control` is 0.
  - Balance: `std_diff = (mean_arm - mean_control) / pooled_sd`, with
    `pooled_sd = sqrt((sd_control^2 + sd_arm^2) / 2)`: control and arm get equal weight, and each SD uses n - 1.
    In `results/balance.csv` the `control` column holds the control label from design.json.
  - A `checksum_file` key that is missing from design.json is treated as null. The analyst says so in step 1.
- Write-up conclusions are derived from the results in code (direction, whether an interval includes zero,
  "the data are consistent with ..."), not typed as fixed text. Arm, outcome and unit names come from
  design.json.
- The write-up must not contain a result number that is not in this file, in `verdict.json` or in the other
  checks' output. Check 5 reads `report.md` for that.

## report.md

```
Verdict: VERIFIED            (or NOT VERIFIED)  -- a line of its own
<one line: Every result number in this report comes from a file in <run>/results/ or from verdict_core.json or
 verdict.json, except the forecast figures in the Expectation and result section, which come from
 <run>/expectation.md.>
## Method
<the fixed Method sentence below>
## Balance
<the table from results/balance.csv, copied as is: covariate, arm, control, n_control, n_arm, mean_control,
 mean_arm, sd_control, sd_arm, pooled_sd, std_diff>
## Subgroup
<only if design.json names a subgroup: one row per level and arm from the subgroup block of analysis.json:
 level, arm, n_control, n_arm, estimate, 95% interval, p, with units. Every subgroup number goes here.>
## Checks
<one row per check: name and pass / fail / not applicable / warn>
## Expectation and result
## Audit
## In plain words
<plain-language block: what was tested / terms / what happened / what it suggests / what the verdict means /
 what it cannot tell you / a next step>
```

Check 5 reads everything from the heading `## In plain words` to the end of the file, not only the
plain-words block (`plain_block()` in `src/my_analysis/verifiers/check_narration.py`). Anything below that
heading must pass check 5. So the plain-words block is the last section, and every other section, including
the balance table, goes above it.

Fixed wording. Use these sentences as written. Fill `<treatment arm>` from `treatment_labels` and `<control arm>`
from `control_label` in design.json, one sentence per treatment arm where needed. Change nothing else.

Never write the heading text of the In plain words section anywhere else in report.md; check 5 starts reading at
its first match.

- Method (first paragraph of "What was tested", and the `## Method` section): "The estimated effect is the
  average effect of being assigned to each treatment arm versus control (<treatment arm> versus <control arm>).
  The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal
  interval, the p-value is two-sided, and the line used is alpha 0.05."
- p-value (glossary): "The p-value says how often a gap at least this large would turn up by chance if the
  treatment did nothing."
- Effects are always "estimated effect", never "the effect".
- What the verdict means. VERIFIED means the analysis passed these checks, and nothing more:
  - check_assignment: the group sizes fit the intended split, and the groups are balanced on the covariates
    named in advance in design.json. Other columns known before assignment are not tested.
  - check_estimators: for each main comparison (each reported outcome, each treatment arm versus control, all rows),
    the estimate and its standard error were recomputed from the raw file and agree, and, when covariates are
    declared, a covariate-adjusted estimate agrees with the difference in means.
  - check_permutation: for each main comparison, a shuffle test puts the p-value on the same side of the line.
  - check_rows_codebook: all rows in the file were used, the file is the one recorded, and the columns match
    the codebook.
  - check_narration: each number in the report below the plain-words heading matches a stored number, and
    the direction words match the sign. It does not recompute anything.
  - check_capped: for numeric outcomes, capping extreme values does not move the estimate much.
  - Not recomputed by any check: the subgroup numbers, the balance table, the group means, the relative
    changes and any comparison the plan did not fix.
  Write this block without digits (spell counts as words), because check 5 reads it.
- Headline sentence (in writeup.md and in report.md, word for word the same): "The headline comparison is
  <primary outcome> for <headline arm> versus <control arm>. It was fixed before this run by a rule (the primary
  outcome in design.json and the first label in treatment_labels), not chosen from the results."
- Order: the answer and every outcome lead with the headline arm, then the other arms in design.json order,
  whatever their p-values. Leading with another arm is a choice and must be listed in choices.md.
- Relative change: give it for every outcome and every arm, in writeup.md and in report.md.
- A next step: name what this test did not fix in advance (for example an added comparison or the subgroup
  outcome). Do not write "names its main question in advance".
- Subgroup: its numbers go only in the `## Subgroup` table above the In plain words heading. The plain-words
  section describes the subgroup in words, without digits.
- Units: in the plain-words section every interval bound carries its unit. Write the unit directly after the
  interval, for example "95% interval 0.50 to 0.86 percentage points" or "95% interval $0.49 to $1.05".
- Unit names: a difference in a binary outcome is in percentage points. For any other outcome, take the unit from
  design.json. If design.json gives none, write "in the outcome's own units". Never invent a unit name.
- Size words: describe each estimated effect by its estimate, interval and p-value only, in writeup.md and in
  report.md. No size words ("small", "large", "tiny", "big", "strong", "weak", "modest", "substantial" or the
  like) unless a file defines them.
- Same answer in both files: writeup.md and report.md give the same answer to each part of the business
  question. A subgroup difference that the plan did not ask to test (for example a test of the gap between
  subgroup levels) is described as descriptive only, with no conclusion that the estimated effect differs, in
  both files.
- Subgroup outcome (wherever the subgroup is described): "The subgroup outcome is the primary outcome. It was set
  by the command's rule, not by the plan or the analyst."
- Binary outcomes: for a 0/1 outcome, describe an estimated effect as a change in the share of customers who did
  it (for example "more customers bought", "a higher share of customers visited"), never as "more buying" or
  "more visits".
- Failed checks: when the verdict is NOT VERIFIED, the plain-words section names every failed check, not only
  the first.
- What it cannot tell you: always include this sentence, word for word, with no digits: "No correction was made for testing several arms and outcomes. With several comparisons, one of them can cross the significance line by chance alone."
- Status: write "The verdict is in report.md". Never write that checks have not run yet.

- Numbers are matched in the form they are written. A number followed by `%` is compared with 100 x a stored
  rate. A number in a sentence with the words "percentage points" is compared with 100 x a stored difference.
  `p = 0.014` is compared with stored p-values. `p < 0.001` is allowed when a stored p-value is below 0.001.
  Whole numbers are compared with stored counts. Everything else is compared with stored values, ignoring sign.
  Rounding: the number of decimals written decides the tolerance (half a unit of the last digit).
- Direction words are tested on lines that name exactly one treatment arm and exactly one outcome. Allowed up
  words: higher, increase(d), more, rose, rise, gain(ed). Down: lower, decrease(d), fewer, fell, fall, drop(ped),
  declined. A line whose word contradicts the sign of the estimate fails.
- The verdict word must equal the word the verdict rule gives for checks 1 to 4 and 6 and the number and
  direction tests. Write the report after running `04_run_checks.py --core-only`.

## What this does not cover

Check 5 reads numbers and direction words. It does not read reasoning, causal wording or a claim without a
number. That is the auditor's job (plan.md section 14).
