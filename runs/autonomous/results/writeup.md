# Write-up: e-mail test, run autonomous

Every result number here comes from results/analysis.json (made by src/06_analysis_json.py from src/02 to src/05) or results/subgroup_difference.csv (made by src/05_subgroup.py). This file is made by src/07_writeup.py. The verdict is in report.md.

## The question

Do the men's or women's emails make people buy more, and does it work differently for new customers?

## The answer

The headline comparison is conversion for Mens E-Mail versus No E-Mail. It was fixed before this run by a rule (the primary outcome in design.json and the first label in treatment_labels), not chosen from the results.

- Mens E-Mail versus No E-Mail, conversion: estimated effect +0.68 percentage points, 95% interval 0.50 to 0.86 percentage points, p < 0.001, relative change +118.8%. The interval does not include zero and p is below alpha 0.05. The data are consistent with higher conversion under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, conversion: estimated effect +0.31 percentage points, 95% interval 0.15 to 0.47 percentage points, p < 0.001, relative change +54.3%. The interval does not include zero and p is below alpha 0.05. The data are consistent with higher conversion under Womens E-Mail than under No E-Mail.

The other outcomes, and the question about new customers, follow below. conversion is the primary outcome; the others are secondary.

## What was tested

The estimated effect is the average effect of being assigned to each treatment arm versus control (Mens E-Mail versus No E-Mail and Womens E-Mail versus No E-Mail). The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05.

Design.json says assignment was random: customers were put into the arms (No E-Mail, Mens E-Mail, Womens E-Mail) at random, so a gap between arms can be read as an estimated effect of the e-mail. All 64000 rows in the file were used (64000 in the file, 3 groups including control). No outcome value was dropped or capped.

Terms.

- Estimated effect: the average outcome in the arm minus the average outcome in the control group.
- Percentage points: the unit of a difference between two percentages.
- Relative change: the estimated effect divided by the control group's average, shown as a percent.
- 95% interval: the range of values the data are consistent with, at the 95% level.
- The p-value says how often a gap at least this large would turn up by chance if the treatment did nothing.
- Alpha: the line for p. A p-value below alpha 0.05 is called significant here.

## Results by outcome

### conversion (primary)

- Mens E-Mail versus No E-Mail, conversion: estimated effect +0.68 percentage points, 95% interval 0.50 to 0.86 percentage points, p < 0.001, relative change +118.8%. Average in No E-Mail: 0.57% (n = 21306); in Mens E-Mail: 1.25% (n = 21307). The interval does not include zero and p is below alpha 0.05. The data are consistent with higher conversion under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, conversion: estimated effect +0.31 percentage points, 95% interval 0.15 to 0.47 percentage points, p < 0.001, relative change +54.3%. Average in No E-Mail: 0.57% (n = 21306); in Womens E-Mail: 0.88% (n = 21387). The interval does not include zero and p is below alpha 0.05. The data are consistent with higher conversion under Womens E-Mail than under No E-Mail.

### visit (secondary)

- Mens E-Mail versus No E-Mail, visit: estimated effect +7.66 percentage points, 95% interval 7.00 to 8.32 percentage points, p < 0.001, relative change +72.1%. Average in No E-Mail: 10.62% (n = 21306); in Mens E-Mail: 18.28% (n = 21307). The interval does not include zero and p is below alpha 0.05. The data are consistent with higher visit under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, visit: estimated effect +4.52 percentage points, 95% interval 3.89 to 5.16 percentage points, p < 0.001, relative change +42.6%. Average in No E-Mail: 10.62% (n = 21306); in Womens E-Mail: 15.14% (n = 21387). The interval does not include zero and p is below alpha 0.05. The data are consistent with higher visit under Womens E-Mail than under No E-Mail.

### spend (secondary)

- Mens E-Mail versus No E-Mail, spend: estimated effect +0.77 in the outcome's own units, 95% interval 0.49 to 1.05 in the outcome's own units, p < 0.001, relative change +117.9%. Average in No E-Mail: 0.65 in the outcome's own units (n = 21306); in Mens E-Mail: 1.42 in the outcome's own units (n = 21307). The interval does not include zero and p is below alpha 0.05. The data are consistent with higher spend under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, spend: estimated effect +0.42 in the outcome's own units, 95% interval 0.17 to 0.68 in the outcome's own units, p = 0.001, relative change +65.0%. Average in No E-Mail: 0.65 in the outcome's own units (n = 21306); in Womens E-Mail: 1.08 in the outcome's own units (n = 21387). The interval does not include zero and p is below alpha 0.05. The data are consistent with higher spend under Womens E-Mail than under No E-Mail.

