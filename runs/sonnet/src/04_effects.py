"""Step 4: each treatment arm versus control, every outcome. Intermediate output in derived/."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("common", Path(__file__).with_name("01_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)

import numpy as np


def main() -> None:
    c.start("04_effects.py")
    d = c.design()
    print("\n" + c.estimand_text(d) + "\n")
    df = c.load_data(d)
    g, ctl = d["group_col"], d["control_label"]
    control = df[df[g] == ctl]
    print(f"filter {g} == {ctl}: {len(control)} rows (control arm for the comparison)")
    arms = {}
    for arm in d["treatment_labels"]:
        arms[arm] = df[df[g] == arm]
        print(f"filter {g} == {arm}: {len(arms[arm])} rows (treatment arm for the comparison)")

    ordered = sorted(d["outcomes"], key=lambda o: o["name"] != d["primary_outcome"])
    out = {}
    for o in ordered:
        name = o["name"]
        role = "primary" if name == d["primary_outcome"] else "secondary"
        out[name] = {"type": o["type"], "role": role, "arms": {}}
        print(f"\noutcome {name} ({o['type']}, {role})")
        for arm, sub in arms.items():
            y0 = control[name].to_numpy(dtype=float)
            y1 = sub[name].to_numpy(dtype=float)
            s = c.arm_stats(y0, y1, d["alpha"])
            est2, se2 = c.hc2_by_regression(np.concatenate([y0, y1]),
                                            np.concatenate([np.zeros(len(y0)), np.ones(len(y1))]))
            assert np.isclose(est2, s["estimate"], rtol=1e-8, atol=1e-12)
            assert np.isclose(se2, s["se"], rtol=1e-8, atol=0)
            out[name]["arms"][arm] = s
            print(f"  {arm} versus {ctl} (rows used {len(y0) + len(y1)}):")
            print(f"    n_control={s['n_control']} n_arm={s['n_arm']} mean_control={s['mean_control']:.8f} "
                  f"mean_arm={s['mean_arm']:.8f}")
            print(f"    estimated effect={s['estimate']:.8f} se={s['se']:.8f} "
                  f"95% interval {s['ci_low']:.8f} to {s['ci_high']:.8f} p={s['p']:.6g} "
                  f"relative_change={s['relative_change']:.6f}")
    print("\ncross-check: HC2 regression on a treatment dummy agrees with every estimate and SE")
    c.write_derived("effects.json", out)


if __name__ == "__main__":
    main()
