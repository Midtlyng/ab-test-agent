Verdict: VERIFIED
First taken from the core checks. The final result is in verdict.json.

Every result number in this report comes from a file in runs/sonnet/results/ or from verdict.json.

## Method

The estimated effect is the average effect of being assigned to each treatment arm versus control (Mens E-Mail versus No E-Mail). The estimated effect is the average effect of being assigned to each treatment arm versus control (Womens E-Mail versus No E-Mail). The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05.

## Balance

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

Subgroup column: newbie (1 = new customer in the previous 12 months). Outcome: conversion. Source: runs/sonnet/results/analysis.json (made by runs/sonnet/src/06_analysis_json.py). No check recomputes these numbers.

| newbie | arm | n_control | n_arm | estimated effect | 95% interval | p |
|---|---|---|---|---|---|---|
| 0 | Mens E-Mail | 10611 | 10621 | 0.62 percentage points | 0.34 to 0.90 percentage points | p < 0.001 |
| 0 | Womens E-Mail | 10611 | 10624 | 0.09 percentage points | -0.15 to 0.34 percentage points | p = 0.451 |
| 1 | Mens E-Mail | 10695 | 10686 | 0.74 percentage points | 0.51 to 0.97 percentage points | p < 0.001 |
| 1 | Womens E-Mail | 10695 | 10763 | 0.53 percentage points | 0.31 to 0.74 percentage points | p < 0.001 |

## Checks

| check | result |
|---|---|
| check_assignment | pass |
| check_estimators | pass |
| check_permutation | pass |
| check_rows_codebook | pass |
| check_narration | pass |
| check_capped | pass |

## Expectation and result

**The forecast is contaminated.** expectation.md and plan.md (v1.6) say it draws on remembered published results for this dataset. It counts as no evidence for or against the expectation step. It was written for run 1 and copied into this run.

Primary outcome: conversion.

| arm versus No E-Mail | expected sign | expected size | expected range | estimated effect | 95% interval | p | sign | against the range |
|---|---|---|---|---|---|---|---|---|
| Mens E-Mail | positive | +0.65 percentage points (relative +110%) | +0.4 to +0.9 percentage points (relative +60% to +160%) | 0.68 percentage points (relative 118.8%) | 0.50 to 0.86 percentage points | p < 0.001 | same | estimate inside, above the expected size |
| Womens E-Mail | positive | +0.3 percentage points (relative +50%) | +0.1 to +0.55 percentage points (relative +15% to +95%) | 0.31 percentage points (relative 54.3%) | 0.15 to 0.47 percentage points | p < 0.001 | same | estimate inside, above the expected size |

### Deviation (decided by Emil)

This run is labelled **"analyst reported recalled numbers"** and cannot be called blind to published results.

- The analyst's reply started with "RECALL: numbers recalled". That is a stop condition of the command, and the run stopped after the analyst stage.
- Emil decided to continue from the core checks. The decision, dated 5 Dec at 16:15 and stated as made before seeing any result of this run, is recorded word for word in record.md.
- Emil's reasons: the checks recompute the reported estimates from the raw file; the risk is in choices and wording, which the auditor reviews; plan.md section 9.4 needs a verdict from this run. Rerunning until the RECALL line was clean was rejected because it would select runs on that line.
- Orchestrator note on scope: the recomputation covers each reported outcome and treatment arm versus control on all rows. No check recomputes the subgroup numbers. The core check output shows no recomputation of the balance table or the relative changes.
- The Orchestrator's own starting context held a recent commit message that names run 2's verdict. The analyst reported seeing it too.

## Audit

The auditor's reply started with "RECALL: numbers recalled". Under Emil's deviation (above) this was logged and the run went on. This audit is not blind to published results.

The auditor raised six flags and eleven notes.

- F1, wrong: the plain words say "more website visits" and "more buying", but visit and conversion record whether a customer visited or bought at all.
- F2, should have been fixed in advance: the subgroup outcome was settled only after run 1 results were seen.
- F3, should have been fixed in advance: the plan fixes no test between subgroup levels, so the new-customer half of the question stays unanswered.
- F4, should have been fixed in advance: the headline arm rule was set after run 1 results on the same data.
- F5, should be recorded: continuing past the RECALL stop has no entry in plan.md.
- F6, unsupported by omission: the plain words do not say that no check is shown to recompute the relative changes.

The full text is in audit.md. The flags do not change the verdict.

## In plain words

### What was tested

The estimated effect is the average effect of being assigned to each treatment arm versus control (Mens E-Mail versus No E-Mail). The estimated effect is the average effect of being assigned to each treatment arm versus control (Womens E-Mail versus No E-Mail). The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05.

