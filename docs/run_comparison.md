# Run comparison: three Hillstrom runs and the hand recomputation

Written 5 Dec 2026 by Claude Code (Claude Sonnet 5.5) as Orchestrator, in a build session after run 3. It compares files that already exist. No analysis was rerun.

## Result against plan §9.4

Plan §9.4 counts the plan as wrong on stability if the three runs do not agree on (1) the verdict and (2) the sign of the headline conversion effect for each e-mail arm versus No E-Mail, or if the hand recomputation does not match run 1's headline estimate to the reported precision.

| criterion | result |
|---|---|
| (1) Same verdict in the three runs | Agree: VERIFIED in all three, no failed check, no warning |
| (2) Same sign of the conversion effect, Mens E-Mail | Agree: positive in all three |
| (2) Same sign of the conversion effect, Womens E-Mail | Agree: positive in all three |
| Hand recomputation matches run 1's headline estimate | Match |

No §9.4 disagreement was found. This says nothing about criteria 1 to 3 of plan §9, which are measured on generated data.

## 1. What was compared

| | model | how it was run | files | verdict file |
|---|---|---|---|---|
| Run 1 | Claude Opus 5.5 | step by step, each step approved, before the `/analyse-test` command existed | root `results/`, `report.md`, `audit.md`, `choices.md` | `verdict.json` |
| Run 2 | Claude Opus 5.5 | `/analyse-test`, `--pauses none` | `runs/autonomous/` | `runs/autonomous/verdict.json` |
| Run 3 | Claude Sonnet 5.5 | `/analyse-test`, `--pauses none`; stopped after the analyst and continued on a second instruction from Emil (section 4) | `runs/sonnet/` | `runs/sonnet/verdict.json` |
| Hand recomputation | no agent ran it | a standard-library Python script, written by the planning chat, read and run by Emil | `docs/hand_recompute.md` | none |

The verdict files are written by `src/04_run_checks.py`. The result numbers come from each run's `results/analysis.json`, made by `src/09_analysis_hillstrom.py` (run 1), `runs/autonomous/src/06_analysis_json.py` (run 2) and `runs/sonnet/src/06_analysis_json.py` (run 3). The hand script is kept outside the repo.

The hand recomputation is an outside reference for conversion only, on all customers.

## 2. Agreement table

Each cell is: estimated effect (95% interval), two-sided p. The estimate is the arm mean minus the No E-Mail mean. Conversion and visit are in percentage points. Spend is in the outcome's own units (`design.json` gives none). Values are rounded from the three `analysis.json` files. The hand column is copied from `docs/hand_recompute.md`, which gives no p-value.

| outcome, arm | run 1 | run 2 | run 3 | hand | signs |
|---|---|---|---|---|---|
| conversion (primary), Mens E-Mail | 0.6805 (0.5000 to 0.8610), p = 1.47e-13 | 0.6805 (0.5000 to 0.8610), p = 1.47e-13 | 0.6805 (0.5000 to 0.8610), p = 1.47e-13 | 0.6805 (0.5000 to 0.8610), p not given | all positive, agree |
| conversion (primary), Womens E-Mail | 0.3111 (0.1499 to 0.4723), p = 1.56e-04 | 0.3111 (0.1499 to 0.4723), p = 1.56e-04 | 0.3111 (0.1499 to 0.4723), p = 1.56e-04 | 0.3111 (0.1499 to 0.4723), p not given | all positive, agree |
| visit, Mens E-Mail | 7.6590 (6.9953 to 8.3226), p = 2.74e-113 | 7.6590 (6.9953 to 8.3226), p = 2.74e-113 | 7.6590 (6.9953 to 8.3226), p = 2.74e-113 | not computed | all positive, agree |
| visit, Womens E-Mail | 4.5233 (3.8894 to 5.1573), p = 1.93e-44 | 4.5233 (3.8894 to 5.1573), p = 1.93e-44 | 4.5233 (3.8894 to 5.1573), p = 1.93e-44 | not computed | all positive, agree |
| spend, Mens E-Mail | 0.7698 (0.4851 to 1.0545), p = 1.16e-07 | 0.7698 (0.4851 to 1.0545), p = 1.16e-07 | 0.7698 (0.4851 to 1.0545), p = 1.16e-07 | not computed | all positive, agree |
| spend, Womens E-Mail | 0.4244 (0.1690 to 0.6799), p = 0.00113 | 0.4244 (0.1690 to 0.6799), p = 0.00113 | 0.4244 (0.1690 to 0.6799), p = 0.00113 | not computed | all positive, agree |
| verdict | VERIFIED | VERIFIED | VERIFIED | not applicable | agree |

Notes on the table.

