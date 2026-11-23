# Verified A/B-test agent

An AI agent that analyses an A/B test for a small online shop, and says "VERIFIED" only when independent checks pass. Built and run with Claude Code for the individual project in 20595 Business Analytics (Bocconi, autumn 2026).

Status. Work in progress. Sections marked TODO are filled as the work is done.

## Who it is for

A shop owner or small team with no data scientist and no analyst training. The student is the first user and tester.

## What it does

1. Asks up to ten short questions about the test, one at a time.
2. A fresh agent writes what it expects to find, before it sees any data. The user's own guess is written first.
3. The analyst runs the pre-declared analysis.
4. Six scripts check the result (assignment and balance, second estimator, permutation test, rows and codebook, narration, capped versus uncapped).
5. A fresh agent audits the code and write-up.
6. A report gives the verdict, the expectation versus the result, the checks, the audit flags, and a plain-words summary.

## What "VERIFIED" means

The result passed the listed checks. It does not mean the result is true. The rule is in `plan.md` and is code, not a model's opinion.

## Repo map

- `plan.md`. Question, scope, analysis spec, checks, verdict rule, what would prove me wrong.
- `AGENTS.md`, `CLAUDE.md`. Rules the agent loads.
- `data/README.md`, `data/*codebook.json`. What the data are. Raw data is not shipped.
- `docs/verifier_defaults.md`. Defaults for the checks, with sources.
- `seeded_mistakes.md`. The catalogue of mistakes injected to test the checks.
- `src/`. Download scripts now. Generator, verifiers and mutation test to come.
- `results/`. Outputs of runs.
- `mistakes.md`. Every error found, who made it, how it was caught, how it was handled.
- `reflection.md`. What went wrong, why, and what it means for relying on an agent.

## Get the data

The CSVs are not in the repo, because the licences are unclear. Run `src/01_download_hillstrom.py` and `src/02_download_cookie_cats.py`. Each checks a SHA-256 checksum. See `data/README.md`.

## How to run

TODO.

## Results

TODO. Detection rate and false-alarm rate on generated data, then the real-data runs.

## Deviations and limits

- The brief names OpenCode. This project uses Claude Code, which the professor has approved.
- Datasets are public and contain no personal data.
- Forecast contamination. Some outcome numbers were seen before the expectation step. See `mistakes.md` (M4, M8) and `reflection.md`.
- Hillstrom and Cookie Cats are well known, so a model may recall them.

## Credits

- Hillstrom, K. (2008), MineThatData e-mail analytics challenge.
- Cookie Cats mobile game A/B test, via Kaggle (licence listed as unknown).
- Sources for the check defaults are in `docs/verifier_defaults.md`.
