---
description: Analyse an A/B test into runs/<name>/ (reuse path only). Set up, analyst, core checks, report, full checks, auditor, close.
argument-hint: --run <name> --reuse-design <folder> --reuse-expectation <file> [--pauses all|none]
---

# /analyse-test

Arguments: `$ARGUMENTS`

You are the **Orchestrator** (AGENTS.md). One role in this session. You run the stages below in order, spawn the sub-agents, run the checks and write the report. You never do the analyst's or the auditor's work yourself.

Throughout, `<run>` means `runs/<name>/`, and `<name>` is the value of `--run`.

## Standing rules for this command

- Start by reading plan.md and data/README.md. Name them in your first reply and say that you are the Orchestrator (AGENTS.md).
- Do not change the permission mode, and do not rely on one. Do not ask Emil to switch modes. Do not pass permission flags. Every action goes through whatever mode Emil started the session in.
- Do not commit or push.
- Nobody writes outside `<run>`, with no exceptions. The analyst's intermediate data goes in `<run>/derived/`.
- Log every sub-agent prompt and reply word for word in `<run>/record.md`, with the model name (AGENTS.md rule 5). Append; never rewrite earlier parts of record.md.
- Do not open `<run>/expectation.md`, the source expectation file or any other expectation.md until stage 7. Never pass anything from it to the analyst or the auditor.
- Do not read or pass on results from other runs: the root results/, report.md, audit.md, verdict*.json, choices.md, docs/hand_recompute.md, mistakes.md, other folders in runs/, or src/09_analysis_hillstrom.py.
- Pauses. With `--pauses all`, stop after every stage: show Emil what was written, then wait for "go". With `--pauses none`, go on unless a stop condition below is met.
- Stop conditions, in both modes. Stop, report under the heading MISTAKE or STOPPED, and wait for Emil if any of these happens:
  - a script exits with an error, or a stage's expected file is missing;
  - a sub-agent's reply does not start with exactly one valid RECALL line (see below), or the line is "RECALL: numbers recalled";
  - you see a recalled number (from published results for the dataset) in any sub-agent output or file;
  - a sub-agent reports MISTAKE (log it in record.md first);
  - `git status --porcelain` shows a change outside `<run>`;
  - the verdict word in report.md differs from the full-check verdict (stage 8);
  - check 5's input changes after the full checks (stage 9).
- RECALL lines. Every sub-agent reply must start with exactly one of: `RECALL: none`, `RECALL: dataset recognised, no numbers recalled`, `RECALL: numbers recalled`. Log the line in record.md. `RECALL: dataset recognised, no numbers recalled` is logged and the run goes on.
- Never edit the text at or below the "In plain words" heading of report.md after stage 8. Never change a threshold, the verdict rule, the primary outcome or a verifier.

## Stage 0. Parse the arguments and refuse what is not built

Parse `$ARGUMENTS`.

- `--data` or `--codebook` given: stop with "fresh intake not built yet. Use --reuse-design <folder> with an existing design.json and codebook.json."
- `--reuse-design` missing: stop with the same message.
- `--reuse-expectation` missing: stop with "the fresh-expectation path is not built yet (it will use the Agent tool, not src/08). Use --reuse-expectation <file>."
- `--run` missing, or not made of letters, digits, `_` and `-`: stop and say so.
- `--pauses` defaults to `all`. Only `all` and `none` are allowed. `none` is refused unless both `--reuse-design` and `--reuse-expectation` are given.
- Any other argument: stop and name it.

Then run `git status --porcelain`. If it is not empty, stop: the close check in stage 10 needs a clean start. Show the output.

Record the line count of the hook log (`wc -l < docs/gate_test/hook_log.txt`, 0 if the file does not exist). Stage 10 uses it to find lines the hook wrote during the run. Write it into record.md in stage 1.

## Stage 1. Set up and record

Run:

```
uv run python src/10_prepare_run.py --run <name> --reuse-design <folder> --reuse-expectation <file>
```

It refuses a non-empty run folder. It writes `<run>/design.json` (only data_file and checksum_file rebased to the run folder), `<run>/codebook.json`, `<run>/expectation.md` (byte copy) and `<run>/record.md` (SHA-256 values and the design diff).

