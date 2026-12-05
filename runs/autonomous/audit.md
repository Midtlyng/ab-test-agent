# audit.md - run autonomous

Role: Auditor (Claude Opus 5.5), 5 Dec 2026. One role in this session.
RECALL: dataset recognised, no numbers recalled.

Read as material: runs/autonomous/src/01 to 07, runs/autonomous/results/ (analysis.json, balance.csv,
subgroup_difference.csv, writeup.md), runs/autonomous/choices.md, runs/autonomous/report.md,
runs/autonomous/verdict.json.
Read as the standard: plan.md (v1.7), runs/autonomous/design.json, docs/analysis_contract.md, AGENTS.md,
data/README.md.
Not opened: any expectation.md, record.md, verifier code, reference analyst, mistakes.md, data/raw,
data/derived, runs/autonomous/derived, other runs, root results/report/audit/choices.

These flags do not change the verdict. The verdict is code (plan section 8).

## Summary

- Numbers: every number in writeup.md and in the plain-words section of report.md was traced to
  results/analysis.json, results/subgroup_difference.csv, results/balance.csv or verdict.json, and matches
  after rounding. No mismatch found.
- Fit with plan section 6 and the contract: estimand, estimator (difference in means), HC2 SE, 95% interval,
  two-sided p, alpha 0.05, both arms against control, secondary outcomes labelled, no multiplicity adjustment,
  subgroup newbie, balance table with standardised differences, all 64,000 rows used, no capping, seeds printed.
  The second (covariate-adjusted) estimator is not reported; plan v1.7 records that as decided.
- Causal wording: design.json gives assignment "random" and data/README.md section 1 says customers were
  randomly assigned, so "estimated effect" wording is supported.
- Three flags, eight notes.

## Flags

F1. Unplanned subgroup gap test leads to a conclusion in writeup.md that report.md says cannot be drawn.
- writeup.md:77-82 and writeup.md:89; src/05_subgroup.py:51-66; choices.md:13 (item 9).
- writeup.md:89 says, for Womens E-Mail, "the interval for the gap between new customers and the others does
  not include zero; the estimate for new customers is higher". That is a claim that the e-mail works
  differently for new customers. It rests on a comparison the plan did not fix (plan section 6 names only
  the subgroup), that no check recomputes, and that is not adjusted for the several comparisons made.
  report.md:124 says the opposite: "It cannot say whether the e-mails work differently for new customers."
  The two documents disagree on the answer to the second half of the business question.
- Should have been fixed in advance: yes. The business question in design.json:4 asks about new customers
  directly, so a test of the difference between levels was foreseeable before the data were read.
- Could making it after seeing results change a conclusion: yes. It is the only basis for the writeup.md:89
  claim. Whether the analyst saw the within-level results before deciding to add it I cannot tell from the
  code (both are computed in one script run); I am not sure. The label "added comparison, not fixed in
  advance" is present (writeup.md:77, 91, 98), which helps, but the bullet at writeup.md:89 still states a
  direction without that caveat in the same sentence.

F2. Subgroup outcome not fixed in advance.
- choices.md:11 (item 7); writeup.md:86; report.md:128.
- Plan section 6 names the subgroup (newbie) but not its outcome. The run used conversion. Plan v1.7 already
  records this gap for run 1 (audit F5 there) as "a record, not a pre-registration". It is still open for
  this run. Should have been fixed in advance: yes. Could it change a conclusion: possibly; a different
  subgroup outcome (visit or spend) could give a different within-level pattern. Here choices.md:11 says the
  command prompt said "on the primary outcome", so the choice was made before results, which lowers the risk.
- Related inconsistency: report.md:128 says the subgroup outcome "was chosen by the analyst". choices.md:11
  says the command prompt set it. One of the two is imprecise.

