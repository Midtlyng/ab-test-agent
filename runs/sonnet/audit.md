# Audit: run sonnet

Role: Auditor. Flags do not change the verdict.

## Scope and limits of this audit

- Read: runs/sonnet/src/ (01 to 07), runs/sonnet/results/ (writeup.md, analysis.json, balance.csv), runs/sonnet/choices.md, report.md, verdict.json, design.json. Standard: plan.md, docs/analysis_contract.md, AGENTS.md, data/README.md.
- Not opened: any expectation.md, record.md, verifier code, data files, derived folders. No code was run. Numbers were compared by reading.
- RECALL for this audit: numbers recalled. No recalled number is stated here or used to judge any value. This audit is not blind to published results.
- The git status text in my starting context held a commit message that names run 2's verdict. I did not go looking for it.

## Result of the number check

I found no mismatch between a result number in writeup.md, or in report.md's plain-words section, and analysis.json or balance.csv, after rounding. This covers arm and control means, estimates, intervals, p-values, relative changes, row counts, the subgroup table and the maximum standardised difference (writeup.md:61, balance.csv:7). The report's balance table (report.md:14-23) agrees with balance.csv in the rows I compared by eye. Check results in report.md:40-45 agree with verdict.json.

I could not check the expected sign, size and range in report.md:55-56, because expectation.md is closed to me. The comparison words in those rows ("inside", "above the expected size") follow from the numbers as printed there.

## Fit with plan.md section 6, section 8 and the contract

- Estimand, difference in means, HC2 SE, 95% normal interval, two-sided p and alpha 0.05 match (01_common.py:78-92; writeup.md:9).
- Conversion is primary, visit and spend are labelled secondary, both arms are reported, none is adjusted.
- Subgroup column and covariates match design.json. The second estimator is not reported, as plan.md:173 records.
- All rows are used. No capping or dropping of outcomes (02_load_check.py:96-106; analysis.json:154-159).
- analysis.json has the contract's keys. The headline sentence and Method sentence are word for word.
- verdict.json shows six passes, no warnings, and VERIFIED. This agrees with the section 8 rule. report.md uses "passed these checks" and does not say "true".
- Assignment is recorded as random (design.json:3; data/README.md:12), so causal wording is permitted by the design.

## Flags

### F1. Wrong: "more website visits"
report.md:119. `visit` is 1 if the customer visited at all in the two weeks (data/README.md:27; report.md:89). The estimate is a difference in the share of customers who visited. It says nothing about the number of visits. The data are consistent with more customers visiting. "More buying" in the same sentence has the same ambiguity for conversion: it is the share of customers who bought, not the amount bought.

### F2. Should have been fixed in advance: subgroup outcome
choices.md:17; 05_subgroup.py:17; plan.md:66 and plan.md:174. Section 6 names the column but no outcome. Conversion was first used in run 1 and recorded after results were seen. In this run the task prompt asked for it. A different outcome could give a different pattern of intervals that include or exclude zero. I am not sure whether it would, since no other outcome was computed here. writeup.md:86 and report.md:144 disclose that it was not fixed.

### F3. Should have been fixed in advance: no test of the difference between subgroup levels
choices.md:18; plan.md:66. The business question asks whether the e-mails work differently for new customers (design.json:4). The plan fixes no test for that. Not adding one after results, and answering "I am not sure" (writeup.md:40; report.md:115), is consistent with the files. The gap is in the plan: half of the question cannot be answered by this analysis. A test chosen now could change that answer.

### F4. Should have been fixed in advance: headline arm rule
choices.md:8; plan.md:180; plan.md:116; report.md:94 and 138. The rule was fixed before this run but after run 1 results on the same data were seen. The fixed sentence "not chosen from the results" is true of this run's procedure only. report.md:138 and writeup.md:87 say so. In this run both arms have conversion intervals above zero, so leading with the other arm would not change a direction. It would change which estimate is the headline.

### F5. Should be recorded in plan.md: continuing past the RECALL stop
report.md:58-64; plan.md:182. The change log says the command stops on "numbers recalled". The run stopped and was then continued by decision. report.md discloses this clearly. plan.md (version 1.7) has no entry for the deviation, although AGENTS.md asks that plan.md be followed and changes be asked for and logged. I did not open record.md, so I cannot confirm the wording or timing of the decision. It does not alter the verdict rule or any computation I read.