Design.json gives no unit for the non-binary outcome, so its numbers are written in the outcome's own units.

## Balance

Standardised differences between each arm and No E-Mail on the covariates named in design.json (from results/balance.csv, made by src/03_balance.py). The difference in averages is divided by a pooled standard deviation that gives both groups equal weight.

| covariate | std_diff Mens E-Mail | std_diff Womens E-Mail | mean No E-Mail |
|---|---|---|---|
| history | 0.0076 | 0.0065 | 240.883 |
| mens | -0.0046 | -0.0086 | 0.553 |
| newbie | -0.0009 | 0.0026 | 0.502 |
| recency | 0.0068 | 0.0052 | 5.750 |
| womens | 0.0076 | 0.0049 | 0.548 |

The formal balance test is one of the checks. The verdict is in report.md.

## Subgroup

Subgroup newbie, outcome conversion. Estimated effect in percentage points (arm minus No E-Mail), within each level. Not recomputed by any check.

| level | arm | n_control | n_arm | estimate | 95% interval | p | relative change |
|---|---|---|---|---|---|---|---|
| newbie = 0 | Mens E-Mail | 10611 | 10621 | +0.62 percentage points | 0.34 to 0.90 percentage points | p < 0.001 | +80.3% |
| newbie = 0 | Womens E-Mail | 10611 | 10624 | +0.09 percentage points | -0.15 to 0.34 percentage points | p = 0.451 | +12.1% |
| newbie = 1 | Mens E-Mail | 10695 | 10686 | +0.74 percentage points | 0.51 to 0.97 percentage points | p < 0.001 | +197.8% |
| newbie = 1 | Womens E-Mail | 10695 | 10763 | +0.53 percentage points | 0.31 to 0.74 percentage points | p < 0.001 | +141.0% |

Added comparison, not fixed in advance (results/subgroup_difference.csv, src/05_subgroup.py): the gap between the two levels' estimated effects, level 1 minus level 0, standard error from the two levels' standard errors (independent customers).

| arm | gap (level 1 minus level 0) | 95% interval | p |
|---|---|---|---|
| Mens E-Mail | +0.12 percentage points | -0.24 to 0.48 percentage points | p = 0.519 |
| Womens E-Mail | +0.43 percentage points | 0.11 to 0.76 percentage points | p = 0.008 |

## New customers, in words

The plan named newbie (whether a customer was new) as the one subgroup. It did not name the outcome for it; this run used conversion, the primary outcome.

- Mens E-Mail: for customers who were not new the interval does not include zero and the estimate is higher than No E-Mail; for new customers the interval does not include zero and the estimate is higher than No E-Mail. In the added comparison, the interval for the gap between new customers and the others includes zero, so the data are consistent with no difference between them, and with a gap in either direction.
- Womens E-Mail: for customers who were not new the interval includes zero; for new customers the interval does not include zero and the estimate is higher than No E-Mail. In the added comparison, the interval for the gap between new customers and the others does not include zero; the estimate for new customers is higher.

The subgroup numbers are in the Subgroup table above. They and the added gap comparison are not checked by any verifier, and the gap comparison was added in this run, not fixed in advance.

## What the results cannot tell you

- No correction was made for testing several arms and outcomes. With several comparisons, one of them can cross the significance line by chance alone.
- The estimates describe the customers in this file and this test window. They may not carry over to other customers, other e-mails or another time.
- Spend includes customers who spent nothing. Its estimated effect mixes whether people bought and how much they spent when they did.
- The subgroup result answers one pre-named split only. Its outcome was not named in advance, and the gap comparison between new and other customers was added in this run.
- An interval that includes zero does not show that there is no difference. It shows that the data cannot tell the difference from zero.

## Next step

Not fixed in advance in this test: the outcome for the subgroup (this run used the primary outcome) and the added comparison of the gap between new and other customers. A next test that wants an answer on new customers should name that comparison, its outcome and its line before the data come in.
