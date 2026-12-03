# audit.md

Hillstrom analyst run 1, plan.md v1.6. Role: Auditor. Model: Claude Opus 5.5. Date: Thu 3 Dec 2026.

My flags do not change the verdict. The verdict is code (plan.md section 8).

## RECALL

I have some general memory of published analyses of the Hillstrom data. I did not use it in this audit. I checked every number only against the files listed below.

## MISTAKE

None. I did not open expectation.md, src/my_analysis/verifiers/, src/my_analysis/reference_analyst.py, mistakes.md, data/raw/, data/derived/, or any file in docs/ other than docs/analysis_contract.md.

## What I read, and what I checked it against

Material under review:
- src/09_analysis_hillstrom.py. Checked against plan.md section 6, docs/analysis_contract.md and AGENTS.md.
- results/analysis.json. Checked against docs/analysis_contract.md (keys, units, HC2, 95% interval, two-sided p, row manifest).
- results/balance.csv, results/effects.csv, results/subgroup_newbie.csv. Checked against analysis.json and the script.
- results/writeup.md. Checked each sentence against the results files, design.json, data/README.md and the AGENTS.md wording rules.
- choices.md. Checked each choice against plan.md, design.json and the contract.
- report.md (mainly "## In plain words"). Checked each sentence against results/, verdict.json, plan.md sections 6 and 8, and AGENTS.md.
- verdict.json. Read to see which comparisons the checks covered. I did not judge the verdict.

Standard: plan.md (sections 1, 3, 4, 6, 8, 14), design.json (including business_question), docs/analysis_contract.md, AGENTS.md. I also read data/README.md, as AGENTS.md asks at the start of every session.

What I recomputed by hand: every number in writeup.md and in the plain-words block of report.md, rounded from analysis.json, effects.csv, subgroup_newbie.csv and balance.csv. All of them match the files. The subgroup counts 31856 and 32144 are sums of stored counts (10611 + 10621 + 10624 and 10695 + 10686 + 10763), not stored values. Their sum is 64000.

## (a) Fit

- Business question (design.json line 4): "Do the men's or women's emails make people buy more, and does it work differently for new customers?" Both arms are compared with No E-Mail on conversion, and the newbie split is reported. The analysis answers the question as the plan defines it.
- Estimand, estimator, SE, interval, alpha (plan section 6): difference in means (src line 240-252), HC2 SE in closed form, cross-checked against statsmodels HC2 (src line 255-260, 312-314), 95% normal interval, two-sided p, alpha 0.05. These match. For two groups, sqrt(s2_a/n_a + s2_c/n_c) with ddof 1 is HC2.
- Primary and secondary outcomes: conversion is labelled primary, visit and spend secondary (src line 291; analysis.json "role"). No multiplicity adjustment, as plan section 6 says. Both arms reported, neither adjusted.
- Subgroup: newbie, on conversion (src line 320-379).
- Balance: standardised differences on the 5 design.json covariates (src line 190-233). See flag F2 on where they are shown.
- All rows used: n_file = n_used = 64000 (analysis.json line 154-159). The script stops instead of dropping (src line 160-162).
- No capping: outcomes go in unchanged (src line 268).
- Contract: analysis.json has every key in docs/analysis_contract.md lines 37-47 (constants, design_echo, rows, outcomes with all ten stats, subgroup with levels "0" and "1", balance, headline). The script checks this on read-back (src line 398-421). I found no contract gap.
- The second, covariate-adjusted estimator is not reported. See note N9.

## Findings

Severity: flag = a claim or choice that is wrong, unsupported or should have been fixed in advance. note = minor, or a suggestion.

### Flags

F1. report.md line 41. Flag. The text says what VERIFIED covered more broadly than verdict.json supports.
- "the numbers were recomputed from the raw file and agree". In verdict.json, checks 2 and 3 cover 6 comparisons: 3 outcomes times 2 arms (verdict.json line 142, 233). Nothing in verdict.json shows that the subgroup numbers (report.md line 32-35) or the difference in effects (behind line 37) were recomputed. They were matched as numbers by check 5 only. I cannot open the verifier code, so I am not sure no check reads the subgroup block. verdict.json gives no sign that one does.
- "the groups look alike on what was known before the e-mail". Check 1 tested the 5 pre-declared covariates (balance_dof 10 = 5 covariates times 2 arms, verdict.json line 7). zip_code, channel and history_segment were also known before the e-mail and were not tested. Suggested wording: "on the five measures named in advance".
- AGENTS.md: "VERIFIED means the listed checks passed. It means nothing more." The list should match what the checks did.

F2. report.md (whole file). Flag. Plan section 6 says "Balance table. Standardised differences on the covariates, shown in the report." report.md shows no standardised differences. It only says the groups "look alike" (line 41). writeup.md line 80 gives only the range (-0.009 to 0.008), not the table. The table exists in results/balance.csv.

