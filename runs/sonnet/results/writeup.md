# Write-up: run sonnet

Question: Do the men's or women's emails make people buy more, and does it work differently for new customers?

The verdict is in report.md. Every result number below comes from results/analysis.json (made by src/06_analysis_json.py) or results/balance.csv (made by src/03_balance.py). This text is made by src/07_writeup.py.

## Method

The estimated effect is the average effect of being assigned to each treatment arm versus control (Mens E-Mail versus No E-Mail). The estimated effect is the average effect of being assigned to each treatment arm versus control (Womens E-Mail versus No E-Mail). The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05.

The headline comparison is conversion for Mens E-Mail versus No E-Mail. It was fixed before this run by a rule (the primary outcome in design.json and the first label in treatment_labels), not chosen from the results.

The design file records that assignment to the groups was random.

## Terms

- Control: the comparison group, No E-Mail.
- Estimated effect: the mean in the e-mail group minus the mean in the control group.
- Percentage point: the plain difference between two percentages.
- 95% interval: a range around the estimate that shows its uncertainty. The method that builds it covers the true value in about 95% of repeated experiments.
- The p-value says how often a gap at least this large would turn up by chance if the treatment did nothing.
- Relative change: the estimated effect divided by the control mean, shown as a percent.
- conversion: whether the customer bought in the following two weeks.
- visit: whether the customer visited the website in the following two weeks.
- spend: the amount the customer spent in the following two weeks.

## Rows

The file has 64000 rows and 64000 were used, in 3 groups (control included). No row was dropped.

## Answer

Do the e-mails make people buy more?

- The data are consistent with Mens E-Mail leading to higher conversion than No E-Mail. Estimated effect 0.68 percentage points, 95% interval 0.50 to 0.86 percentage points, p < 0.001, relative change 118.8%.
- The data are consistent with Womens E-Mail leading to higher conversion than No E-Mail. Estimated effect 0.31 percentage points, 95% interval 0.15 to 0.47 percentage points, p < 0.001, relative change 54.3%.

Does it work differently for new customers?

I am not sure. The subgroup estimates are shown further down, but no test of the difference between new and other customers was fixed in advance, and none was run.

## Outcome: conversion (primary)

- Mens E-Mail versus No E-Mail, conversion: mean 1.25% (21307 customers) against 0.57% (21306 customers). Estimated effect 0.68 percentage points, 95% interval 0.50 to 0.86 percentage points, p < 0.001. Relative change 118.8%. The interval does not include zero. The data are consistent with higher conversion under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, conversion: mean 0.88% (21387 customers) against 0.57% (21306 customers). Estimated effect 0.31 percentage points, 95% interval 0.15 to 0.47 percentage points, p < 0.001. Relative change 54.3%. The interval does not include zero. The data are consistent with higher conversion under Womens E-Mail than under No E-Mail.

## Outcome: visit (secondary)

- Mens E-Mail versus No E-Mail, visit: mean 18.28% (21307 customers) against 10.62% (21306 customers). Estimated effect 7.66 percentage points, 95% interval 7.00 to 8.32 percentage points, p < 0.001. Relative change 72.1%. The interval does not include zero. The data are consistent with higher visit under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, visit: mean 15.14% (21387 customers) against 10.62% (21306 customers). Estimated effect 4.52 percentage points, 95% interval 3.89 to 5.16 percentage points, p < 0.001. Relative change 42.6%. The interval does not include zero. The data are consistent with higher visit under Womens E-Mail than under No E-Mail.

## Outcome: spend (secondary)

- Mens E-Mail versus No E-Mail, spend: mean 1.42 in the outcome's own units (21307 customers) against 0.65 in the outcome's own units (21306 customers). Estimated effect 0.77 in the outcome's own units, 95% interval 0.49 to 1.05 in the outcome's own units, p < 0.001. Relative change 117.9%. The interval does not include zero. The data are consistent with higher spend under Mens E-Mail than under No E-Mail.
- Womens E-Mail versus No E-Mail, spend: mean 1.08 in the outcome's own units (21387 customers) against 0.65 in the outcome's own units (21306 customers). Estimated effect 0.42 in the outcome's own units, 95% interval 0.17 to 0.68 in the outcome's own units, p = 0.001. Relative change 65.0%. The interval does not include zero. The data are consistent with higher spend under Womens E-Mail than under No E-Mail.

## Balance

A standardised difference is the gap in a covariate mean between an e-mail group and the control group, divided by their pooled standard deviation (a measure of spread). A covariate is a customer fact known before assignment.

The covariates are recency, history, mens, womens, newbie. The maximum absolute standardised difference in results/balance.csv is 0.0086 (mens, Womens E-Mail versus No E-Mail).

## Subgroup

The subgroup column is newbie (flagged means a new customer in the previous twelve months). The outcome is conversion.

| newbie | arm | n_control | n_arm | control mean | arm mean | estimated effect | 95% interval | p | relative change |
|---|---|---|---|---|---|---|---|---|---|
| 0 | Mens E-Mail | 10611 | 10621 | 0.77% | 1.39% | 0.62 percentage points | 0.34 to 0.90 percentage points | p < 0.001 | 80.3% |
| 0 | Womens E-Mail | 10611 | 10624 | 0.77% | 0.87% | 0.09 percentage points | -0.15 to 0.34 percentage points | p = 0.451 | 12.1% |
| 1 | Mens E-Mail | 10695 | 10686 | 0.37% | 1.11% | 0.74 percentage points | 0.51 to 0.97 percentage points | p < 0.001 | 197.8% |
| 1 | Womens E-Mail | 10695 | 10763 | 0.37% | 0.90% | 0.53 percentage points | 0.31 to 0.74 percentage points | p < 0.001 | 141.0% |

- Mens E-Mail, customers flagged newbie: the estimated effect is above zero and its interval lies above zero. The data are consistent with higher conversion than under No E-Mail.
- Mens E-Mail, customers not flagged newbie: the estimated effect is above zero and its interval lies above zero. The data are consistent with higher conversion than under No E-Mail.
- Womens E-Mail, customers flagged newbie: the estimated effect is above zero and its interval lies above zero. The data are consistent with higher conversion than under No E-Mail.
- Womens E-Mail, customers not flagged newbie: the estimated effect is above zero and its interval includes zero. The data are consistent with no difference.

These lines look at each group of customers on its own. They do not compare new customers with other customers. An interval that includes zero in one group and not in the other does not show that the groups differ.

## What the results cannot tell you

- No correction was made for testing several arms and outcomes. With several comparisons, one of them can cross the significance line by chance alone.
- They do not say whether one e-mail does better than the other. Mens E-Mail and Womens E-Mail were each compared with No E-Mail only.
- They do not say whether the estimated effects differ between new and other customers.
- The plan named the subgroup column but did not fix its outcome in advance. Using the primary outcome for it is a choice listed in choices.md.
- The rule that picks the headline arm was fixed before this run. The change log in plan.md records that it was set after an earlier run on this dataset had been seen.
- The secondary outcomes are not the headline.
- They cover the following two weeks only. They say nothing about later behaviour, costs or profit, or about other shops or times.
- design.json gives no unit for non-binary outcomes, so none is named here.

## A next step

This test did not fix in advance a direct comparison between the two e-mails, a test of whether the estimated effects differ between new and other customers, or the outcome used for the subgroup. A new experiment could write these down before it starts and then test them.
