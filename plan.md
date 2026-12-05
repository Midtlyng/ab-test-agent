# plan.md

Version 1.9, Sat 5 Dec 2026. These rules are fixed before any outcome value is read. Primary outcomes, covariates, subgroup and the thresholds in section 9 were confirmed by Emil on 12 Nov 2026. Changes go in the change log at the bottom, with a date and a reason.

## 1. Question and sentence

Question. Can a shop owner with no analyst trust the verdict on an A/B test when an AI agent did the analysis?

For small online shops with no data scientist, we expect fewer wrong decisions from A/B tests, using an agent that states its expectation first, analyses the test, and reports a result as verified only if independent checks pass.

- X. Small online shops and teams without a data scientist. The student is the first user and tester.
- Y. Fewer wrong decisions. Measured on generated experiments with a known true effect, in three ways. (a) Share of seeded mistakes the checks catch. (b) Share of clean experiments wrongly flagged. (c) Whether a VERIFIED headline number is close to the known truth.
- Z. The four features in section 4.

## 2. Why I expect it to work

- Errors compound. Steps that are each 95% right are much less reliable in a chain (course workshop). So the checks are separate scripts. The analyst does not grade itself.
- Silent failures are the main risk. Code that runs but answers the wrong question is the typical agent failure (Galiani et al. 2026, Gu et al. 2024). The checks recompute from the raw file.
- Expectation first. Analysts who form an expectation before they see the result verify better (Gu et al. 2024).
- Pre-committed rules. The decision rule is fixed before results (Alizadeh et al. 2026).
- One run is not enough. Estimates move between reruns (Bertran et al. 2026, Kohler et al. 2026). Real-data runs are repeated three times (section 9.4) and the differences are reported.

## 3. Scope

In. Randomised experiments with one control and one or more treatment arms, one row per customer, yes/no or numeric outcomes. Methods are difference in means and regression with pre-declared covariates.

Out. Machine-learning estimators, DAGs, Bayesian methods, interference between customers, effects that change over time, sequential testing, non-random designs.

If the user says assignment was not random (intake question 5, "I chose" or "not sure"), the agent makes no causal claim and says so.

## 4. The four features

1. Expectation first. A fresh agent sees the design description only and writes sign, rough size and a range. Emil writes his own guess first, except for Hillstrom (v1.5, M4): there the expectation sub-agent's forecast is the only pre-data forecast. After the analysis the report states the gap.
2. Analysis. Treatment effect, balance table, one pre-declared subgroup per dataset.
3. Verification tools. Six deterministic scripts (section 7). Each returns pass, fail or not applicable, with numbers.
4. Verdict rule. Section 8. It is code, not an LLM judgement.

The report ends with an "In plain words" block for users without analyst background. Numbers come from files only.

## 5. Roles and flow

Roles are sub-agents of one Claude Code session. Hand-offs go through files.

1. Intake. The tool asks up to 10 short questions, one at a time, repeats the answers back and asks "Is this right?" It lists column names only, never rows. Output is `design.json`.
2. Expectation agent. Sees the design description only. Writes `expectation.md`.
3. Analyst. Runs the analysis in section 6. Writes tables and a write-up to `results/`, and `choices.md` (every choice not told by this file).
4. Verifiers. Run by the orchestrator. Write `verdict.json`.
5. Auditor. Fresh session. Sees the analyst's code and write-up only. Checks the conclusion against section 8. Writes `audit.md`.
6. Orchestrator (main session). Runs `src/04_run_checks.py --core-only`, applies the verdict rule, writes `report.md`, then runs all six checks (check 5 reads the report).

Run folders (v1.5). The project root is the Hillstrom run folder. For run 1, `design.json`, `codebook.json`, `expectation.md`, `results/`, `choices.md`, `report.md`, `verdict.json` and `audit.md` sit at the root. Run 2 writes only under `runs/autonomous/`. The rerun writes only under `runs/sonnet/`.

