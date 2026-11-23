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
| id_col | id column, or null (Hillstrom has none: duplicates are then not tested) |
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
- The write-up must not contain a number that is not in this file, in `verdict.json` or in the other checks'
  output. Check 5 reads `report.md` for that.

## report.md

```
Verdict: VERIFIED            (or NOT VERIFIED)  -- a line of its own
...
## In plain words
<plain-language block: what happened / what it suggests / what it cannot tell you / a next step>
```

Check 5 reads the block after the heading `## In plain words` and nothing else.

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