- Plan §9.4 uses only the verdict and the two conversion signs. The visit and spend rows, the intervals and the p-values are shown in addition.
- The three `analysis.json` files were also compared value by value in this session, including the subgroup and balance blocks, the row manifest and the headline. Text values and counts are identical. Other numbers differ by less than 1e-12 in absolute terms.
- All three used 64000 rows, and all three name conversion for Mens E-Mail as the headline.
- The hand figures match run 1 at four decimals for the arm sizes, rates, differences, standard errors and interval ends (`docs/hand_recompute.md`). They also match run 1's headline as reported: 0.68 percentage points, 95% interval 0.50 to 0.86. The conversion counts could not be compared, because the results files do not store them.
- The hand script uses a slightly different standard error formula and z = 1.96. `docs/hand_recompute.md` says the difference does not show at four decimals.

## 3. Where the runs differ

### Method choices (from each `choices.md`)

The estimator (difference in means), HC2 standard errors, normal 95% interval, subgroup outcome (conversion) and the omission of the covariate-adjusted estimate are the same in all three.

| choice | run 1 | run 2 | run 3 |
|---|---|---|---|
| Headline arm (Mens E-Mail in all) | chosen by the analyst after seeing results | set by the command before the run | set by the command before the run |
| Subgroup outcome | named in the orchestrator's step 5 prompt (`docs/analysis_run_1/record.md`), listed by the analyst as a choice | set by the command prompt | set by the command prompt |
| Added test of new versus other customers | yes, at the orchestrator's request | yes, the analyst's own addition | no |
| Where that test is stored | `results/subgroup_newbie.csv` | `runs/autonomous/results/subgroup_difference.csv` | none |
| Seed (no step draws random numbers) | 20261203 | 20261205 | 20261205 |
| HC2 cross-check | closed form against statsmodels | matrix form against closed form | closed form against a matrix regression |
| Spend unit in the text | dollars | the outcome's own units | the outcome's own units |
| Code | one script | seven numbered files | seven numbered files |
| Balance in the write-up | range of standardised differences | table | maximum absolute value |

Rounding also differs. Run 1 gives visit to one decimal and relative change as a whole percent. Runs 2 and 3 give two decimals and one decimal.

### The subgroup conclusion (newbie, outcome conversion)

The within-level numbers are the same in all three runs. In percentage points: Mens E-Mail 0.62 (0.34 to 0.90) for other customers and 0.74 (0.51 to 0.97) for new customers. Womens E-Mail 0.09 (-0.15 to 0.34) for other customers and 0.53 (0.31 to 0.74) for new customers. No check recomputes them.

The answer to "does it work differently for new customers?" differs in framing.

| text | what it says |
|---|---|
| Run 1, `results/writeup.md` and `report.md` | Added test (new minus other): Mens E-Mail 0.12 (-0.24 to 0.48), p = 0.52, consistent with no difference. Womens E-Mail 0.43 (0.11 to 0.76), p = 0.008, consistent with a larger effect for new customers. "I am not sure this difference is real." |
| Run 2, `writeup.md` | Added test with the same numbers (p = 0.519 and p = 0.008). Mens E-Mail: consistent with no difference and with a gap in either direction. Womens E-Mail: the interval for the gap does not include zero and the estimate for new customers is higher. Labelled as added and unchecked. |
| Run 2, `report.md` | "It cannot say whether the e-mails work differently for new customers." The added test's numbers are not repeated. Its auditor flagged the disagreement with the write-up (F1). |
| Run 3, `writeup.md` and `report.md` | No test was added. "I am not sure." |

A shop owner reading run 1 learns of a possible difference for the women's e-mail. A reader of the run 2 or run 3 report does not.

### Audit flags

| | run 1 | run 2 | run 3 |
|---|---|---|---|
| Auditor model | Opus 5.5 | Opus 5.5 | Sonnet 5.5 |
| Flags | 6 | 3 | 6 |
| Notes | 14 | 8 | 11 |

The counts are not a quality score. The auditors read different texts, and were different sessions and in run 3 a different model.

- Subgroup outcome not fixed in advance: flagged in all three (run 1 F5, run 2 F2, run 3 F2).
- The test between subgroup levels: run 1 flags the added test (F4), run 2 flags the added test and the write-up's conclusion from it (F1), run 3 flags that none was planned (F3).
- Headline arm: flagged in run 1 (F3) and run 3 (F4). Not a flag in run 2.
- Only in run 1: the verdict text claims more than the checks covered (F1), no balance table in the report (F2), estimator and standard error type not stated (F6).
- Only in run 2: the line saying every result number comes from `results/` or `verdict.json` is too broad (F3).
- Only in run 3: "more website visits" and "more buying" misdescribe yes/no outcomes (F1), continuing past the recall stop had no `plan.md` entry when audited (F5), the plain words do not say that relative changes are not recomputed (F6).

### Wording and framing