The question was: do the men's or women's e-mails make people buy more, and does it work differently for new customers? The design file records that assignment to the groups was random. The file has 64000 rows and 64000 were used.

### Terms

- Control: the comparison group, which got no e-mail.
- Estimated effect: the mean in an e-mail group minus the mean in the control group.
- Percentage point: the plain difference between two percentages.
- Interval: a range around the estimate that shows its uncertainty.
- The p-value says how often a gap at least this large would turn up by chance if the treatment did nothing.
- Relative change: the estimated effect divided by the control mean, shown as a percent.
- conversion: whether the customer bought in the following two weeks.
- visit: whether the customer visited the website in the following two weeks.
- spend: the amount the customer spent in the following two weeks.

### Headline

The headline comparison is conversion for Mens E-Mail versus No E-Mail. It was fixed before this run by a rule (the primary outcome in design.json and the first label in treatment_labels), not chosen from the results.

### What happened

Primary outcome:

- Mens E-Mail, conversion: 1.25% against 0.57% in control. Estimated effect 0.68 percentage points, 95% interval 0.50 to 0.86 percentage points, p < 0.001. Relative change 118.8%.
- Womens E-Mail, conversion: 0.88% against 0.57% in control. Estimated effect 0.31 percentage points, 95% interval 0.15 to 0.47 percentage points, p < 0.001. Relative change 54.3%.

Secondary outcomes:

- Mens E-Mail, visit (secondary): 18.28% against 10.62% in control. Estimated effect 7.66 percentage points, 95% interval 7.00 to 8.32 percentage points, p < 0.001. Relative change 72.1%.
- Womens E-Mail, visit (secondary): 15.14% against 10.62% in control. Estimated effect 4.52 percentage points, 95% interval 3.89 to 5.16 percentage points, p < 0.001. Relative change 42.6%.
- Mens E-Mail, spend (secondary): mean 1.42 against 0.65 in control, in the outcome's own units. Estimated effect 0.77 in the outcome's own units, 95% interval 0.49 to 1.05 in the outcome's own units, p < 0.001. Relative change 117.9%.
- Womens E-Mail, spend (secondary): mean 1.08 against 0.65 in control, in the outcome's own units. Estimated effect 0.42 in the outcome's own units, 95% interval 0.17 to 0.68 in the outcome's own units, p = 0.001. Relative change 65.0%.

Subgroup (new customers and other customers, primary outcome):

- Among new customers, the estimated effects of both e-mails are above zero, and both intervals lie above zero.
- Among other customers, the estimated effect of the men's e-mail is above zero and its interval lies above zero.
- Among other customers, the estimated effect of the women's e-mail is above zero, but its interval includes zero. For that group the data are consistent with no difference from control.
- I am not sure whether the e-mails work differently for new customers. No test comparing new customers with other customers was fixed in advance, and none was run.

### What it suggests

The data are consistent with each of the two e-mails leading to more buying, more website visits and more spending than sending no e-mail, over the two weeks that were tracked. This reading across all customers does not say which e-mail is better.

### What the verdict means

VERIFIED means the analysis passed these checks, and nothing more:

- check_assignment: the group sizes fit the intended split, and the groups are balanced on the covariates named in advance in design.json. Other columns known before assignment are not tested.
- check_estimators: for each main comparison (each reported outcome, each treatment arm versus control, all rows), the estimate and its standard error were recomputed from the raw file and agree, and, when covariates are declared, a covariate-adjusted estimate agrees with the difference in means.
- check_permutation: for each main comparison, a shuffle test puts the p-value on the same side of the line.
- check_rows_codebook: all rows in the file were used, the file is the one recorded, and the columns match the codebook.
- check_narration: each number in the report below the plain-words heading matches a stored number, and the direction words match the sign. It does not recompute anything.
- check_capped: for numeric outcomes, capping extreme values does not move the estimate much.
- Not recomputed by any check: the subgroup numbers and any comparison the plan did not fix.

### What it cannot tell you

- No correction was made for testing several arms and outcomes. With several comparisons, one of them can cross the significance line by chance alone.
- It does not say whether one e-mail does better than the other. Each was compared with no e-mail only.
- It does not say whether the estimated effects differ between new customers and other customers.
- The rule that picks the headline arm was fixed before this run. The change log in plan.md records that it was set after an earlier run on this dataset had been seen.
- The secondary outcomes are not the headline.
- It covers the following two weeks only. It says nothing about later behaviour, costs or profit, or about other shops or times.

### A next step

This test did not fix in advance a direct comparison between the two e-mails, a test of whether the estimated effects differ between new customers and other customers, or the outcome used for the subgroup. A new experiment could write these down before it starts and then test them.
