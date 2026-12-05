"""Step 5: the design.json subgroup on the primary outcome. Intermediate output in derived/."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("common", Path(__file__).with_name("01_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)


def main() -> None:
    c.start("05_subgroup.py")
    d = c.design()
    var, y, g, ctl = d.get("subgroup"), d["primary_outcome"], d["group_col"], d["control_label"]
    if var is None:
        print("subgroup is null in design.json: subgroup block is null")
        c.write_derived("subgroup.json", None)
        return
    print("\n" + c.estimand_text(d))
    print(f"Here the same quantities are estimated within each level of {var}, for outcome {y}.")
    print("No test of the difference between levels is run (not fixed in plan.md).\n")
    df = c.load_data(d)
    block = {"variable": var, "outcome": y, "levels": {}}
    total = 0
    for level in sorted(df[var].unique()):
        part = df[df[var] == level]
        total += len(part)
        print(f"\nfilter {var} == {level}: {len(part)} rows (subgroup level)")
        control = part[part[g] == ctl]
        print(f"  filter {g} == {ctl}: {len(control)} rows")
        block["levels"][str(int(level))] = {}
        for arm in d["treatment_labels"]:
            sub = part[part[g] == arm]
            print(f"  filter {g} == {arm}: {len(sub)} rows")
            s = c.arm_stats(control[y].to_numpy(), sub[y].to_numpy(), d["alpha"])
            block["levels"][str(int(level))][arm] = s
            print(f"    mean_control={s['mean_control']:.8f} mean_arm={s['mean_arm']:.8f} "
                  f"estimated effect={s['estimate']:.8f} se={s['se']:.8f} "
                  f"95% interval {s['ci_low']:.8f} to {s['ci_high']:.8f} p={s['p']:.6g} "
                  f"relative_change={s['relative_change']:.6f}")
    print(f"\nrows over all levels: {total} of {len(df)}")
    assert total == len(df)
    c.write_derived("subgroup.json", block)


if __name__ == "__main__":
    main()