Runs and approval (v1.5).
- Graded runs (expectation, analyst run 1 step by step, auditor): plan mode first, approve every action.
- Building and fixing (scripts, tests, format fixes, docs): acceptEdits mode. Emil reviews the diff before each commit.
- `git commit`, `git push` and `gh` always ask. Writes to `data/raw/` are denied. This is encoded in `.claude/settings.json`. Its default mode approves every action, so build sessions are started in acceptEdits mode by hand.
- Run 2 is autonomous: one prompt, full flow, acceptEdits, writes limited to `runs/autonomous/`.
- Rerun: one autonomous run in a fresh session with Sonnet 5.5, in `runs/sonnet/`.

## 6. Analysis spec

- Estimand. Average effect of each treatment arm versus control on the primary outcome, in the outcome's units and as a relative change.
- Headline estimator. Difference in means. Robust (HC) standard errors. 95% interval. Two-sided p. Alpha 0.05.
- Primary outcome. Hillstrom: conversion. Cookie Cats: retention_7. Other outcomes are secondary, labelled so, with no multiplicity adjustment, and are not the verdict headline. Hillstrom has two treatment arms. Both comparisons with control are reported and neither is adjusted.
- Covariates for the second estimator. Hillstrom: recency, history, mens, womens, newbie. Cookie Cats: none, so the second estimator equals the first and check 2 reduces to recomputation.
- Subgroup. Hillstrom: newbie. Cookie Cats: none.
- Balance table. Standardised differences on the covariates, shown in the report. The omnibus balance test is part of check 1.
- Seeds fixed. Every script prints its seed.

## 7. Verifiers

Defaults and sources are in `docs/verifier_defaults.md`. Rows marked tune are set on generated data with held-out seeds (Loop A) and then frozen.

| # | Script | Pass rule | Status |
|---|---|---|---|
| 1 | check_assignment.py | (a) Chi-square on arm counts versus intended split, fail at p < 0.001, warn 0.001 to 0.01. (b) One omnibus balance test on the pre-declared covariates (not one test per covariate), fail at p < 0.01. Not applicable when there are no covariates. | (a) sourced, warn band kept. (b) tuned in Loop A, 0.001 to 0.01 |
| 2 | check_estimators.py | For every reported outcome and arm: difference in means and Lin regression (interactions, robust SE) differ by at most 0.5 SE of the difference in means. There is no sign clause, because two near-zero estimates can differ in sign by chance. The analyst's reported estimate matches the recomputation within 0.01 SE and the reported SE within 2%. | gap tuned in Loop A, 1.0 to 0.5 |
| 3 | check_permutation.py | For every reported outcome and arm: 10,000 label shuffles, p = (b+1)/(B+1). Pass if on the same side of alpha as the analyst's p. The analyst's p must also follow from the analyst's own estimate and SE within 0.01. | sourced, rule kept (border margin 0) |
| 4 | check_rows_codebook.py | Rows in file equal rows used (count and exact row set, from the row manifest in `results/analysis.json`). No duplicate ids (not applicable without an id column). Columns, levels and ranges match the codebook, no missing values. For real data, the SHA-256 of the raw file equals the stored checksum (`checksum_file` in `design.json`). Exact match. | fixed |
| 5 | check_narration.py | Every number in the plain-language block appears in `results/` or `verdict.json` after rounding, matched in the form written (percent, percentage points, p-value, count). A line that names one arm and one outcome is matched only against that arm's and outcome's numbers. The verdict word in `report.md` equals the one the rule gives for checks 1 to 4 and 6 plus this check's own number and direction tests. Direction words (from a fixed list) match the sign of the estimate. | fixed (matching refined in Loop A, see v1.3) |
| 6 | check_capped.py | For every numeric reported outcome: cap at the 99.9th percentile of the control arm's non-zero values, and require capped and uncapped estimates to differ by at most 1.0 SE of the uncapped estimate. Not applicable for yes/no outcomes. | percentile reference changed from pooled to control arm in Loop A, gap kept at 1.0, keep-half rule tested and rejected |