F3. choices.md line 52; results/analysis.json line 58-61; src line 393-395; writeup.md line 35 and 94; report.md line 39. Flag (should have been fixed in advance). The headline arm (Mens E-Mail) was chosen after the results were seen. The contract requires a headline arm, but neither plan.md nor design.json names one. The rule used (first label in treatment_labels) happens to pick the arm with the larger estimated effect. The analyst and the orchestrator both disclose this, which is good. Could it change a conclusion? I think not here. Both conversion intervals lie above zero (0.50 to 0.86 and 0.15 to 0.47 percentage points), both arms are reported in full, and plan section 9.4 compares the sign for each arm. It does matter for plan section 9.3 ("a VERIFIED headline number"), and for future runs the headline arm should be in design.json.

F4. choices.md line 47; src line 351-360; results/subgroup_newbie.csv line 6-7; writeup.md line 67-74; report.md line 37. Flag (should have been fixed in advance). The difference in effects (new minus existing) was added "at the orchestrator's request". It is not in plan section 6. It carries the answer to the second half of the business question ("does it work differently for new customers?"). Both texts label it descriptive, unplanned and uncorrected, and say "I am not sure this difference is real". That is good. But choices.md does not say whether it was added before or after the within-level subgroup results were seen. I am not sure of the timing. Could it change a conclusion? Possibly. The women's result (p = 0.008, interval 0.11 to 0.76 percentage points) is the only basis for "larger effect for new customers". Another method fixed in advance, such as a correction across arms or outcomes, might give a different reading. I am not sure.

F5. choices.md line 46. Flag (should have been fixed in advance), low impact. Plan section 6 names the subgroup (newbie) but not the outcome it is analysed on. The analyst chose conversion only. This is the natural choice, and it limits unplanned tests. I do not think it changed a conclusion, because visit and spend are secondary and were not split.

F6. results/writeup.md line 10-25; report.md line 11-17. Flag. AGENTS.md: "State in words the estimand, the estimator, the standard errors and alpha before you give the number." Both texts give alpha (0.05) and the interval level. Neither says in words that the estimator is a difference in means, or that the standard errors are robust (HC2). The estimand is only implied ("the effect of being sent each e-mail"). It does not say "average". The script prints all of this to the console (src line 284-285), but that output is not in results/.

### Notes

N1. results/writeup.md line 3; report.md line 7; writeup.md line 15, 17, 23, 34, 37, 79, 91; report.md line 11, 23, 39, 45. Note. Both texts say every number comes from results/. Some do not:
- "two weeks" comes from data/README.md line 12.
- "five things" (writeup line 79) comes from design.json.
- "one hundred percent" (writeup line 23) is an example.
- The counts 31856 and 32144 (writeup line 57) are sums of stored counts.
All are correct. The rule in AGENTS.md is strict, so the claim "every number" is slightly too broad.

N2. results/writeup.md line 15. Note. "Each group was followed for two weeks after the e-mail." The No E-Mail group got no e-mail. data/README.md line 12 says "Outcomes were tracked for the following two weeks." Suggested wording: "for two weeks after the e-mails were sent".

N3. results/writeup.md line 13; report.md line 11. Note. "the effect of being sent each e-mail". The design supports a causal reading, because assignment was random (design.json line 3, data/README.md line 12). Strictly, this is the effect of being assigned to the e-mail group. The data do not show whether e-mails were delivered or opened. I think the wording is acceptable. A short "assigned to receive" would be more exact.

N4. results/writeup.md line 25; report.md line 17. Note. The p-value definition says "a gap this large". It should say "at least this large". Small wording issue.

N5. results/writeup.md line 72; report.md line 37. Note. "consistent with the same effect" and "consistent with no difference" for the men's e-mail. True, but the interval (-0.24 to 0.48 percentage points) is also consistent with a difference of nearly half a point. It would help to add that the data cannot rule out a difference.

N6. report.md line 37. Note. "the effect looks about the same" and "the effect looks larger" do not say "estimated effect". AGENTS.md asks for "estimated effect". The caveats later on the same line are good.

N7. results/writeup.md line 98; report.md line 49. Note. "run a new test that names its main question in advance" may suggest that this test did not. This test did fix its primary outcome in advance. What was not fixed was the headline arm and the new-versus-existing comparison. Suggested wording: say that.

N8. results/writeup.md line 4. Note. "These results have not yet been through the independent checks." This was true when written. It is now out of date, and a reader of writeup.md alone could be misled. report.md is the current source.

N9. choices.md line 42 (item 22). Note. The covariate-adjusted second estimator is not reported. Plan section 6 lists "Covariates for the second estimator". Section 4.2 lists only effect, balance and subgroup, and check 2 computes the Lin estimator itself (verdict.json line 51-147). Emil decided this on 3 Dec. It is not recorded in the plan.md change log, which plan.md line 3 asks for. I am not sure whether this counts as a change to the plan. It cannot change the verdict, because check 2 runs the second estimator anyway.

