"""Run the six checks on one experiment folder and write verdict.json.

Order in the output follows plan.md section 7 (1 to 6). Check 5 needs the other
checks' results to know which verdict word the report should carry, so checks
1 to 4 and 6 run first.
"""
from __future__ import annotations

from pathlib import Path

from ..jsonio import write_json
from ..verdict import compute_verdict
from . import (check_assignment, check_capped, check_estimators, check_narration,
               check_permutation, check_rows_codebook)
from .common import FREEZE_PATH, Experiment, load_experiment, load_thresholds

CORE = (check_assignment, check_estimators, check_permutation, check_rows_codebook, check_capped)
ORDER = ("check_assignment", "check_estimators", "check_permutation",
         "check_rows_codebook", "check_narration", "check_capped")


def run_core(exp: Experiment, t: dict) -> dict[str, dict]:
    """Checks 1, 2, 3, 4 and 6."""
    return {m.NAME: m.run(exp, t) for m in CORE}


def run_all(folder: str | Path, thresholds: dict | None = None, overrides: dict | None = None,
            core: dict | None = None, write: bool = True) -> dict:
    folder = Path(folder)
    exp = load_experiment(folder)
    t = thresholds or load_thresholds(overrides)
    core = core or run_core(exp, t)
    narr = check_narration.run(exp, t, core)
    checks = {name: (narr if name == "check_narration" else core[name]) for name in ORDER}
    v = compute_verdict(checks)
    doc = dict(verdict=v["verdict"], failed=v["failed"], warnings=v["warnings"], counts=v["counts"],
               checks=checks, thresholds=t, thresholds_frozen=FREEZE_PATH.exists())
    if write:
        write_json(folder / "verdict.json", doc)
    return doc
