# Report: Hillstrom e-mail test, analyst run one

Verdict: VERIFIED

First taken from the core checks, then confirmed by the full checks, including check_narration. Final result in verdict.json.

Written by the orchestrator (Claude Opus 5.5, main session), after the core checks and before the full checks. Every number below the next heading comes from results/analysis.json. Each check's own numbers are in verdict.json.

## In plain words

**What was tested.** A shop sent a men's e-mail to one group of customers, a women's e-mail to a second group, and no e-mail to a third. Customers were put in the groups by chance. So a gap between the groups estimates the effect of being sent the e-mail. All 64,000 customers were used. The main measure is conversion: did the customer buy anything in the two weeks after.

**Terms, explained once.**
- A percentage point is the plain gap between two percentages.
- Relative change is the gap as a share of the no-e-mail level.
- The 95% interval is the range of effects the data are consistent with.
- The p-value says how often a gap this large would turn up by chance if the e-mail did nothing. Small means chance alone is an unlikely explanation. The line used is 0.05.

**What happened: buying (the main answer).**
- Mens E-Mail, conversion: 1.25% bought, against 0.57% with no e-mail. Estimated effect 0.68 percentage points higher (95% interval 0.50 to 0.86 percentage points, p < 0.001). Relative change 119%.
- Womens E-Mail, conversion: 0.88% bought, against 0.57% with no e-mail. Estimated effect 0.31 percentage points higher (95% interval 0.15 to 0.47 percentage points, p < 0.001). Relative change 54%.

The relative changes look large because few customers buy at all in two weeks.

**What happened: visits and spend (secondary).** These were tested next to the main measure with no correction for running several tests. Treat them as support, not as separate findings.
- Mens E-Mail, visit: 18.3% against 10.6%. Estimated effect 7.7 percentage points higher (95% interval 7.0 to 8.3 percentage points, p < 0.001).
- Womens E-Mail, visit: 15.1% against 10.6%. Estimated effect 4.5 percentage points higher (95% interval 3.9 to 5.2 percentage points, p < 0.001).
- Mens E-Mail, spend per customer: $1.42 against $0.65. Estimated effect $0.77 higher (95% interval $0.49 to $1.05, p < 0.001).
- Womens E-Mail, spend per customer: $1.08 against $0.65. Estimated effect $0.42 higher (95% interval $0.17 to $0.68, p = 0.001).

**New customers.** The same comparison on buying, repeated for existing and for new customers.
- Mens E-Mail, conversion, existing customers: estimated effect 0.62 percentage points (95% interval 0.34 to 0.90 percentage points, p < 0.001).
- Mens E-Mail, conversion, new customers: estimated effect 0.74 percentage points (95% interval 0.51 to 0.97 percentage points, p < 0.001).
- Womens E-Mail, conversion, existing customers: estimated effect 0.09 percentage points (95% interval −0.15 to 0.34 percentage points, p = 0.45).
- Womens E-Mail, conversion, new customers: estimated effect 0.53 percentage points (95% interval 0.31 to 0.74 percentage points, p < 0.001).

For the men's e-mail, the effect looks about the same for new and existing customers. For the women's e-mail, the effect looks larger for new customers, and for existing customers its interval includes zero. Two separate intervals do not show a difference by themselves, so the analyst also compared the two effects directly. That comparison was not fixed in the plan and is not corrected for several tests. For the men's e-mail it is consistent with no difference. For the women's e-mail it is consistent with a larger effect for new customers. I am not sure that difference is real. It should be confirmed in a new test before anyone acts on it.

**What it suggests.** The data are consistent with both e-mails raising the share of customers who buy within two weeks. The men's e-mail is the headline comparison. The analyst chose it after seeing the results, and both e-mails are shown in full.

**What the verdict means.** VERIFIED means the analysis passed these checks: the numbers were recomputed from the raw file and agree, all rows were used, the groups look alike on what was known before the e-mail, a shuffle test agrees, and the text matches the files. It means nothing more. It does not mean the result is true.

**What it cannot tell you.**
- Whether the e-mails are worth sending. There is no cost data, so nothing here is about profit.
- What happens after two weeks.
- Whether the same holds for other customers, other shops or other times.
- Why the e-mails worked.

**A next step.** If you plan to send one of these e-mails again, run a new test that names its main question in advance and records costs. If the new-customer pattern matters to you, make it the main question of that test.

## Checks

The orchestrator ran src/04_run_checks.py with --core-only before writing this report, then the full checks after. Each check's numbers are in verdict.json.

| check | result |
|---|---|
| check_assignment | pass |
| check_estimators | pass |
| check_permutation | pass |
| check_rows_codebook | pass |
| check_capped | pass |
| check_narration | pass |

## Expectation and result

The Hillstrom expectation (expectation.md) is contaminated: the expectation sub-agent said it drew on remembered published results (M33). For both e-mails the sign it gave matches the estimate, and the estimate lies inside the range it gave. Its baseline range also contains the no-e-mail rate. Its numbers are in expectation.md. Because it is contaminated, this counts as no evidence for or against the expectation step (plan v1.6).

## Audit

The auditor has not run yet. Its flags will be shown here. They do not change the verdict.