### F6. Unsupported by omission: what the checks did not recompute
report.md:100-108 and 123-131. The plain-words section gives group means and relative changes. Its list of things "not recomputed by any check" names only the subgroup numbers and unfixed comparisons. report.md:65 says the core check output shows no recomputation of the balance table or the relative changes, and verdict.json holds no relative change. A reader of the plain words alone could take the relative changes as recomputed. The block is fixed contract wording (docs/analysis_contract.md:111-124), so the gap is in the contract. I am not sure what the checks compute internally, because I did not read them.

## Notes (minor)

- N1. writeup.md:77 and report.md:114 (07_writeup.py:209-212). For the women's e-mail among customers not flagged newbie, the text says the data are consistent with no difference. It leaves out "and also with the other values inside the interval", which the same script uses for main outcomes (07_writeup.py:59-60). Without it a reader may take "no difference" as the finding. writeup.md:79 and report.md:115 limit the damage.
- N2. report.md:72-144. The plain-words section does not mention that the analyst reported recalled numbers or that the run cannot be called blind (report.md:60). A user who reads only that section will not know.
- N3. 02_load_check.py:62-65; choices.md:26. For outcome columns the script checks type and missing values only. The stated assumptions "0/1" for conversion and visit (02_load_check.py:24-25) are not tested by the analyst. check_rows_codebook passed on columns and levels. AGENTS.md asks for assumptions to be compared with data/README.md and every difference reported. The script compares with codebook.json. The only difference I saw recorded is the missing spend unit (choices.md:38).
- N4. report.md:107-108; writeup.md:54-55. Spend is "in the outcome's own units", as the contract requires, although data/README.md:29 says dollars. This is harder to read. The cause is design.json giving no unit.
- N5. writeup.md:67-72. The writeup's subgroup table adds group means and relative changes for subgroup cells. No check recomputes them, and writeup.md does not say that the subgroup numbers are unchecked (report.md:27 does). choices.md:42 describes the layout but not these added columns. Large relative changes on low control means are easy to over-read.
- N6. report.md:10-23 and report.md:72-144. The balance table and plain-words numbers do not name the script that made them in those sections (AGENTS.md rule 3). writeup.md:5 and report.md:27 do name scripts.
- N7. verdict.json, check_capped. The capped and uncapped spend estimates differ only at floating-point level. This suggests that the cap removed nothing from the compared arms, so the pass at report.md:45 says little about sensitivity to extreme values here. I am not sure, since I did not read the data or the check.
- N8. choices.md:47. 07_writeup.py was edited after its first run, so after results existed. The stated change is wording only. I cannot verify the earlier version from the files I read.
- N9. 07_writeup.py:131-132 and 235. "No row was dropped" and the sentence about missing units are typed text, not derived from a comparison. Both agree with analysis.json and design.json in this run.
- N10. choices.md:30 and 32. No e-mail versus e-mail comparison and no multiplicity correction. The second is fixed by plan.md:64. The first is not fixed either way. Both are stated as limits (report.md:135-136). Adding the comparison after results would be an unplanned test. Not adding it changes no conclusion that is made.
- N11. report.md:70. The Audit section is still a placeholder at the time of this audit.

## Other choices in choices.md

Items 2 to 5, 7, 12 to 18, 20, 21, 23, 25 and 27 (order, SE formula, normal approximation, pairwise rows, no capping, data checks, balance output, seed, rounding, method sentence, layout, files, libraries) are either fixed by plan.md, the contract or AGENTS.md, or are presentation and housekeeping. I do not see how making them after results would have changed a conclusion. Item 6 (no Lin estimate) is recorded in plan.md:173, and check_estimators reports a largest gap below its limit. Items 19, 22 and 24 follow the contract and the design. I found no outcome result typed into the scripts.

## Wording

No "proves". "Estimated effect" is used for the results. I found no size words describing an estimate in writeup.md or in report.md's plain words. The contract's own sentence on check_capped uses "much" (report.md:130). The forecast is labelled contaminated (report.md:49), as plan.md:170 requires. The main wording problem is F1.
