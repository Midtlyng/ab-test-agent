# Verified A/B-test agent

## 1. Start here

This is an AI agent that analyses an A/B test for a small online shop that has no analyst. The verdict is computed by code from six independent checks, not decided by a model. VERIFIED means the listed checks passed. It does not mean that an estimated effect is real.

Short answer to the project question: partly. A VERIFIED number was computed correctly from the file, within what the checks cover. That the tool leads to fewer wrong decisions is not shown (reflection.md, section 5).

Built and run with Claude Code for the individual project in 20595 Business Analytics (Bocconi, autumn 2026).

Read first:
1. This README.
2. `reflection.md`. What went wrong, why, and what it means for relying on an agent.
3. `docs/run_comparison.md`. The three Hillstrom runs and the hand recomputation.
4. `mistakes.md`. Every error found, who made it, how it was caught and how it was handled.

In mistakes.md, 'planner' is the separate Claude chat used for planning, 'agent' is Claude Code, 'model' is a sub-agent inside a run, and 'me' is Emil.

The rules behind everything are in `plan.md`.

## Brief checklist

For a reviewer, human or agent, checking the repo against the course brief.

| Brief requirement | Where it is | Status |
|---|---|---|
| Analysis that fits the data and question, correct interpretation (50%) | [plan.md](plan.md) §6, [results/writeup.md](results/writeup.md), [report.md](report.md), [runs/autonomous/report.md](runs/autonomous/report.md), [runs/sonnet/report.md](runs/sonnet/report.md), [audit.md](audit.md) | Done. Three runs, all VERIFIED. The audit flags are in each audit.md. |
| Reflection: what went wrong, why, implication for relying on the agent (30%) | [reflection.md](reflection.md) | Done |
| Verification: what was checked, how, against what (20%) | [src/my_analysis/verifiers/](src/my_analysis/verifiers/), [verdict.json](verdict.json), [mutation_results/heldout_summary.md](mutation_results/heldout_summary.md), [docs/dry_runs.md](docs/dry_runs.md), [docs/run_comparison.md](docs/run_comparison.md), section 5 below | Done. One kill criterion failed on generated data (S4a, 66.7% against 75%). |
| AGENTS.md and plan.md (question, theory, result that would prove you wrong) | [AGENTS.md](AGENTS.md), [plan.md](plan.md) §1, §2, §9 | Done |
| data/README.md (columns, meaning, units) | [data/README.md](data/README.md), [data/hillstrom_codebook.json](data/hillstrom_codebook.json) | Done |
| Data report with three claims hand-checked (session 1) | [docs/hand_recompute.md](docs/hand_recompute.md) | Partly. Not as a session-1 report: the expectation gate (plan §10) kept outcome values unread until the forecast existed, though it was broken once before the forecast (M4). Three data claims (row count, arm sizes, conversion rate per arm) were checked by hand against the agent's output on 4 Dec. |
| Main analysis run twice: step by step and autonomous | Run 1, step by step: [docs/analysis_run_1/record.md](docs/analysis_run_1/record.md). Run 2, autonomous: [runs/autonomous/record.md](runs/autonomous/record.md) | Done |
| List of choices the agent made without being asked | [choices.md](choices.md), [runs/autonomous/choices.md](runs/autonomous/choices.md), [runs/sonnet/choices.md](runs/sonnet/choices.md) | Done, one list per run |
| Headline number recomputed without the agent | [docs/hand_recompute.md](docs/hand_recompute.md) | Done. It matches run 1 at four decimals. The script was written by the planning chat and run by Emil. |
| Rerun in a fresh session or another model, differences explained | [runs/sonnet/](runs/sonnet/), [docs/run_comparison.md](docs/run_comparison.md) | Done, with Sonnet 5.5. The run continued after its analyst reported recalled numbers (M58). |
| mistakes.md complete | [mistakes.md](mistakes.md) | 63 entries (M1 to M63), last added 5 Dec 2026 |
| Every number from a file in results/; seeds fixed; model name logged per call | Check 5 ([check_narration.py](src/my_analysis/verifiers/check_narration.py)); seeds in each choices.md and record; models in [docs/analysis_run_1/record.md](docs/analysis_run_1/record.md), [docs/audit_run_1/record.md](docs/audit_run_1/record.md), [docs/expectation_run/record.md](docs/expectation_run/record.md) and each `runs/<name>/record.md` | Done for the graded runs. Check 5 covers only the plain-words block of each report. Build sessions do not log each model call. |

Tool: Claude Code instead of OpenCode, approved by the professor on 12 Nov 2026 (journal entry, outside the repo).

Both datasets are public and hold no personal data; the raw files are not shipped.

## 2. How it works

