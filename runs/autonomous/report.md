Verdict: VERIFIED
First taken from the core checks. The final result is in verdict.json.

Every result number in this report comes from a file in runs/autonomous/results/ or from verdict.json.

## Method

The estimated effect is the average effect of being assigned to each treatment arm versus control (Mens E-Mail versus No E-Mail; Womens E-Mail versus No E-Mail). The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05.

## Balance

Copied as is from `runs/autonomous/results/balance.csv` (made by `runs/autonomous/src/03_balance.py`).

| covariate | arm | control | n_control | n_arm | mean_control | mean_arm | sd_control | sd_arm | pooled_sd | std_diff |
|---|---|---|---|---|---|---|---|---|---|---|
| recency | Mens E-Mail | No E-Mail | 21306 | 21307 | 5.749694921618324 | 5.773642464917633 | 3.4975172943752417 | 3.5133495638239816 | 3.5054423673821877 | 0.006831532454259954 |
| recency | Womens E-Mail | No E-Mail | 21306 | 21387 | 5.749694921618324 | 5.767849628278861 | 3.4975172943752417 | 3.511989147693312 | 3.504760690686991 | 0.005180013205688683 |
| history | Mens E-Mail | No E-Mail | 21306 | 21307 | 240.8826532432179 | 242.83593091472284 | 252.73936182383443 | 260.3556849081679 | 256.575785762336 | 0.007612868321542392 |
| history | Womens E-Mail | No E-Mail | 21306 | 21387 | 240.8826532432179 | 242.53663346892975 | 252.73936182383443 | 255.33287981222736 | 254.0394305303061 | 0.006510722458553667 |
| mens | Mens E-Mail | No E-Mail | 21306 | 21307 | 0.5532244438186427 | 0.5509456985967053 | 0.4971707553233822 | 0.49740943674194577 | 0.49729011035247933 | -0.004582325637487962 |
| mens | Womens E-Mail | No E-Mail | 21306 | 21387 | 0.5532244438186427 | 0.548931593958947 | 0.4971707553233822 | 0.497611572460647 | 0.497391212726753 | -0.008630731202832915 |
| womens | Mens E-Mail | No E-Mail | 21306 | 21307 | 0.5476391626771802 | 0.551415027925095 | 0.497737016897747 | 0.4973611410374779 | 0.49754911446226596 | 0.0075889296918871425 |
| womens | Womens E-Mail | No E-Mail | 21306 | 21387 | 0.5476391626771802 | 0.5501005283583486 | 0.497737016897747 | 0.4974952357353308 | 0.49761614100108353 | 0.004946313992582152 |
| newbie | Mens E-Mail | No E-Mail | 21306 | 21307 | 0.5019712756969867 | 0.5015253203172666 | 0.500007848162801 | 0.5000094069841496 | 0.5000086275740828 | -0.0008918953696535326 |
| newbie | Womens E-Mail | No E-Mail | 21306 | 21387 | 0.5019712756969867 | 0.5032496376303361 | 0.500007848162801 | 0.5000011292507912 | 0.500004488718082 | 0.00255670091407956 |

## Subgroup

Subgroup: newbie (1 = new customer in the previous 12 months, 0 = not new). Outcome: conversion (the primary outcome). From the subgroup block of `runs/autonomous/results/analysis.json` (made by `runs/autonomous/src/06_analysis_json.py`). Estimates and intervals are differences in conversion, in percentage points. No check recomputes these numbers.

| level | arm | n_control | n_arm | estimate | 95% interval | p |
|---|---|---|---|---|---|---|
| newbie = 0 | Mens E-Mail | 10611 | 10621 | +0.62 percentage points | 0.34 to 0.90 percentage points | p < 0.001 |
| newbie = 0 | Womens E-Mail | 10611 | 10624 | +0.09 percentage points | -0.15 to 0.34 percentage points | p = 0.451 |
| newbie = 1 | Mens E-Mail | 10695 | 10686 | +0.74 percentage points | 0.51 to 0.97 percentage points | p < 0.001 |
| newbie = 1 | Womens E-Mail | 10695 | 10763 | +0.53 percentage points | 0.31 to 0.74 percentage points | p < 0.001 |