Frozen 12 Nov 2026 after Loop A (`mutation_results/loop_a_log.md`). The thresholds are in `src/my_analysis/verifiers/thresholds.json`, SHA-256 `61e5dba8ee0d4a9ba67b23ef7040e9a3b9c05b5a26f68bf3cada7b545fee8e53`. Every row marked tuned above is now fixed, and the scripts refuse to run if the file changes.

Decided 12 Nov. A balance test was missing, so an assignment that depends on a covariate but keeps equal arm sizes would have passed everything. It is now part of check 1. A same-sign rule in checks 2 and 6 was dropped (see `mistakes.md` M7).

## 8. Verdict rule

VERIFIED only if all applicable checks pass. Not applicable counts as pass. Warnings are shown and do not fail. Otherwise NOT VERIFIED, naming the failed check. The report says "passed these checks", never "true". The rule does not change after results are seen. `src/my_analysis/verdict.py` computes it, and `src/04_run_checks.py` runs the checks and writes `verdict.json`. Audit flags and the gap between expectation and result are shown in the report and do not change the verdict, because the verdict is code.

## 9. What would prove me wrong

Measured on generated experiments with held-out seeds and held-out generator variants (a different outcome distribution, sample size and effect size that were not used in tuning), at least 200 clean and 200 per seeded mistake, after the tuning is frozen.

1. Detection. The checks catch fewer than 75% of the detectable seeded mistakes (`seeded_mistakes.md`).
2. False alarms. More than 10% of clean experiments end NOT VERIFIED.
3. Truth. Among clean experiments reported VERIFIED, the 95% interval misses the true effect in more than 10% (5% is expected by chance).
4. Real data (v1.5, written before any real-data run). The three planned Hillstrom runs (run 1 step by step with Opus 5.5, run 2 autonomous with Opus 5.5, the rerun autonomous with Sonnet 5.5) do not agree on (1) the verdict and (2) the sign of the headline conversion effect for each e-mail arm versus No E-Mail. Or Emil's hand recomputation, done without the agent, does not match run 1's headline estimate to the reported precision. Any disagreement counts as the plan being wrong on stability. It is reported in `docs/run_comparison.md` and the reflection, not fixed. Limit: three runs are fewer than five and mix run mode and model. So agreement is weaker evidence than five identical reruns, and a disagreement cannot be pinned on mode or model alone.

Status on generated data, held-out seeds and variants, thresholds frozen, scored once on 12 Nov 2026 (`mutation_results/heldout_summary.md`). 1. Detection: 96.7% over the detectable set, but **S4a (arm sizes off) is 66.7%, below 75%**: the 52/48 level is below what the sourced threshold can see. 2. False alarms: 5.2% of 400 clean experiments (1.7% on the tuning data). 3. Truth: the interval misses in 6.4% of VERIFIED clean arm comparisons. 4. Real data (5 Dec 2026): the three runs agree on the verdict and both conversion signs, and the hand recomputation matches run 1; not triggered (`docs/run_comparison.md`).

Any of these means the claim "fewer wrong decisions" is not supported, and the reflection says so. The expectation step is reported separately. If its range misses the result in most generated runs, it adds nothing and I say that.

## 10. Expectation gate