- **Headline.** Run 1's report says the analyst chose it after seeing the results. Runs 2 and 3 use the fixed sentence "not chosen from the results" about the run's own rule, and also say elsewhere that the rule was set after earlier results had been seen.
- **What VERIFIED means.** Run 1's report said "the numbers were recomputed from the raw file and agree", which is too broad. An errata section above its plain words corrects it, and the original text is kept. Runs 2 and 3 use the contract's per-check wording.
- **Relative change.** Run 1's report gives it for conversion only. Runs 2 and 3 give it for every outcome and arm.
- **Subgroup numbers.** Run 1's report puts them in the plain words. Runs 2 and 3 put them in a table above and describe them in words.
- **Summary sentence.** Run 1: both e-mails "raising the share of customers who buy". Run 2: the same for conversion, and "the secondary outcomes point the same way". Run 3: "more buying, more website visits and more spending", which its auditor flagged.
- **Next step.** Run 1 asks for a test that "names its main question in advance" and records costs (its errata corrects the first part). Runs 2 and 3 name what was not fixed in advance.
- **Capping check.** The auditors of runs 2 (N8) and 3 (N7) note that the cap on spend appears to have changed nothing, so its pass says little. I am not sure whether the same was looked at in run 1.

## 4. Model difference and recall

The three fixed RECALL lines were introduced after run 1. Run 1's entries are therefore free text. The analyst's run 1 note is in `docs/analysis_run_1/record.md`, which is outside the main sources of this comparison.

| role | run 1 (Opus 5.5) | run 2 (Opus 5.5) | run 3 (Sonnet 5.5) |
|---|---|---|---|
| Expectation | drew on remembered published results; forecast labelled contaminated | reused run 1's file | reused run 1's file |
| Analyst | free text: remembers in general terms that published analyses exist, "including roughly which way their results went"; states no numbers | `RECALL: dataset recognised, no numbers recalled` | `RECALL: numbers recalled` |
| Auditor | free text: "some general memory of published analyses"; says it did not use it | `RECALL: dataset recognised, no numbers recalled` | `RECALL: numbers recalled` |
| Orchestrator | I am not sure; no line found in these files | no RECALL line is required of it | no RECALL line is required of it |

These are self-reports. The Opus analyst and auditor in run 2 reported no recalled numbers, and the Sonnet analyst and auditor in run 3 reported recalled numbers. The Opus expectation agent also drew on remembered results. So I am not sure that the two models differ in what they remember. They may differ in what they report, or by role and prompt. These files cannot separate that.

**Run 3 deviation** (plan.md section 15, under v1.7; M58). The analyst's recall line is a stop condition, and run 3 stopped after the analyst stage. Emil decided to continue from stage 6, before seeing any result of the run (`runs/sonnet/record.md`, "Deviation (decided by Emil)"). The auditor later reported the same line. The run is labelled "analyst reported recalled numbers" and is not blind to published results.

## 5. Limits of this comparison

- All three runs use the same Hillstrom file. They are not three experiments. With one fixed analysis specification on one file, equal numbers are what correct code should give.
- All three use the same expectation file, which is contaminated. It counts as no evidence for or against the expectation step.
- The headline rule was set after run 1's results were seen. Agreement on the headline in runs 2 and 3 follows from that rule.
- Run 3's agents saw run 2's verdict in a commit message (M60), so run 3 was not independent of that verdict.
- Run 1 was orchestrated differently: step by step, with approvals and prompts written during the run. Its analyst was asked for the added subgroup test after the main effects had been seen (`report.md`, errata section, open question F4).
- The command, the contract and the agent instructions were changed after run 1, partly because of its audit and the dry runs. Runs 2 and 3 are not repeats of the run 1 procedure.
- Run mode and model are mixed, and there are three runs, not five identical reruns (plan §9.4 and §14). A difference could not be pinned on mode or model alone.
- No run is shown to be blind to published results.
- No check recomputes the subgroup numbers, the balance table or the relative changes. That the three analysts got the same values is not a check by a verifier.
- Whether run 1's check 5 was rerun on the final text of its report is not recorded (`report.md`, errata section, open question N12). I am not sure.
- The hand recomputation covers conversion only. Its script was written by the planning chat, which is also a Claude model, then read and run by Emil. It shares no code with the repo, but it is not fully free of model help.
- Cookie Cats was not run. The tool has not been shown on a second real dataset.

## 6. Conclusion

The three runs agree on the verdict (VERIFIED) and on a positive estimated effect on conversion for both e-mails, and the hand recomputation matches run 1, so the stability criterion in plan §9.4 was not triggered. This shows that the numbers reproduce across two models and two run modes on one file with a fixed specification. It does not show that the tool leads to fewer wrong decisions, that the runs were blind or independent, or that the answer about new customers is stable, since that answer was framed differently.
