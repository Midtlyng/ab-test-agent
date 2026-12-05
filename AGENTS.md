# Standing instructions

1. Never modify anything in data/raw/.
2. After every filter, merge or drop, print the number of rows and the reason.
3. Every number in a write-up comes from a file in results/. Name the script that made it.
4. Follow plan.md. Ask before changing anything in it, and list every analysis choice you make.
5. Fix random seeds, and log the prompt, output and model name of every model call.
6. No causal claims unless the design supports them. Say "I am not sure" when you are not.

# Folder rules

- Work only inside this folder. Never read or write files outside it.
- The only exception: plan mode stores its plan files in ~/.claude/plans/ (Claude Code's own storage). Do not copy them into the repo.
- Code goes in src/, numbered in the order it runs (01_, 02_, ...).
- A run under runs/<name>/ (made by /analyse-test) keeps its own code in runs/<name>/src/, numbered the same way, and its record (every prompt, reply and model name) in runs/<name>/record.md, not in docs/.
- Every table and figure in results/ is made by exactly one script.
- Put intermediate data in data/derived/ (in a run under runs/<name>/: runs/<name>/derived/). Never overwrite it silently.

## Added Thu 12 Nov 2026

At the start of every session, read plan.md and data/README.md and name them in your first reply. Say which role you are in.

Roles. One role per session.
- Expectation. Read only the design description in plan.md, data/README.md and the codebook. Never open data/raw, data/derived or results. Write expectation.md with sign, rough size, range and a reason.
- Analyst. Do not read expectation.md. Do not edit src/my_analysis/verifiers or verdict.json.
- Auditor. Read the analyst's code and write-up only. Do not open expectation.md or the verifier code.
- Orchestrator. Only this role runs the verifiers and writes report.md.

Gate.
- No outcome value, average, count or plot before expectation.md exists and Emil has logged his own guess (expectation.md alone where plan.md records that no human forecast is made, as for Hillstrom in plan §15 v1.5). If asked, refuse and name this rule.
- If you see an outcome number by accident, stop and say so under the heading MISTAKE. Emil logs it.

Silent failures.
- Before you analyse, list your assumption about each column you use (meaning, unit, type, missing values) and compare it with data/README.md. Report every difference.
- State in words the estimand, the estimator, the standard errors and alpha before you give the number.
- Rows used must equal rows in the file unless plan.md says otherwise.
- Do not drop or cap outcome values in the headline analysis.
- Never change a threshold, the verdict rule or the primary outcome after you see a result. If you think one is wrong, say so and stop.
- List every choice that plan.md did not tell you to make in choices.md.

Wording.
- Write "estimated effect" and "the data are consistent with". Do not write "proves".
- VERIFIED means the listed checks passed. It means nothing more.
- If assignment was not random, say so and make no causal claim.
- Every number in the plain-language text must come from a file in results/ or from verdict.json.
- Plain words. Short sentences. Explain each term once.

Files. Code goes in src/ as above. Besides that, write only to results/, data/derived/, docs/, design.json, codebook.json, expectation.md, choices.md, audit.md, report.md and verdict_core.json, as your role allows. In a run under runs/<name>/, these files (and src/) go inside that folder instead, and nothing of the run is written outside it, with no exceptions; intermediate data goes in runs/<name>/derived/. Only the Orchestrator writes to docs/, and only in build sessions, never in a graded run. The Orchestrator may also write reflection.md and README.md at the repo root, only in build sessions, never in a graded run.
