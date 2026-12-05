"""06_analysis_json.py - step 6a. Assembles results/analysis.json in the contract format from derived/.

Only this script writes results/analysis.json.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("common", Path(__file__).resolve().parent / "01_common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.set_seed("06_analysis_json")
design = C.load_design()
rows = C.read_derived("rows.json")
effects = C.read_derived("effects.json")
balance = C.read_derived("balance.json")
subgroup = C.read_derived("subgroup.json")

if rows["n_used"] != rows["n_file"]:
    raise SystemExit("STOP: rows used differ from rows in file")

headline = {"outcome": design["primary_outcome"], "arm": design["treatment_labels"][0]}
analysis = {
    "constants": {"ci_level": 95, "alpha": design.get("alpha", 0.05)},
    "design_echo": {
        "primary_outcome": design["primary_outcome"],
        "control_label": design["control_label"],
        "treatment_labels": design["treatment_labels"],
        "covariates": design["covariates"],
    },
    "rows": {k: rows[k] for k in ("n_file", "n_used", "n_groups", "positions_sha256")},
    "outcomes": effects,
    "subgroup": subgroup,
    "balance": balance,
    "headline": headline,
}
C.RESULTS.mkdir(parents=True, exist_ok=True)
C.jsonio.write_json(C.RESULTS / "analysis.json", analysis)
print(f"rows: n_file={rows['n_file']} n_used={rows['n_used']} n_groups={rows['n_groups']}")
print(f"headline = {headline} (rule: primary outcome in design.json, first label in treatment_labels)")
print(f"outcomes = {list(effects)}; subgroup = {None if subgroup is None else subgroup['variable']}; "
      f"balance covariates = {list(balance)}")
print("wrote results/analysis.json")