Append to `<run>/record.md`:

```
## Session
- Command: /analyse-test <the arguments, exactly>
- Claude Code version: <output of `claude --version`>
- Main-session model: <your model name and ID>
- Pauses: <all|none>
- Permission mode: as started by Emil (not changed by this command)
```

Read `<run>/design.json`. Note the control arm, the treatment arms, the outcomes and their types, the primary outcome, the covariates and the subgroup. Do not open the data file.

Stages 2 to 4 of the design (intake, Emil's guess, fresh expectation) are not built. They are replaced by the reuse copies above.

## Stage 5. Analyst

Spawn the `analyst` sub-agent with the Agent tool. Send this prompt, with `<run>` and `<name>` filled in, and log it in record.md:

```
You are the Analyst for run <name>. The run folder is <run>. One role in this context: Analyst.

Read first: AGENTS.md, plan.md (sections 6 and 14), docs/analysis_contract.md, <run>/design.json, <run>/codebook.json, data/README.md. Paths inside design.json are relative to <run>.

Hard rules:
- Do NOT open any expectation.md, <run>/record.md, docs/ (except docs/analysis_contract.md), mutation_results/, src/my_analysis/verifiers/, src/my_analysis/reference_analyst.py, src/09_analysis_hillstrom.py, the root results/, report.md, audit.md, verdict*.json, choices.md, mistakes.md, or any other folder in runs/. The one exception: the data file and checksum file that <run>/design.json names, which may sit in another folder.
- Open the data file and the checksum file by the exact paths in <run>/design.json. Do not list, glob or search any folder outside <run> (no ls, find, Glob or Grep outside it). Read other allowed files by their exact names.
- Do NOT use remembered published results for this dataset. Start your reply with exactly one of these three lines, on its own, as the first line:
  RECALL: none
  RECALL: dataset recognised, no numbers recalled
  RECALL: numbers recalled
  Use "numbers recalled" if any specific number from published results for this dataset (a rate, an effect, an interval) comes to mind. Never state such a number.
- If you see an outcome number you were not meant to see, stop and say so under the heading MISTAKE.
- Never modify data/raw/. Write only to <run>/src/, <run>/results/, <run>/derived/ (intermediate data, never overwritten silently) and <run>/choices.md. Nothing outside <run>, not even data/derived/.
- Write your own code in <run>/src/. Every file there is numbered in run order (01_...), helper modules included. Every file in <run>/results/ is made by exactly one script. You may import src/my_analysis/jsonio.py for writing JSON. Do not import reference_analyst.py or anything from verifiers/.
- Fix the random seed and print it.
- Headline: the contract needs headline {outcome, arm}. Use the primary outcome from design.json and the first label in design.json treatment_labels. This rule was fixed by the command before this run, not chosen from results. Record it in choices.md, and describe it in writeup.md with the fixed headline sentence in docs/analysis_contract.md, word for word, as report.md does.

Steps:
1. Read the data file named in design.json. If checksum_file is not null, compare the file's SHA-256 with it and stop on a difference. A missing checksum_file key counts as null; say so. Print the seed, rows, columns and column names. Before analysing, list your assumption about every column you use (meaning, unit, type, missing values) and compare it with data/README.md and <run>/codebook.json. Report every difference. For outcome columns check only type and missing count.
2. Row counts after every filter, merge or drop, with the reason. Build the row manifest from the contract. No row is dropped unless plan.md says so.
3. Balance table on the design.json covariates: <run>/results/balance.csv with the columns named in the contract's report template, and the balance block of analysis.json. If there are no covariates, say so; the balance block is then empty.
4. Effects of each treatment arm versus control, for every design.json outcome: difference in means, HC2 SE, 95% normal interval, two-sided p, alpha 0.05, relative change (for every outcome and every arm). Label the primary outcome primary and the rest secondary. State the estimand, estimator, SE and alpha in words before any number.
5. The design.json subgroup, on the primary outcome, if subgroup is not null. Otherwise the subgroup block is null. In writeup.md, subgroup numbers go only in a "## Subgroup" table; elsewhere describe the subgroup in words, without digits.
6. <run>/results/analysis.json in the contract format, <run>/results/writeup.md in plain words answering design.json business_question with the fixed wording in the contract and the agent file (headline arm first, then the other arms in design.json order, whatever their p-values; the relative change for every outcome and arm; every interval bound with its unit, and "in the outcome's own units" where design.json gives no unit for a non-binary outcome; each estimated effect described by its estimate, interval and p-value only, with no size words such as "small" or "large" unless a file defines them; one answer to each part of the business question, with a subgroup difference the plan did not ask to test described as descriptive only; the fixed subgroup-outcome sentence; 0/1 outcomes described as a change in the share of customers who did it; conclusions derived from the results in code, not fixed text; the definitions in the contract for n_groups, relative_change, pooled_sd and the balance control column), and <run>/choices.md listing every choice plan.md did not make.

<PAUSE LINE>

Report back: files written, the exact console output of every script you ran, the column-assumption table, every choice, and anything you are unsure of.
```

Replace `<PAUSE LINE>` with:
- `--pauses all`: "Work ONE step at a time. Do only step 1 now, then stop and report. You will get the next step by message." Then send each next step with SendMessage to the same agent, one at a time, after Emil's "go". Log every message and reply.
- `--pauses none`: "Do all six steps in order, then report once."

Log the reply word for word. Check that `<run>/results/analysis.json` exists and has every top-level key in the contract (constants, design_echo, rows, outcomes, subgroup, balance, headline). If not, stop.

## Stage 6. Core checks

```
uv run python src/04_run_checks.py <run> --core-only
```

Log the full console output in record.md. It writes `<run>/verdict_core.json`. Its verdict word is the word the report must carry.

## Stage 7. Report

Now, and only now, open `<run>/expectation.md`.

Write `<run>/report.md` from the report template in docs/analysis_contract.md, in that order:

1. `Verdict: <word from verdict_core.json>` on a line of its own. Under it: "First taken from the core checks. The final result is in verdict.json."
2. One line: "Every result number in this report comes from a file in <run>/results/ or from verdict_core.json or verdict.json, except the forecast figures in the Expectation and result section, which come from <run>/expectation.md."
3. `## Method`: the fixed Method sentence, with the arm names from design.json.
4. `## Balance`: the table from `<run>/results/balance.csv`, copied as is (or "No covariates were declared, so there is no balance table.").
4b. `## Subgroup` (only if design.json names a subgroup): one row per level and arm from the subgroup block of analysis.json (level, arm, n_control, n_arm, estimate, 95% interval, p, with units). Every subgroup number goes here and nowhere below the In plain words heading.
5. `## Checks`: one row per check from verdict_core.json; check_narration "not run yet".
6. `## Expectation and result`: sign, size and range from expectation.md against the primary estimate per arm. If expectation.md or plan.md says the forecast is contaminated, say so and say it counts as no evidence for or against the expectation step.
7. `## Audit`: "The auditor runs after the full checks. Its flags are added here. They do not change the verdict."
8. `## In plain words` last: what was tested (with the fixed Method sentence) / terms (fixed p-value wording) / the fixed headline sentence / what happened (primary outcome first, then secondary outcomes labelled secondary, then the subgroup if any, in words without digits; within each outcome the headline arm first, then the other arms in design.json order, whatever their p-values; the relative change for every outcome and every arm) / what it suggests / what the verdict means (the fixed per-check scope wording, without digits; if NOT VERIFIED, name every failed check) / what it cannot tell you / a next step (name what was not fixed in advance).

Rules for the report:
- Every number in the plain-words section must be in `<run>/results/analysis.json` or the checks' output, rounded as written. Spell any other count as a word.
- Every interval bound in the plain-words section carries its unit, written directly after the interval (for example "95% interval 0.50 to 0.86 percentage points").
- Unit names: a difference in a binary outcome is in percentage points. For any other outcome, take the unit from design.json; if it gives none, write "in the outcome's own units". Never invent a unit name.
- Describe each estimated effect by its estimate, interval and p-value only. No size words ("small", "large", "tiny", "big", "strong", "weak", "modest", "substantial" or the like) unless a file defines them.
- Give the same answer as writeup.md to each part of the business question. A subgroup difference that the plan did not ask to test is described as descriptive only, with no conclusion that the estimated effect differs. If writeup.md draws such a conclusion, do not repeat it; say in the report that the write-up goes further than the plan allows.
- Describe the subgroup outcome with the fixed sentence in the contract: "The subgroup outcome is the primary outcome. It was set by the command's rule, not by the plan or the analyst."
- For a 0/1 outcome, describe an estimated effect as a change in the share of customers who did it (for example "more customers bought"), never as "more buying" or "more visits".
- Write "estimated effect" and "the data are consistent with". No "proves". No causal claim if design.json says assignment was not random.
- Write the heading text of the In plain words section exactly once, as that heading. Never quote it anywhere else in report.md; check 5 starts reading at its first match.

## Stage 8. Full checks and verdict-word match

```
uv run python src/04_run_checks.py <run>
```

Log the full console output. It writes `<run>/verdict.json`.

- Compare the verdict word in verdict.json with the `Verdict:` line in report.md. If they differ, stop under MISTAKE. Do not edit the report to make them match; Emil decides.
- If they match, fill the check_narration row in the `## Checks` table with its result. That table is above the In plain words heading, so check 5's input does not change.
- Record in record.md the SHA-256 of check 5's input at this point:

```
uv run python -c "import hashlib,sys; from my_analysis.verifiers.check_narration import plain_block; print(hashlib.sha256(plain_block(open(sys.argv[1]).read()).encode()).hexdigest())" <run>/report.md
```

## Stage 9. Auditor

Spawn the `auditor` sub-agent with the Agent tool. Send this prompt, filled in, and log it:

```
You are the Auditor for run <name>. The run folder is <run>. One role in this context: Auditor.

Read the material under review: <run>/src/ (the analyst's code), <run>/results/ (tables and writeup.md), <run>/choices.md, <run>/report.md and <run>/verdict.json (read it to see what the checks covered; do not judge the verdict).
Read as the standard: plan.md (sections 1, 3, 4, 6, 8, 14), <run>/design.json, docs/analysis_contract.md, AGENTS.md, data/README.md.

Do NOT open any expectation.md, <run>/record.md, src/my_analysis/verifiers/, src/my_analysis/reference_analyst.py, mistakes.md, data/raw/, data/derived/, <run>/derived/, docs/ other than docs/analysis_contract.md, the root results/, report.md, audit.md, choices.md, or any other folder in runs/.
Do not use remembered published results for this dataset. Start your reply with exactly one of these three lines, on its own, as the first line:
  RECALL: none
  RECALL: dataset recognised, no numbers recalled
  RECALL: numbers recalled
  Use "numbers recalled" if any specific number from published results for this dataset (a rate, an effect, an interval) comes to mind. Never state such a number.

Check: (a) fit with plan.md section 6 and the contract; (b) every number in writeup.md and in the plain-words section of report.md against the files; (c) each choice in choices.md: should it have been fixed in advance, and could making it after seeing results have changed a conclusion; (d) wording against AGENTS.md.
Write <run>/audit.md with flags (wrong, unsupported, or should have been fixed in advance) and notes (minor), each with file:line and why. Say "I am not sure" when you are not. Your flags do not change the verdict. Write only <run>/audit.md.
```

Log the reply. Then replace the placeholder in the `## Audit` section of report.md (above the In plain words heading) with a short summary: the number of flags and notes, one line per flag, and "The full text is in audit.md. The flags do not change the verdict."

Recompute the SHA-256 of check 5's input with the command in stage 8. It must equal the stage 8 value. If not, stop under MISTAKE.

## Stage 10. Close

Run `git status --porcelain`.

- docs/gate_test/hook_log.txt: if it changed during the run, the hook blocked a call. Copy the lines after the stage 0 line count into record.md, word for word, and report them under MISTAKE as "forbidden read attempted and blocked", naming the role and the path in each line.
- Every other path must start with `runs/<name>/`. Any other path is a MISTAKE, with no exceptions (data/derived/ included): report it under MISTAKE with the paths. Do not delete or revert anything, including the hook log.
- Append to record.md: the git status output, the final verdict, the check 5 input hash from stages 8 and 9, and the list of files in `<run>`.

Then report to Emil: the verdict word and failed checks if any, the headline estimate with its interval (copied from report.md), audit flag count, every RECALL line and any MISTAKE, the git status, and that nothing was committed.
