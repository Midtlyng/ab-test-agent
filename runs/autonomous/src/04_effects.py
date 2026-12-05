"""04_effects.py - step 4. Each treatment arm versus control, every design.json outcome, all rows.

Estimand: average effect of being assigned to each treatment arm versus control.
Estimator: difference in means (arm minus control). SE: robust HC2. Interval: 95% normal. p: two-sided. Alpha 0.05.
relative_change = estimate / mean_control (a ratio), null when mean_control is 0.
Writes derived/effects.json.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("common", Path(__file__).resolve().parent / "01_common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.set_seed("04_effects")
design = C.load_design()
df = C.read_data(design)
print(f"rows read = {len(df)}; rows used = {len(df)} (no filter, no capping, no dropped outcome values)")
print("Estimand: average effect of being assigned to each treatment arm versus control.")
print("Estimator: difference in means. SE: robust HC2. Interval: 95% normal. p: two-sided. Alpha: 0.05.")

g, ctrl, arms = design["group_col"], design["control_label"], design["treatment_labels"]
out = {}
for o in design["outcomes"]:
    name = o["name"]
    role = "primary" if name == design["primary_outcome"] else "secondary"
    y0 = df.loc[df[g] == ctrl, name].to_numpy()
    out[name] = {"type": o["type"], "role": role, "arms": {}}
    for arm in arms:
        y1 = df.loc[df[g] == arm, name].to_numpy()
        r = C.hc2_diff_in_means(y0, y1)
        out[name]["arms"][arm] = r
        rc = "null" if r["relative_change"] is None else f"{r['relative_change']:.6f}"
        print(f"{name} [{role}] {arm} vs {ctrl}: n_c={r['n_control']} n_a={r['n_arm']} "
              f"mean_c={r['mean_control']:.6f} mean_a={r['mean_arm']:.6f} est={r['estimate']:.6f} "
              f"se={r['se']:.6f} ci=[{r['ci_low']:.6f}, {r['ci_high']:.6f}] p={r['p']:.6g} rel={rc}")
C.write_derived("effects.json", out)