N10. results/writeup.md, report.md. Note. Neither text says who the customers were: people who bought in the previous 12 months (data/README.md line 12). writeup.md line 86 and report.md line 46 limit generalisation in general terms. Naming the population would make the limit concrete.

N11. design.json line 4; results/writeup.md line 17-18. Note. "buy more" in the business question could mean more buyers (conversion) or more money (spend). The plan fixes conversion as primary, and the texts follow it. Spend is labelled secondary. Both point the same way here, so there is no conflict. I mention it only because a shop owner may read "buy more" as spend.

N12. report.md line 5, 7, 53, 57-62. Note. Line 7 says the report was written before the full checks. Lines 5 and 57-62 report full-check results, including check_narration. So the report was edited after check 5 ran. Check 5 reads only the plain-words block. If that block did not change, nothing is affected. I am not sure whether it changed. git history could confirm it.

N13. report.md line 66. Note. I could not check the "Expectation and result" section, because expectation.md is off-limits to me. I am not sure whether it is accurate. It correctly says the forecast is contaminated and counts as no evidence (plan v1.6).

N14. choices.md line 69 (item 33). Note. The analyst read qualitative notes on the outcomes ("rare event", "heavily skewed") in hillstrom_codebook.json before the gate allowed outcome values. They contain no numbers. I am not sure whether this falls under the gate in plan section 10. The expectation agent is allowed to read the same codebook, so I think it does not.

## (c) Choices, one by one

For each choice: should it have been fixed in advance, and could making it after seeing results have changed a conclusion?

| # | Choice | Fix in advance? | Could it change a conclusion? |
|---|---|---|---|
| 1 | Seed 20261203 | No. No step draws random numbers. | No |
| 2 | Import jsonio via sys.path | No | No |
| 3 | Checksum file format, exit on DIFFERENT | No | No |
| 4 | Byte-level row-count guard | No | No |
| 5 | pandas default NA tokens | No. Check 4 also tests for missing values. | No |
| 6 | recency treated as numeric | Yes, ideally. README and codebook disagree (items 30-31). | No. It affects only descriptive balance numbers. |
| 7 | history_segment, zip_code, channel not used | Already fixed by design.json and plan section 6 | No |
| 8-12 | Row filters counted, not applied; manifest | No. They follow the plan and the contract. | No |
| 13-14 | Standardised-difference formula | Yes, ideally ("standardised differences" is not defined in the plan) | No. It is descriptive, and check 1 does the test. |
| 15-16 | No balance test in analysis; balance.csv format | No | No |
| 17 | Normal reference, not t | Yes, ideally | No. At about 21,300 per arm the difference is tiny, and no p-value is near 0.05 (closest: 0.45 and 0.008). |
| 18-19 | Closed-form HC2, two-arm fits | No. It equals HC2 in a saturated model. | No |
| 20 | relative_change = estimate / control mean | Yes, ideally (the contract names the key, not the formula) | No |
| 21 | effects.csv format | No | No |
| 22 | Second estimator not reported | Yes. See N9. | No. Check 2 computes it. |
| 23 | Subgroup on conversion only | Yes. See F5. | Unlikely |
| 24 | Descriptive difference in effects | Yes. See F4. | Possibly. It carries the "new customers" answer. I am not sure. |
| 25 | Direction: new minus existing | No | No. Only the sign convention. |
| 26 | Headline arm Mens E-Mail | Yes. See F3. | Not for the conversion conclusion. It would change which number is "the headline". |
| 27-29 | Write-up generated from files, rounding, asserts | No | No. The asserts make the text fail rather than go wrong. |
| 30-33 | Documentation differences | The README and codebook conflicts should be resolved in advance | No |

## Summary

- The analysis fits plan section 6 and the contract. It uses the right estimator, HC2 SE, 95% normal interval, two-sided p and alpha 0.05. All 64,000 rows are used, with no capping. Primary and secondary outcomes are labelled. analysis.json has every contract key.
- Every number I checked in writeup.md and in report.md's plain-words block matches the results files after rounding.
- Wording is mostly good. Both texts use "estimated effect" and "the data are consistent with", never "proves". Causal language is limited to what random assignment supports. Secondary outcomes and the descriptive subgroup comparison are labelled and do not carry the headline.
- 6 flags:
  - F1: report.md describes VERIFIED as covering more than the checks covered (the subgroup numbers, and covariates beyond the five).
  - F2: the balance table is not shown in the report, as plan section 6 requires.
  - F3: the headline arm was chosen after the results were seen.
  - F4: the difference in effects was added outside the plan, and it carries the new-customer answer.
  - F5: the subgroup outcome was not fixed in advance.
  - F6: the estimator and the SE type are not stated in words.
- 14 notes, mostly small wording points.
- I am not sure about:
  - whether any check recomputes the subgroup block;
  - when the difference in effects was added, relative to seeing the subgroup results;
  - whether the plain-words block changed after check 5 ran;
  - whether the expectation section of report.md is accurate.

My flags do not change the verdict. The verdict is code (plan.md section 8).
