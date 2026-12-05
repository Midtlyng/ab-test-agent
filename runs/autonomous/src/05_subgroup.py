"""05_subgroup.py - step 5. The design.json subgroup, on the primary outcome.

Within each level of the subgroup column: same estimator as 04 (difference in means, HC2, 95% normal, two-sided p).
Also, as an added comparison NOT fixed in advance (listed in choices.md), the gap between the two levels'
estimates with SE sqrt(se_0^2 + se_1^2) (independent customers), 95% normal interval, two-sided p.
Writes derived/subgroup.json (block for analysis.json) and results/subgroup_difference.csv (added comparison).
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import pandas as pd
from scipy import stats

_spec = importlib.util.spec_from_file_location("common", Path(__file__).resolve().parent / "01_common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.set_seed("05_subgroup")
design = C.load_design()
df = C.read_data(design)
print(f"rows read = {len(df)}")

sg = design.get("subgroup")
if sg is None:
    print("design.json subgroup is null; subgroup block is null.")
    C.write_derived("subgroup.json", None)
    raise SystemExit(0)

g, ctrl, arms, outcome = design["group_col"], design["control_label"], design["treatment_labels"], design["primary_outcome"]
levels = sorted(df[sg].unique().tolist())
print(f"subgroup = {sg}, outcome = {outcome} (primary), levels = {levels}")
block = {"variable": sg, "outcome": outcome, "levels": {}}
for lv in levels:
    sub = df[df[sg] == lv]
    print(f"filter {sg} == {lv}: {len(sub)} rows (reason: subgroup estimate within this level; no row dropped from the analysis)")
    y0 = sub.loc[sub[g] == ctrl, outcome].to_numpy()
    block["levels"][str(lv)] = {}
    for arm in arms:
        r = C.hc2_diff_in_means(y0, sub.loc[sub[g] == arm, outcome].to_numpy())
        block["levels"][str(lv)][arm] = r
        print(f"  {sg}={lv} {arm} vs {ctrl}: n_c={r['n_control']} n_a={r['n_arm']} est={r['estimate']:.6f} "
              f"se={r['se']:.6f} ci=[{r['ci_low']:.6f}, {r['ci_high']:.6f}] p={r['p']:.6g} "
              f"rel={r['relative_change']}")
print(f"rows over both levels = {sum(int((df[sg] == lv).sum()) for lv in levels)} (equals rows in file: "
      f"{sum(int((df[sg] == lv).sum()) for lv in levels) == len(df)})")
C.write_derived("subgroup.json", block)

# added comparison, not fixed in advance: level 1 estimate minus level 0 estimate
rows = []
if len(levels) == 2:
    l0, l1 = str(levels[0]), str(levels[1])
    for arm in arms:
        a, b = block["levels"][l0][arm], block["levels"][l1][arm]
        diff = b["estimate"] - a["estimate"]
        se = math.sqrt(a["se"] ** 2 + b["se"] ** 2)
        p = 2 * stats.norm.sf(abs(diff / se))
        rows.append({"subgroup": sg, "outcome": outcome, "arm": arm, "comparison": f"level {l1} minus level {l0}",
                     "difference": diff, "se": se, "ci_low": diff - C.Z95 * se, "ci_high": diff + C.Z95 * se, "p": p})
out = pd.DataFrame(rows)
C.RESULTS.mkdir(parents=True, exist_ok=True)
out.to_csv(C.RESULTS / "subgroup_difference.csv", index=False)
print("wrote results/subgroup_difference.csv (added comparison, not fixed in advance)")
print(out.to_string(index=False))
