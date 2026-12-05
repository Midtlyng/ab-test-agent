"""Step 6a: assemble results/analysis.json in the contract format."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("common", Path(__file__).with_name("01_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)


def main() -> None:
    c.start("06_analysis_json.py")
    d = c.design()
    rows = c.read_derived("rows.json")
    analysis = {
        "constants": {"ci_level": 95, "alpha": d["alpha"]},
        "design_echo": {k: d[k] for k in ("primary_outcome", "control_label", "treatment_labels", "covariates")},
        "rows": rows,
        "outcomes": c.read_derived("effects.json"),
        "subgroup": c.read_derived("subgroup.json"),
        "balance": c.read_derived("balance.json"),
        # Rule fixed by the command before the run: primary outcome, first treatment label.
        "headline": {"outcome": d["primary_outcome"], "arm": d["treatment_labels"][0]},
    }
    c.jsonio.write_json(c.RESULTS / "analysis.json", analysis)
    print(f"rows: {rows}")
    print(f"headline: {analysis['headline']}")
    print(f"outcomes: {list(analysis['outcomes'])}")
    print("wrote results/analysis.json")


if __name__ == "__main__":
    main()
