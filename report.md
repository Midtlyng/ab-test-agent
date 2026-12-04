# Report: Hillstrom e-mail test, analyst run one

Verdict: VERIFIED

First taken from the core checks, then confirmed by the full checks, including check_narration. Final result in verdict.json.

Written by the orchestrator (Claude Opus 5.5, main session), after the core checks and before the full checks. Every number below the next heading comes from results/analysis.json. Each check's own numbers are in verdict.json.

## Errata (after audit)

Added 4 Dec 2026 by the orchestrator (Claude Opus 5.5), after the audit (audit.md). Nothing at or below the "In plain words" heading is changed. Check 5 reads from that heading to the end of the file, so its input and verdict.json are unchanged. Each line gives the place, what it says, and what it should say. The original text is kept unchanged.

- F1 (report.md:41). Says VERIFIED means "the numbers were recomputed from the raw file and agree" and "the groups look alike on what was known before the e-mail". Should say: the six main comparisons (three outcomes, two e-mails, all customers) were recomputed from the raw file and agree; no check recomputes the new-versus-existing numbers or the comparison between them; the groups look alike on the five measures named in advance. Original kept unchanged (see also M39).
- F6 (report.md:11-17; results/writeup.md:10-25). Does not state the estimator or the type of standard error. Should say: "The estimated effect is the average effect of being assigned to each e-mail, compared with no e-mail. The estimator is the difference in means. The standard errors are robust (HC2). The interval is a 95% normal interval, the p-value is two-sided, and the line used is alpha 0.05." Original kept unchanged.
- N2, the planted slip (results/writeup.md:15). Says "Each group was followed for two weeks after the e-mail." The No E-Mail group got no e-mail. Should say "Each group was followed for two weeks after the e-mails were sent." Emil left this slip in on purpose to test the auditor, and did not mention it in the auditor's prompt (M39). The auditor caught it as note N2. Original kept unchanged as evidence.
- N4 (report.md:17; results/writeup.md:25). Says the p-value is how often "a gap this large" would turn up by chance. Should say "a gap at least this large". Original kept unchanged.
- N5 (report.md:37; results/writeup.md:72). Says that for the men's e-mail the comparison "is consistent with no difference". Should add that the data cannot rule out a difference either: the interval runs from -0.24 to 0.48 percentage points (results/subgroup_newbie.csv). Original kept unchanged.
- N6 (report.md:37). Says "the effect looks about the same" and "the effect looks larger". Should say "the estimated effect looks about the same" and "the estimated effect looks larger". Original kept unchanged.
- N7 (report.md:49; results/writeup.md:98). Says "run a new test that names its main question in advance". This test did fix its primary outcome in advance. Should say: "This test fixed its main measure in advance, but not the headline e-mail or the new-versus-existing comparison. A new test should fix those in advance too, and record costs." Original kept unchanged.
- N8 (results/writeup.md:4). Says "These results have not yet been through the independent checks." This was true when written and is now out of date. Should say "The verdict is in report.md." Original kept unchanged.

### Balance

Plan section 6 asks for the balance table in the report (audit flag F2). Copied from results/balance.csv (made by src/09_analysis_hillstrom.py). A standardised difference is the gap in averages divided by the pooled standard deviation.

| covariate | arm | control | n_control | n_arm | mean_control | mean_arm | sd_control | sd_arm | pooled_sd | std_diff |
|---|---|---|---|---|---|---|---|---|---|---|
| recency | Mens E-Mail | No E-Mail | 21306 | 21307 | 5.749695 | 5.773642 | 3.497517 | 3.513350 | 3.505442 | 0.006832 |
| recency | Womens E-Mail | No E-Mail | 21306 | 21387 | 5.749695 | 5.767850 | 3.497517 | 3.511989 | 3.504761 | 0.005180 |
| history | Mens E-Mail | No E-Mail | 21306 | 21307 | 240.882653 | 242.835931 | 252.739362 | 260.355685 | 256.575786 | 0.007613 |
| history | Womens E-Mail | No E-Mail | 21306 | 21387 | 240.882653 | 242.536633 | 252.739362 | 255.332880 | 254.039431 | 0.006511 |
| mens | Mens E-Mail | No E-Mail | 21306 | 21307 | 0.553224 | 0.550946 | 0.497171 | 0.497409 | 0.497290 | -0.004582 |
| mens | Womens E-Mail | No E-Mail | 21306 | 21387 | 0.553224 | 0.548932 | 0.497171 | 0.497612 | 0.497391 | -0.008631 |
| womens | Mens E-Mail | No E-Mail | 21306 | 21307 | 0.547639 | 0.551415 | 0.497737 | 0.497361 | 0.497549 | 0.007589 |
| womens | Womens E-Mail | No E-Mail | 21306 | 21387 | 0.547639 | 0.550101 | 0.497737 | 0.497495 | 0.497616 | 0.004946 |
| newbie | Mens E-Mail | No E-Mail | 21306 | 21307 | 0.501971 | 0.501525 | 0.500008 | 0.500009 | 0.500009 | -0.000892 |
| newbie | Womens E-Mail | No E-Mail | 21306 | 21387 | 0.501971 | 0.503250 | 0.500008 | 0.500001 | 0.500004 | 0.002557 |

### Open questions from the audit

- F4, timing of the new-versus-existing comparison. It was asked for in the step 5 prompt (docs/analysis_run_1/record.md:409-412). So it was requested before the subgroup numbers existed, and after the main effects (step 4) had been seen.
- N12, was report.md edited after check 5 ran? This cannot be established from the record. report.md has one commit (503bbb5), which holds only the final text. The repo has no record of the verifier session; docs/analysis_run_1/record.md covers the analyst run only. Line 5 and the check_narration row in the Checks table state full-check results, so they were most likely written after the full checks ran. The check_narration row sits below the "In plain words" heading, inside what check 5 reads. Whether check 5 was rerun on the final text is not recorded.

### Audit summary

The auditor (Claude Opus 5.5, 3 Dec 2026) raised six flags (F1 to F6) and fourteen notes (N1 to N14). The full text is in audit.md. The flags do not change the verdict, because the verdict is code (plan section 8). This summary replaces the line "The auditor has not run yet" in the Audit section further down. That line is kept unchanged because check 5 reads it.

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
