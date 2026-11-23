"""Check 6: does the result survive capping extreme values?

For every numeric (not yes/no) reported outcome: cap values at the 99.9th
percentile of the pooled non-zero values (all arms together), recompute each arm
comparison, and require |uncapped - capped| <= cap_gap_se x SE(uncapped).
Not applicable when no reported outcome is numeric.
Sources for capping at a high percentile: experiment-platform documentation
(see docs/verifier_defaults.md).
"""
from __future__ import annotations

import numpy as np

from .common import Experiment, dm_hc2, result

NAME = "check_capped"


def run(exp: Experiment, t: dict) -> dict:
    if not exp.analysis:
        return result(NAME, "fail", "no results/analysis.json to check")
    rows, fails = [], []
    caps: dict[str, float] = {}
    for out, otype, role, arm, s in exp.reported():
        if otype != "numeric" or out not in exp.df.columns:
            continue
        if out not in caps:
            if t.get("cap_reference", "pooled") == "control":
                src = exp.df[exp.df[exp.gcol] == exp.ctrl]
            else:
                src = exp.df
            nz = src.loc[src[out] != 0, out].to_numpy(float)
            caps[out] = float(np.percentile(nz, t["cap_percentile"])) if len(nz) else float("nan")
        cap = caps[out]
        if not np.isfinite(cap):
            continue
        sub = exp.pair(arm)
        yt = sub.loc[sub[exp.gcol] == arm, out].to_numpy(float)
        yc = sub.loc[sub[exp.gcol] == exp.ctrl, out].to_numpy(float)
        est, se = dm_hc2(yt, yc)
        est_cap = float(np.minimum(yt, cap).mean() - np.minimum(yc, cap).mean())
        gap = abs(est - est_cap) / se if se > 0 else 0.0
        rows.append(dict(outcome=out, arm=arm, cap=cap, uncapped=est, capped=est_cap, gap_se=gap))
        if t.get("cap_rule", "gap") == "keep_half":
            # only effects of at least 2 SE are protected: the capped estimate must keep
            # the sign and at least half of the uncapped size
            if se > 0 and abs(est) >= 2 * se and not (est * est_cap > 0 and abs(est_cap) >= 0.5 * abs(est)):
                fails.append(f"{out}/{arm}: capped {est_cap:.4g} keeps less than half of uncapped {est:.4g}")
        elif gap > t["cap_gap_se"]:
            fails.append(f"{out}/{arm}: capped {est_cap:.4g} vs uncapped {est:.4g} ({gap:.2f} SE)")
    if not rows:
        return result(NAME, "na", "no numeric outcome reported (yes/no outcomes are not capped)")
    worst = max(r["gap_se"] for r in rows)
    numbers = dict(worst_cap_gap_se=worst, n_comparisons=len(rows))
    if fails:
        return result(NAME, "fail", "; ".join(fails[:3]), numbers=numbers,
                      details={"rows": rows, "failed": fails})
    return result(NAME, "pass", f"capping at the {t['cap_percentile']}th percentile moves the estimate by at most "
                  f"{worst:.2f} SE", numbers=numbers, details={"rows": rows})