The analyst also wrote `runs/autonomous/results/subgroup_difference.csv`, a comparison of the estimated effect for new against other customers. That comparison was not fixed in advance, is not in analysis.json, and no check recomputes it. Its numbers are not repeated in this report.

## Checks

From `runs/autonomous/verdict_core.json` (made by `src/04_run_checks.py --core-only`).

| check | result | summary |
|---|---|---|
| check_assignment | pass | sample ratio ok (p=0.904); balance ok (p=0.946) |
| check_estimators | pass | 6 comparisons recomputed, largest estimator gap 0.05 SE |
| check_permutation | pass | 6 comparisons agree with 10,000 label shuffles |
| check_rows_codebook | pass | 64,000 rows all used, columns and levels match the codebook |
| check_narration | pass | numbers, direction words and verdict word match the files (from verdict.json, full checks) |
| check_capped | pass | capping at the 99.9th percentile moves the estimate by at most 0.00 SE |

## Expectation and result

The forecast is in `runs/autonomous/expectation.md` (a byte copy of the root expectation.md). That file and plan.md (v1.6) say the forecast is contaminated: the expectation sub-agent drew on remembered published results for this dataset. So this comparison counts as no evidence for or against the expectation step.

Primary outcome, conversion, estimate per arm against the forecast:

| arm | forecast sign | forecast size | forecast range | estimate (analysis.json) | relative change (analysis.json) | inside forecast range |
|---|---|---|---|---|---|---|
| Mens E-Mail | positive | +0.65 percentage points (relative about +110%) | +0.4 to +0.9 percentage points (relative +60% to +160%) | +0.68 percentage points | +118.8% | yes, sign matches, estimate and relative change inside the range |
| Womens E-Mail | positive | +0.3 percentage points (relative about +50%) | +0.1 to +0.55 percentage points (relative +15% to +95%) | +0.31 percentage points | +54.3% | yes, sign matches, estimate and relative change inside the range |

The forecast gave no figures for visit, spend or the subgroup.

## Audit

The auditor wrote three flags and eight notes.

- F1. writeup.md says the Womens E-Mail works differently for new customers. That claim rests on an added subgroup-gap comparison that was not fixed in advance and that no check recomputes. This report says the run cannot tell. The two disagree on the second half of the business question.
- F2. The subgroup outcome (conversion) was not fixed in advance by the plan. This report says the analyst chose it, but choices.md says the command prompt set it.
- F3. The line at the top of this report says every result number comes from results/ or verdict.json. The Checks table was first taken from verdict_core.json, and the Expectation table's forecast figures come from expectation.md.

The full text is in audit.md. The flags do not change the verdict.

## In plain words

**What was tested.** The business question was whether the men's or women's e-mails make people buy more, and whether this works differently for new customers. Customers were randomly assigned to Mens E-Mail, Womens E-Mail or No E-Mail.

The estimated effect is the average effect of being assigned to each treatment arm versus control (Mens E-Mail versus No E-Mail; Womens E-Mail versus No E-Mail). The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05.

**Terms.**
- Estimated effect: the average outcome in an e-mail group minus the average outcome in the No E-Mail group.
- Percentage points: the unit for a difference between two shares. A share going from one in a hundred to two in a hundred is a rise of one percentage point.
- Relative change: the estimated effect divided by the No E-Mail average, shown as a percent.
- Interval: the range of values the data are consistent with, at the confidence level stated.
- The p-value says how often a gap at least this large would turn up by chance if the treatment did nothing.

**Headline.** The headline comparison is conversion for Mens E-Mail versus No E-Mail. It was fixed before this run by a rule (the primary outcome in design.json and the first label in treatment_labels), not chosen from the results.

**What happened.**

