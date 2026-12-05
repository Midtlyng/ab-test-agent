"""Steps 1 and 2: checksum, column assumptions against the data, row manifest."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("common", Path(__file__).with_name("01_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)

import numpy as np
import pandas as pd

# Assumptions, written down before the data are read. (meaning, unit, type, missing values)
ASSUMPTIONS = {
    "segment": ("randomly assigned e-mail group", "none", "category, three levels", "none"),
    "recency": ("months since last purchase", "months", "integer 1 to 12", "none"),
    "history": ("spend in the previous year", "USD", "number, 29.99 to 3345.93 (codebook)", "none"),
    "mens": ("bought men's merchandise in the previous year", "none", "0/1", "none"),
    "womens": ("bought women's merchandise in the previous year", "none", "0/1", "none"),
    "newbie": ("new customer in the previous 12 months", "none", "0/1", "none"),
    "conversion": ("bought in the following two weeks", "none", "0/1", "none"),
    "visit": ("visited the website in the following two weeks", "none", "0/1", "none"),
    "spend": ("dollars spent in the following two weeks", "none given in design.json (codebook: USD)", "number", "none"),
}


def main() -> None:
    c.start("02_load_check.py")
    d, cb = c.design(), c.codebook()
    outcomes = [o["name"] for o in d["outcomes"]]
    used = [d["group_col"], *d["covariates"], *outcomes]
    if d.get("subgroup") and d["subgroup"] not in used:
        used.append(d["subgroup"])

    print("\nAssumptions per used column (stated before reading the data):")
    for col in used:
        m, u, t, na = ASSUMPTIONS[col]
        print(f"  {col}: meaning={m}; unit={u}; type={t}; missing={na}")
    print()

    df = c.load_data(d)
    print(f"column names: {', '.join(df.columns)}")
    absent = [col for col in used if col not in df.columns]
    extra_cb = sorted(set(cb["columns"]) - set(df.columns))
    extra_data = sorted(set(df.columns) - set(cb["columns"]))
    print(f"used columns absent from data: {absent}")
    print(f"codebook columns absent from data: {extra_cb}; data columns absent from codebook: {extra_data}")
    print(f"rows: {len(df)} (data/README.md says 64000); columns: {df.shape[1]} (README says 12)")
    print(f"id_col: {d.get('id_col')} (duplicate ids not testable when null)")

    print("\nObserved, used columns:")
    problems = []
    for col in used:
        s = df[col]
        spec = cb["columns"][col]
        line = f"  {col}: dtype={s.dtype}; missing={int(s.isna().sum())}"
        if s.isna().any():
            problems.append(f"{col} has missing values")
        if col in outcomes:
            # Outcome columns: type and missing count only.
            if not pd.api.types.is_numeric_dtype(s):
                problems.append(f"{col} is not numeric")
        elif "levels" in spec:
            seen = sorted(s.dropna().unique().tolist())
            line += f"; levels seen={seen}; codebook levels={spec['levels']}"
            if set(seen) != set(spec["levels"]):
                problems.append(f"{col} levels differ from codebook")
        else:
            lo, hi = s.min(), s.max()
            line += f"; min={lo}; max={hi}; codebook min={spec.get('min')}; max={spec.get('max')}"
            if lo < spec.get("min", -np.inf) or hi > spec.get("max", np.inf):
                problems.append(f"{col} outside codebook range")
            if lo != spec.get("min", lo) or hi != spec.get("max", hi):
                problems.append(f"{col} observed range is not equal to codebook range")
            if spec.get("type") == "integer" and not (s == s.round()).all():
                problems.append(f"{col} has non-integer values")
        print(line)

    print("\nArm counts:")
    arms = [d["control_label"], *d["treatment_labels"]]
    counts = df[d["group_col"]].value_counts(dropna=False)
    for a in arms:
        print(f"  {a}: {int(counts.get(a, 0))} (intended share {d['intended_split'][a]:.4f}, "
              f"observed {counts.get(a, 0) / len(df):.4f})")
    unknown = sorted(set(counts.index) - set(arms), key=str)
    if unknown:
        problems.append(f"unknown arm labels: {unknown}")

    print(f"\nData checks against codebook: {problems if problems else 'no differences found'}")
    if absent or problems:
        raise SystemExit("STOP: differences between data and codebook need a decision")

    positions = np.arange(len(df))
    manifest = {
        "n_file": int(len(df)),
        "n_used": int(len(positions)),
        "n_groups": int(df[d["group_col"]].nunique()),
        "positions_sha256": c.jsonio.sha256_text(",".join(str(int(i)) for i in positions)),
    }
    print("\nRow log:")
    print(f"  after read: {len(df)} rows (all rows in the file)")
    print("  filters, merges, drops for the analysis set: none (plan.md asks for none)")
    print(f"  analysis set: {manifest['n_used']} rows")
    print(f"  row manifest: {manifest}")
    c.write_derived("rows.json", manifest)


if __name__ == "__main__":
    main()
