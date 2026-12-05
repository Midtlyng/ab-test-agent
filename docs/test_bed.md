# Test bed: how to run it

Everything here runs on generated data with a known true effect. No real outcome value is used.

## Setup (once)

```
uv sync
```

## Commands

```
uv run pytest -q                                                   # 105 tests (5 Dec 2026)
uv run python src/03_make_data.py --seed 1 --family shop --out runs/shop_1
uv run python src/04_run_checks.py runs/shop_1 --core-only         # checks 1, 2, 3, 4, 6 (needs results/analysis.json)
uv run python src/04_run_checks.py runs/shop_1                     # all six (needs report.md); writes verdict.json
uv run python src/06_freeze_thresholds.py --show                   # frozen thresholds and their hash
```

`src/05_mutation_test.py` is the mutation test. **Do not run it with `--heldout` again.** The held-out scoring was done once
(`mutation_results/heldout_scored.json`) and a second look needs `--again` and is logged. A tuning run is allowed only on seeds below 5000,
families shop and app, and not while thresholds are frozen with `--set`.

## Layout

| path | what |
|---|---|
| `src/my_analysis/datagen.py` | generator. Families shop, app (tuning) and shop3, shop_heavy, app_small (held-out variants). Truth in closed form. |
| `src/my_analysis/reference_analyst.py` | the clean analyst and report writer the mistakes are injected into (independent of the checks) |
| `src/my_analysis/verifiers/` | the six checks, `run_all.py`, `thresholds.json` and `thresholds.sha256` (frozen) |
| `src/my_analysis/verdict.py` | the verdict rule |
| `src/my_analysis/mutations.py` | scenarios S1a to S7, pipeline, scoring |
| `intake.py`, `runprep.py`, `expectation_gate.py`, `jsonio.py` | intake, run set-up for /analyse-test, gate hook, JSON writer |
| `tests/` | known-answer and must-fail tests for each check, the generator and the freeze, the gate hook, intake and run set-up |
| `docs/analysis_contract.md` | the files and keys the checks read (the real analyst must write them) |
| `docs/loop_a_protocol.md`, `mutation_results/loop_a_log.md` | tuning protocol written first, then the log |
| `mutation_results/*_summary.md` | scored results. `final_dev` and `heldout` are the two that matter. |

## Rules in code

- Truth is written to `truth.json` and read only by the mutation scoring.
- Tuning runs refuse seeds of 5000 and above and the held-out families.
- Held-out runs refuse to start unless thresholds are frozen, and refuse a second run.
- Verifiers refuse to start if `thresholds.json` no longer matches `thresholds.sha256`.