**Roles.** Each role is a separate agent. They hand work over through files (`plan.md` §5).
- Expectation. Sees only the design description and writes `expectation.md`: sign, rough size and range of the effect, before any data is read.
- Analyst. Runs the analysis in `plan.md` §6: difference in means, robust (HC2) standard errors, 95% interval, alpha 0.05, a balance table and one pre-declared subgroup. Writes `results/` and `choices.md`.
- Auditor. A fresh agent that reads only the analyst's code and write-up and checks the conclusion against the plan. Writes `audit.md`. Its flags do not change the verdict.
- Orchestrator. Runs the checks, applies the verdict rule and writes `report.md`.

**Six checks** (`src/my_analysis/verifiers/`, run by `src/04_run_checks.py`). Each returns pass, fail or not applicable.
1. Assignment. Arm sizes against the intended split, and one balance test on the covariates.
2. Estimators. A second estimator (Lin regression) agrees with the difference in means, and the analyst's numbers match a recomputation from the raw file.
3. Permutation. 10,000 label shuffles give a p-value on the same side of alpha as the analyst's.
4. Rows and codebook. Every row is used, columns match the codebook, and the raw file's SHA-256 matches the stored checksum.
5. Narration. Every number in the plain-language block of the report is found in the results files, direction words match the sign, and the verdict word matches the rule.
6. Capped. For numeric outcomes, capping extreme values does not move the estimate by more than one standard error.

The thresholds were tuned on generated data, then frozen. The scripts refuse to run if the thresholds file changes (`plan.md` §7).

**Verdict rule** (`src/my_analysis/verdict.py`). VERIFIED only if every applicable check passes. Otherwise NOT VERIFIED, naming each failed check. The rule is fixed before results are seen.

**Expectation gate.** A PreToolUse hook (`src/my_analysis/expectation_gate.py`) lets the expectation agent read only the design description and write only `expectation.md`. It also blocks the analyst and the auditor from any tool call that names an `expectation.md`. Every blocked call is written to `docs/gate_test/hook_log.txt`.

## 3. How to run