F3. report.md says all result numbers come from results/ or verdict.json, but two sections draw on other files.
- report.md:4 versus report.md:42-51 and report.md:57-62.
- The Checks table cites verdict_core.json (report.md:42). The Expectation table (report.md:61-62) gives
  forecast figures (sign, size, range) taken from expectation.md, which is not in results/ and not in
  verdict.json. AGENTS.md rule 3 says every number in a write-up comes from a file in results/ and names the
  script. These sections are above the plain-words heading, so check 5 does not read them. I did not open
  expectation.md (role rule), so I cannot confirm the forecast figures; I am not sure they are copied
  correctly. The statement on report.md:4 should name these sources. This is in the orchestrator's report,
  not the analyst's write-up.

## Notes (minor)

N1. writeup.md:13-14 give estimates before the estimand, estimator, SE and alpha are stated (writeup.md:20).
AGENTS.md ("State in words the estimand, the estimator, the standard errors and alpha before you give the
number") asks for the reverse order. The contract fixes the headline sentence and "answer first" ordering of
arms, not this; I am not sure which rule wins, so it is a note.

N2. report.md:110 "estimated effects of being sent the e-mail". The estimand (report.md:8, writeup.md:20) is
the effect of being assigned. data/README.md does not say every assigned customer was sent or received the
e-mail. "Assigned to" would match the estimand. I am not sure the two differ in this dataset.

N3. writeup.md:29 and report.md:80 define the 95% interval as "the range of values the data are consistent
with". Acceptable plain words, but strictly a statement about the procedure, not about the true value.

N4. writeup.md:58-62 balance table is in alphabetical order (history, mens, newbie, recency, womens), not
design.json order, because analysis.json keys are sorted on write. report.md:16-25 uses design.json order.
Harmless; not listed in choices.md.

N5. writeup.md:88-89 "the estimate is higher than No E-Mail" compares an estimate with an arm. Meaning is clear
(conversion higher than under No E-Mail), wording is loose.

N6. src/02_load_and_check.py:38-39 (choices.md:22, item 18): if no line in the checksum file names the data
file, the single line is used regardless of name. Check 4 compares the checksum independently, so no effect
on this run.

N7. src/02_load_and_check.py:122-126: the "differences found" list is typed by hand, not derived. The
differences listed (spend unit, recency unit, segment role, mens/womens not exclusive) agree with
data/README.md and design.json as far as I can see. The comment at line 58 ("written before looking at the
observed columns") cannot be verified from the code.

N8. What the checks covered (no judgement on the verdict). verdict.json covers six comparisons (three outcomes
x two arms), none of the subgroup numbers and not subgroup_difference.csv. check_capped (verdict.json:21-49)
used a cap of 499.0 and the capped and uncapped spend estimates are equal to about 1e-13 SE, so in this run
capping changed no value that matters; the check had no bite here. writeup.md:68 and report.md:29 say the
subgroup numbers are not recomputed, which is correct.

## Choices.md review (item by item, short)

- 1, 2, 3, 8, 10, 12, 14, 22: set by the contract or the command; fine.
- 4, 5, 6, 11, 16, 17, 19, 20, 21: technical, made before results or not able to change a conclusion. Item 5
  (pairwise regressions) gives the same HC2 SE as one regression with arm dummies; check 2 agrees
  (verdict.json:51-147). Item 11: p = 0.001 for Womens E-Mail spend is a rounding of 0.00113; it does not
  cross alpha.
- 7: see F2. Should have been fixed in advance.
- 9: see F1. Should have been fixed in advance; could change a conclusion.
- 13, 15: added content (balance table without a threshold, extra limits). No numeric conclusion depends on
  them.
- Not listed: balance-table order in writeup.md (N4); calling p below alpha "significant" (writeup.md:31).

## Wording against AGENTS.md

- "estimated effect" used throughout; no "proves"; no size words found in writeup.md or the plain-words
  section of report.md (src/07_writeup.py:252-258 also guards this). "much" in report.md:118 is the
  contract's fixed sentence.
- "the data are consistent with" used (writeup.md:13-14, report.md:110).
- Causal reading tied to random assignment (writeup.md:22, report.md:110), as allowed.
- Subgroup described in words without digits in report.md:105-108, with the caution that one interval
  including zero and another excluding it does not show a difference. writeup.md:89 does not carry that
  caution for the added gap test (F1).
- Multiple-testing sentence present word for word (writeup.md:95, report.md:122).