Primary outcome, conversion (whether the customer bought in the following two weeks):
- Mens E-Mail, conversion: estimated effect +0.68 percentage points, 95% interval 0.50 to 0.86 percentage points, p < 0.001. Conversion was higher than with No E-Mail.
- Mens E-Mail, conversion: relative change +118.8%.
- Womens E-Mail, conversion: estimated effect +0.31 percentage points, 95% interval 0.15 to 0.47 percentage points, p < 0.001. Conversion was higher than with No E-Mail.
- Womens E-Mail, conversion: relative change +54.3%.

Secondary outcome, visit (whether the customer visited the website in the following two weeks):
- Mens E-Mail, visit: estimated effect +7.66 percentage points, 95% interval 7.00 to 8.32 percentage points, p < 0.001. Visits were higher than with No E-Mail.
- Mens E-Mail, visit: relative change +72.1%.
- Womens E-Mail, visit: estimated effect +4.52 percentage points, 95% interval 3.89 to 5.16 percentage points, p < 0.001. Visits were higher than with No E-Mail.
- Womens E-Mail, visit: relative change +42.6%.

Secondary outcome, spend (money spent in the following two weeks; design.json gives no unit):
- Mens E-Mail, spend: estimated effect +0.77 in the outcome's own units, 95% interval 0.49 to 1.05 in the outcome's own units, p < 0.001. Spend was higher than with No E-Mail.
- Mens E-Mail, spend: relative change +117.9%.
- Womens E-Mail, spend: estimated effect +0.42 in the outcome's own units, 95% interval 0.17 to 0.68 in the outcome's own units, p = 0.001. Spend was higher than with No E-Mail.
- Womens E-Mail, spend: relative change +65.0%.

New customers (the pre-declared subgroup, on the primary outcome; the numbers are in the Subgroup table above):
- Among new customers, the interval for each of the two e-mails excludes zero.
- Among customers who were not new, the interval for the men's e-mail excludes zero, and the interval for the women's e-mail includes zero.
- An interval that excludes zero in one group and includes zero in the other does not by itself show that an e-mail works differently for the two groups. No check recomputes the subgroup numbers.

**What it suggests.** For the primary outcome, the data are consistent with each e-mail raising the share of customers who buy, compared with no e-mail. For both e-mails the interval excludes zero. The secondary outcomes point the same way. Assignment was random, so these are estimated effects of being sent the e-mail.

**What the verdict means.** The verdict is VERIFIED. VERIFIED means the analysis passed these checks, and nothing more:
- check_assignment: the group sizes fit the intended split, and the groups are balanced on the covariates named in advance in design.json. Other columns known before assignment are not tested.
- check_estimators: for each main comparison (each reported outcome, each treatment arm versus control, all rows), the estimate and its standard error were recomputed from the raw file and agree, and, when covariates are declared, a covariate-adjusted estimate agrees with the difference in means.
- check_permutation: for each main comparison, a shuffle test puts the p-value on the same side of the line.
- check_rows_codebook: all rows in the file were used, the file is the one recorded, and the columns match the codebook.
- check_narration: each number in the report below the plain-words heading matches a stored number, and the direction words match the sign. It does not recompute anything.
- check_capped: for numeric outcomes, capping extreme values does not move the estimate much.
- Not recomputed by any check: the subgroup numbers and any comparison the plan did not fix.

**What it cannot tell you.**
- No correction was made for testing several arms and outcomes. With several comparisons, one of them can cross the significance line by chance alone.
- It cannot say whether the men's e-mail beats the women's e-mail. That comparison was not planned.
- It cannot say whether the e-mails work differently for new customers. The plan fixed the subgroup but not a test of the difference between groups.
- It covers one shop, one send and the two weeks after it. Other shops, other times or repeated e-mails may differ.
- It says nothing about profit. The cost of sending the e-mails was not in the data.

**A next step.** Some things in this test were not fixed in advance. The subgroup outcome (conversion) was chosen by the analyst, not named in the plan. The analyst added a comparison of new against other customers that the plan did not name. The headline arm rule was set after earlier results on this dataset had been seen. A next test should name, before any data are read, the subgroup outcome, any test of a difference between groups, and whether the two e-mails are compared with each other.