**Setup.** Needs Python 3.13 and [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run python src/01_download_hillstrom.py
uv run python src/02_download_cookie_cats.py
shasum -a 256 -c data/hillstrom_email.sha256 data/cookie_cats.sha256
chmod -R a-w data/raw
```

Each download script prints MATCH or DIFFERENT against the recorded checksum. See `data/README.md`.

**Tests.**

```
uv run pytest -q
```

105 tests pass (5 Dec 2026).

More test-bed commands (generated data, checks, frozen thresholds) are in `docs/test_bed.md`.

**Analyse a test.** In Claude Code, from the repo root, with a clean `git status`:

```
/analyse-test --run autonomous --reuse-design . --reuse-expectation expectation.md --pauses none
```

This is the exact command used for run 2. Run 3 used the same with `--run sonnet`. It writes everything into `runs/<name>/`: set-up and record, analyst, core checks, report, full checks, auditor and a close check. `--pauses all` stops after every stage and waits for "go".

Not built yet: fresh intake inside the command (`--data` and `--codebook` are refused) and a fresh expectation inside the command (refused without `--reuse-expectation`). Intake exists on its own as `src/07_intake.py`.

## 4. Results

Hillstrom e-mail experiment, 64,000 customers. Primary outcome: conversion (1 if the customer bought in the following two weeks). Each estimate is the arm's conversion rate minus the No E-Mail rate, in percentage points, with its 95% interval. Source: `docs/run_comparison.md` and `docs/hand_recompute.md`.

| | model and mode | Mens E-Mail | Womens E-Mail | verdict | folder |
|---|---|---|---|---|---|
| Run 1 | Opus 5.5, step by step | 0.6805 (0.5000 to 0.8610) | 0.3111 (0.1499 to 0.4723) | VERIFIED | [root](./) (`results/`, `report.md`) |
| Run 2 | Opus 5.5, autonomous | 0.6805 (0.5000 to 0.8610) | 0.3111 (0.1499 to 0.4723) | VERIFIED | [runs/autonomous](runs/autonomous/) |
| Run 3 | Sonnet 5.5, autonomous | 0.6805 (0.5000 to 0.8610) | 0.3111 (0.1499 to 0.4723) | VERIFIED | [runs/sonnet](runs/sonnet/) |
| Hand recomputation | no agent | 0.6805 (0.5000 to 0.8610) | 0.3111 (0.1499 to 0.4723) | not applicable | [docs/hand_recompute.md](docs/hand_recompute.md) |

Hillstrom assignment was random, so these are estimated effects of the e-mails on the share of customers who bought. The three runs also agree on visit and spend. The answer about new customers (the subgroup) was framed differently in each run (`docs/run_comparison.md` §3).

## 5. Verification

**Held-out generated data** (`mutation_results/heldout_summary.md`, `plan.md` §9). Scored once, after the thresholds were frozen, on seeds and generator variants not used in tuning.
- Detection of seeded mistakes: 96.7% over the detectable set (kill line: below 75%).
- S4a, arm sizes off: 66.7%, **below the kill line**. A 52/48 split is caught in 18.4% of runs, 55/45 in 82.2% and 60/40 in 99.4%.
- False alarms: 5.2% of 400 clean experiments end NOT VERIFIED (kill line: above 10%).
- Interval misses: among 379 VERIFIED clean runs, the 95% interval misses the true effect in 6.4% of arm comparisons (kill line: above 10%).
- S1b, treatment labels swapped in the file: detected in 6.2%. This is a known limit. The checks read the same file as the analyst, so a file that is wrong from the start passes.

**Dry runs A to C** (`docs/dry_runs.md`). Three runs of `/analyse-test` on generated data with known true effects, before any graded run. Eleven of twelve intervals covered the true effect. In dry run B, Emil planted a flipped sign on the headline. Check 2 caught it, and so did the Orchestrator, on its own. The findings table in `docs/dry_runs.md` lists 15 problems in the command and contract, all fixed before the graded runs.

**Three-run agreement** (`docs/run_comparison.md`, `plan.md` §9.4). The three Hillstrom runs agree on the verdict and on the sign of the conversion effect for both arms. The hand recomputation matches run 1 at four decimals. The stability criterion was not triggered. Equal numbers on one file with one fixed specification are what correct code should give. This does not show that the tool leads to fewer wrong decisions.

Fresh clone (5 Dec 2026): cloned from GitHub into an empty folder and followed section 3 as written. uv sync, both downloads with matching checksums, and 105 tests passed.

## 6. Limits

- One real dataset. Cookie Cats was not run.
- Hillstrom is public and well known, so no run is blind to published results. The expectation forecast is contaminated and counts as no evidence for or against the expectation step (M33). The run 3 analyst and auditor reported recalled numbers, and Emil chose to continue (M58).
- The headline rule (Mens E-Mail, conversion) was set after run 1's results were seen. Agreement on the headline in runs 2 and 3 follows from that rule.
- Run 3's agents saw run 2's verdict in a commit message, so run 3 was not independent of it (M60).
- Hook gaps. A Grep over a folder that holds an `expectation.md`, or a Bash command that names it by wildcard, is not blocked. Both are forbidden by instruction only.
- No check recomputes the subgroup numbers, the balance table, the group means or the relative changes. Only the estimate and its standard error are recomputed.
- The report wording rules were fixed after the graded runs. The run 1 to 3 reports keep their original wording (M62).
- The generator and the thresholds are my own, so the held-out figures are still evidence from generated data.

## 7. Repo map

- `plan.md`. Question, scope, analysis spec, checks, verdict rule, what would prove me wrong, change log.
- `AGENTS.md`, `CLAUDE.md`. Rules every agent loads.
- `reflection.md`. The reflection.
- `mistakes.md`. Every logged mistake (M1 onwards).
- `seeded_mistakes.md`. The mistakes injected to test the checks.
- `design.json`, `codebook.json`, `expectation.md`, `choices.md`, `report.md`, `audit.md`, `verdict_core.json`, `verdict.json`, `results/`. Run 1. The project root is the Hillstrom run 1 folder.
- `runs/`. Runs 2 (`autonomous/`) and 3 (`sonnet/`), each with its own code, results, report, audit and `record.md`.
- `src/`. Numbered scripts, in run order: downloads, data generator, checks, mutation test, threshold freeze, intake, analysis, run set-up. `src/my_analysis/` holds the library, the verifiers, the verdict rule and the gate hook.
- `tests/`. Tests of the checks, generator, gate hook, freeze, intake and run set-up.
- `mutation_results/`. Loop A log and the held-out scores.
- `docs/`. Verifier defaults, test bed, analysis contract, gate tests, dry runs, hand recomputation, run comparison and the run 1 records.
- `data/`. `README.md`, codebooks and checksums. `raw/` is filled by the download scripts and is not shipped.
- `.claude/`. The `/analyse-test` command, the three sub-agent definitions and the permission settings.

## 8. Data and licence

The CSVs are not in the repo. Hillstrom states no licence, and the Cookie Cats licence is listed as unknown, so the repo ships the download scripts, the checksums and `data/README.md` instead. See section 3 to get the data. Both datasets are public and hold no personal data.

Credits: Kevin Hillstrom, MineThatData E-Mail Analytics and Data Mining Challenge (2008). Cookie Cats: Tactile Entertainment, via DataCamp and Kaggle (yufengsui/mobile-games-ab-testing). Sources for the check defaults are in `docs/verifier_defaults.md`.

Code licence: all rights reserved.

The brief names OpenCode. This project uses Claude Code instead, which the professor has approved.