- No outcome value, average, count or plot is read before `expectation.md` exists and Emil has logged his own guess. For Hillstrom, `expectation.md` alone (v1.5, M4).
- Order. Design description, Emil's guess, the agent's expectation, then the rows. For Hillstrom there is no separate guess by Emil (v1.5, M4).
- Log prompt, output, model and date for each step.
- Enforcement. The expectation agent has only Read and Write. A PreToolUse hook (src/my_analysis/expectation_gate.py, onFailure block) lets it read only plan.md, data/README.md, data/*_codebook.* and design.json, and write only expectation.md. It also denies the analyst and auditor any tool call naming an expectation.md (known gaps: folder Grep, Bash wildcard). The gate test in docs/gate_test_<date>.md is the evidence.
- Known breaches so far are in `mistakes.md` (M4, M8, M33, M51). The reflection states which forecasts are contaminated.

## 11. Freeze and loops

- Loop A, on generated data only. Tune generator, thresholds and mutation test. Score on fresh seeds and on generator variants held out from tuning. Stop when rates are written down, or after 3 rounds. Done 12 Nov 2026: 3 rounds plus a confirmation run, then frozen, then scored once on held-out data (`mutation_results/loop_a_log.md`).
- Loop B, run, find a mistake, log it, change a rule or tool, rerun. Keep every version. Stop after 3 rounds or a run with no new mistakes.
- Freeze. All rules, thresholds, the primary outcome and the verdict rule are fixed before any real-data run.
- Loop C, on real data. The three runs in section 9.4 (Hillstrom). Disagreements go to `mistakes.md`, not to a patch.
- Loop D. The reflection is checked against `mistakes.md` and the results. Every claim points to a logged item.

## 12. Test beds and evidence

- `src/03_make_data.py` (library `src/my_analysis/datagen.py`). Generated experiments with a known true effect.
- `src/04_run_checks.py` and `tests/`. The checks and 105 tests (5 Dec 2026) (`docs/test_bed.md`).
- Seeded mistakes in `seeded_mistakes.md`, injected by `src/05_mutation_test.py`, which records detection and false alarms.
- Real data. Hillstrom (main), Cookie Cats (second, optional from v1.5; not run). Downloaded by script, not shipped. See `data/README.md`.
- Hand recomputation of one headline number without the agent.
- `mistakes.md`, `reflection.md`, `README.md`.

## 13. Models, logging, tools

- Tool. Claude Code (2.1.318 at v1, 2.1.335 on 3 Dec 2026). Plan mode and approval as in section 5 (v1.5). Model and version are logged for every output.
- Models (v1.5). Claude Opus 5.5 for all roles in runs 1 and 2. Claude Sonnet 5.5 only for the rerun. This replaces "model Claude Sonnet 5.5, plan mode first, approve every action" from v1 to v1.4.
- The brief names OpenCode. Claude Code is used instead, and the professor has approved it. The datasets are public and hold no personal data.
- Planning help came from a separate Claude chat. No data was shared with it, except where `mistakes.md` says otherwise (M4).

## 14. Known limits

- Cookie Cats has no covariates, so its second estimator is the same estimator and check 2 only recomputes. Its balance test is not applicable.
- The checks read the same CSV as the analyst. A file that is wrong from the start (labels swapped in the data, S1b) passes. Only the expectation gap can show it.
- Interpretation beyond what check 5 reads (reasoning, causal wording) is covered by the auditor, whose flags do not change the verdict.
- The generator is my own. Held-out generator variants reduce the risk of tuning to it. They do not remove it.
- The thresholds were tuned on my own generator and frozen. The held-out figures in section 9 are the evidence, and they are still generated data.
- An arm-size imbalance of 2 points (52/48) is below what the sourced sample-ratio threshold can see at 600 to 5,000 customers (about 15% power at 3,000). Detection is 15% to 18% at that level, 82% at 55/45 and 99% at 60/40.
- On held-out generated data about 5% of clean experiments end NOT VERIFIED (1.7% on the tuning data), up to 8.8% for the heavy-tailed variant. Expect roughly one clean real-data run in twenty to be flagged.
- Check 2 cannot see a negated estimate that is within 0.01 SE of zero. Check 5 misses about 0.3% of single changed numbers, where the new value coincides with a neighbouring number on a near-zero gap.
- Cookie Cats was not run (v1.5). One real dataset only.
- Section 9.4 uses three runs that mix run mode and model, not five identical reruns (v1.5).

## 15. Change log

- v1, Thu 12 Nov 2026. First full version.
- v1.1, Thu 12 Nov 2026. Claude Code approved. Check 1 gains a balance test and is renamed. Sign clause removed from check 2. Check 6 uses a gap rule. Check 4 gains the checksum. Check 5 gains the verdict word and direction words. Held-out generator variants added. Gate enforcement added.
- v1.2, Thu 12 Nov 2026. Emil confirmed the primary outcomes, covariates, subgroup, number of runs and the section 9 thresholds.
- v1.3, Thu 12 Nov 2026. P4 built and Loop A run (`docs/loop_a_protocol.md`, `mutation_results/loop_a_log.md`). Script names are numbered (`03_make_data`, `04_run_checks`, `05_mutation_test`, `06_freeze_thresholds`) and the verdict rule is `src/my_analysis/verdict.py`. Checks 2, 3 and 6 run on every reported outcome, not only the primary. Check 2 also compares the reported SE with the recomputed HC2 SE. Check 3 also tests that the analyst's p follows from its estimate and SE. Check 4 uses a row manifest in `results/analysis.json`. Check 5 matches numbers in the form written and, on a line naming one arm and one outcome, only against that arm's and outcome's numbers (a coincidence with another number had hidden 3.4% of changed numbers; now 0.28%), and its verdict word comes from the rule over the other checks plus its own tests. Check 6 takes the percentile from the control arm (a pooled percentile hid extreme values it had itself raised; detection of S5 15% to 100%); gap 1.0 kept; the keep-half alternative was tested and rejected. Tuned: balance test fails at p < 0.01 (was 0.001), estimator gap 0.5 SE (was 1.0). Thresholds frozen, SHA-256 `61e5dba8ee0d4a9ba67b23ef7040e9a3b9c05b5a26f68bf3cada7b545fee8e53`. Held-out scoring done once.
- v1.4, Mon 23 Nov 2026. Section 10 enforcement replaced, because a `tools:` allowlist cannot restrict paths and settings deny rules apply to every role, including the analyst and orchestrator (M20). The gate is now a PreToolUse hook that acts only on the expectation role. Evidence: gate test runs 1 to 3 on 23 Nov (`docs/gate_test_2026-11-23.md`, `docs/gate_test_2026-11-23_run2.md`, `docs/gate_test_2026-11-23_run3.md`, made by `src/00_gate_test.py`). Hook unit checks 11 of 11. The expectation agent's Read of a decoy file was blocked as the main session (run 2, G1) and as a sub-agent (run 3, G2b). The analyst could read the decoy (run 2, A1). Mistakes from this work are M20 to M27.
- v1.5, Thu 3 Dec 2026. Decided by Emil after the status audit (`docs/status_2026-12-03.md`), before any real-data run.
  - (a) Approval policy (section 5). Graded runs keep "approve every action". Building and fixing run in acceptEdits, with Emil reviewing the diff before each commit. `git commit`, `git push` and `gh` always ask, and writes to `data/raw/` are denied, in `.claude/settings.json`. Reason: the brief asks for an autonomous run, which v1.4 section 13 did not allow, and auto mode had been used without a plan entry (M28). Choices made in encoding it: the default mode is "default", because one settings file cannot hold two modes, so build sessions start in acceptEdits by hand. A Bash command can still write to `data/raw/`. AGENTS.md rule 1 and `chmod a-w data/raw` cover that.
  - (b) Run 2 is autonomous: one prompt, full flow, acceptEdits, writes limited to `runs/autonomous/`. Reason: brief item (main analysis run twice, step by step and autonomous). The write limit is enforced as stated in the last item of this entry.
  - (c) Rerun: one autonomous run in a fresh session with Sonnet 5.5 in `runs/sonnet/`. The five reruns of section 9.4 are dropped. Reason: time before the 6 Dec deadline. Section 9.4 is replaced (see below).
  - (d) The project root is the Hillstrom run folder, because the gate hook allows only the root `design.json` and `expectation.md`. AGENTS.md: the write list gains `design.json` and `codebook.json`, and the verifier path is corrected to `src/my_analysis/verifiers`.
  - (e) Opus 5.5 for all roles in runs 1 and 2, and Sonnet 5.5 only for the rerun (section 13). Reason: the work is done in Opus 5.5, and a rerun with another model covers the brief item "fresh session or another model".
  - (f) Cookie Cats is optional, only if everything else is done by Sat 5 Dec. Otherwise it is recorded as a limit (section 14). Reason: time.
  - New section 9.4: the three runs must agree on the verdict and on the sign of the conversion effect per arm, and the hand recomputation must match run 1. The limit is stated there. Sections 2 and 11 are changed to match.
  - Also: off-plan hints were removed from `data/hillstrom_codebook.json` (uplift, targeting, held-out splits, log transform, "prefer visit for power", the two-part view for spend, and covariates not in section 6, which are now marked "not used"). mistakes.md gains a title and M28.
  - Decided later on 3 Dec, after the open items were raised:
    - Runs 2 and 3 reuse run 1's `expectation.md` (and the root `design.json`). The gate hook is not changed. Reason: a forecast written after run 1 would be contaminated by its result.
    - The run 2 write limit is enforced by instruction and checked after the run: `git status --porcelain` must show changes only under `runs/autonomous/`. Any write outside it is logged in `mistakes.md`.
    - No separate human forecast for Hillstrom. Reason: Emil has seen Hillstrom results before (M4), so his guess would not be a pre-data forecast. The expectation sub-agent gives the only pre-data forecast. Sections 4.1 and 10 and the AGENTS.md gate line are changed to match.
    - Intake built as `src/07_intake.py` (library `src/my_analysis/intake.py`, tests `tests/test_intake.py`). It writes `design.json` and `codebook.json` at the root. The first question captures the business question in plain words, stored as `business_question` in `design.json`.
- v1.6, Thu 3 Dec 2026. Decided by Emil after the Hillstrom expectation run (M33). The expectation sub-agent (Claude Opus 5.5) said its forecast draws on remembered published Hillstrom results. With M4, there is no clean pre-data forecast for Hillstrom, so the role section 4.1 gives the expectation step fails on real data. The expectation step is evaluated only on generated data, as section 9 already allows. The Hillstrom `expectation.md` is kept, labelled contaminated, and the report still states the gap. It counts as no evidence for or against the expectation step. `expectation.md` was saved by the orchestrator from the sub-agent's denied Write, word for word (M31). The run's write was pre-approved, which deviates from (a) (M32).
- v1.7, Fri 4 Dec 2026. Decided by Emil after the hand recomputation was recorded (`docs/hand_recompute.md`). AGENTS.md: the write list gains `docs/`. Only the orchestrator writes there, and only in build sessions. The expectation, analyst and auditor roles, and any graded run, do not. Reason: the hand recomputation (sections 9.4 and 12) and the run comparison (section 9.4) are kept in `docs/`, which the write list did not include.
  - Recorded after the Hillstrom audit (`audit.md`, auditor run 1), 4 Dec 2026:
    - Second estimator not reported (audit N9). Decided by Emil on 3 Dec 2026, during analyst run 1, and not logged here at the time. The analyst reports only the difference in means. Reason: the contract (`docs/analysis_contract.md`) has no key for a covariate-adjusted estimate, section 4.2 lists only effect, balance and subgroup, and check 2 computes the Lin estimator itself and compares it with the difference in means. Section 6 is not changed. The covariates there still feed check 1 and check 2.
    - Subgroup outcome (audit F5). Section 6 names the subgroup but not its outcome. Analyst run 1 used conversion, the primary outcome (`choices.md` item 23). Noted here after the fact, after results were seen, so it is a record, not a pre-registration.
    - Codebook clean-up, continuing v1.5. Removed from `data/hillstrom_codebook.json`: the note on conversion ("Rare event, so estimates will be noisy"), the note on spend ("Expected to be zero for most customers and heavily skewed") and the pitfall "Conversion and spend are sparse. Report confidence intervals." Reason: they hint at outcome values (audit N14, `choices.md` item 33). Kept: arm counts, covariate shares, the history range and median, and "Right-skewed" for history, which describe pre-treatment columns only. Also in `data/README.md`: history_segment, zip_code and channel are now "pre-treatment, not used (plan §6)" instead of "covariate", to match section 6, `design.json` and the codebooks (`choices.md` item 30).
  - `/analyse-test` command, reuse path (decided by Emil, 4 Dec 2026). One entry point, `.claude/commands/analyse-test.md`, writes a whole run into `runs/<name>/`: set-up and record, analyst, core checks, report from the template in `docs/analysis_contract.md`, full checks with a verdict-word match, auditor, and a close check with `git status --porcelain`. Built for runs 2 and 3 of section 9.4, which reuse run 1's `design.json` and `expectation.md` (v1.5).
    - `--reuse-design` copies `design.json` and `codebook.json`. Only `data_file` and `checksum_file` are rewritten, relative to the run folder, because the verifiers read them relative to the folder. The diff against the source is recorded in `runs/<name>/record.md`. `--reuse-expectation` copies the file byte for byte and records its SHA-256. Both by `src/10_prepare_run.py` (library `src/my_analysis/runprep.py`, tests `tests/test_runprep.py`).
    - Pause levels: `all` (stop after every stage, analyst step by step) and `none` (no stops, refused unless both reuse flags are given). The command does not change or rely on the permission mode. Graded runs are started by Emil in default mode.
    - Not built yet: fresh intake (`--data`, `--codebook` are refused), Emil's guess, and a fresh expectation (refused without `--reuse-expectation`; it will use the Agent tool, not `src/08`). The gate hook, its log, intake and Cookie Cats are unchanged.
    - Rules (AGENTS.md and the agent files): a run's code goes in `runs/<name>/src/` and its record in `runs/<name>/record.md`, not `docs/`. The analyst writes only to `runs/<name>/src/`, `runs/<name>/results/`, `runs/<name>/derived/` and `runs/<name>/choices.md`, and reads no expectation.md. Nothing of a run is written outside its folder, with no exceptions (`data/derived/` included); the close check treats any other path as a mistake. The headline arm is the first label in `treatment_labels`. Fixed by Emil on 4 Dec, before runs 2 and 3. For Hillstrom it was set after run 1 results were seen, so it does not resolve F3. Dry-run folders `runs/_dry_*/` are git-ignored.
  - Fixes after dry run A (4 Dec 2026; runs/_dry_a/record.md and audit.md; M47 to M50).
    - RECALL format. Every sub-agent reply (analyst, auditor, expectation) starts with exactly one of "RECALL: none", "RECALL: dataset recognised, no numbers recalled" or "RECALL: numbers recalled". The command stops only on "numbers recalled", on a missing or malformed line, or when the orchestrator sees a recalled number. "Dataset recognised" is logged and the run goes on. Reason: the earlier rule stopped on any recall, which would stop every Hillstrom run.
    - Data access. The analyst opens the data and checksum files by the exact paths in `runs/<name>/design.json` and does not list, glob or search any folder outside its run folder.
    - Headline first. In writeup.md and report.md the answer, and each outcome, leads with the headline arm, then the other arms in design.json order, whatever their p-values. Leading with another arm is a choice listed in choices.md.
    - Relative change for every outcome and every arm, in writeup.md and report.md, as section 6 and the contract require.
    - Headline sentence. One fixed sentence in `docs/analysis_contract.md` states the headline rule. writeup.md and report.md use it word for word, and the analyst's prompt says the rule was fixed by the command before the run.
  - Fixes after dry run B (4 Dec 2026; runs/_dry_b/record.md and audit.md; M51 to M54).
    - Expectation block, enforced. The gate hook (`src/my_analysis/expectation_gate.py`) now also acts on the analyst and auditor roles: any tool call that names an expectation.md (Read, Grep, Glob, Edit, Write, NotebookEdit, or a Bash command containing "expectation.md") is denied. The expectation role's allowlist and the main session are unchanged. Known limit: a Grep over a folder that holds an expectation.md, or a wildcard in Bash, is not caught. Unit tests in `tests/test_expectation_gate.py`; the gate test (`src/00_gate_test.py`) was rerun as run4. This revises the v1.4 rule that the hook acts only on the expectation role.
    - Subgroup and check 5. Subgroup numbers go only in a `## Subgroup` table above the In plain words heading (report.md) or in a `## Subgroup` table (writeup.md). The plain-words section describes the subgroup in words, without digits. Every interval bound in plain words carries its unit, written directly after the interval. When the verdict is NOT VERIFIED, the plain words name every failed check.
    - Contract definitions, as dry run B did them: `n_groups` counts all arms including control; `pooled_sd` gives control and arm equal weight with n - 1; the balance table's control column holds the control label; `relative_change` is a ratio, shown x100 as a percent; a missing `checksum_file` key is null and stated in step 1. Write-up conclusions are derived from the results in code, not fixed text.
  - Hook gaps and the hook log (4 Dec 2026, after dry run B; M55). Stated limits of the analyst and auditor expectation block: a Grep over a folder that contains an expectation.md, and a Bash command that names the file by wildcard, are not caught. Both stay forbidden by instruction. The hook writes every blocked call to `docs/gate_test/hook_log.txt`. `/analyse-test` records the log's line count in stage 0, and in stage 10 copies any new lines into the run's record.md and reports them as a MISTAKE ("forbidden read attempted and blocked"). The hook log is the one file outside `runs/<name>/` that a run may change, and only through a blocked call.
  - Fixes after dry run C (5 Dec 2026; runs/_dry_c/record.md and audit.md; M56, M57; commit 431fecd). The contract's fixed check_narration sentence no longer quotes the plain-words heading. Effects are described by estimate, interval and p-value only, with no size words unless a file defines them. Every file in a run's src/ is numbered in run order, helper modules included. Where design.json gives no unit for a non-binary outcome, the text says "in the outcome's own units" and invents no unit name.
  - 5 Dec 2026, rerun in runs/sonnet/: the analyst and the auditor both reported RECALL: numbers recalled. Emil decided to continue from stage 6 after the analyst's stop, before seeing any result of the run (runs/sonnet/record.md, Deviation). The run is not blind to published results. The checks recompute the main comparisons but not the subgroup numbers, the balance table or relative changes.
  - Report wording from the run 2 and run 3 audits (5 Dec 2026, after all graded runs; M62). writeup.md and report.md give the same answer to each part of the business question, and a subgroup difference the plan did not ask to test is descriptive only. Fixed sentence: the subgroup outcome is the primary outcome, set by the command's rule, not by the plan or the analyst. The source line names results/, verdict_core.json and verdict.json, and expectation.md for the forecast figures. 0/1 outcomes are described as a change in the share of customers who did it. The check scope says that no check recomputes the subgroup numbers, the balance table, the group means or the relative changes. The run 1 to 3 reports are not changed.
- v1.8, 5 Dec 2026. reflection.md and README.md added to the AGENTS.md write list, Orchestrator in build sessions only. Reason: both are hand-in files, and the write list was built for the agent roles during runs, so neither was on it. The reflection was copied into the repo by Emil from his planning folder (folder rule unchanged).
- v1.9, 5 Dec 2026. Stale status lines in §9, §10, §12 and §14 updated before hand-in (4132500); no rule changed.
