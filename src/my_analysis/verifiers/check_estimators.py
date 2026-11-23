"""Check 2: do two estimators agree, and does the analyst's number match a recomputation?

For every reported outcome and arm:
 (a) |difference in means - Lin regression| <= est_gap_se x SE(difference in means).
     There is no sign clause (two near-zero estimates can differ in sign by chance).
     With no covariates the two estimators are the same and (a) cannot fail.
 (b) The analyst's estimate equals the recomputed difference in means within
     est_match_se x SE.
 (c) The analyst's SE equals the recomputed HC2 SE within se_rel_tol (relative).
Recomputation is done with statsmodels, independently of the reference analyst.
"""
from __future__ import annotations

from .common import Experiment, dm_hc2, lin_hc2, result

NAME = "check_estimators"


def run(exp: Experiment, t: dict) -> dict:
    if not exp.analysis:
        return result(NAME, "fail", "no results/analysis.json to check")
    rows, fails = [], []
    worst_gap = 0.0
    for out, otype, role, arm, s in exp.reported():
        sub = exp.pair(arm)
        if out not in sub.columns:
            fails.append(f"{out}/{arm}: column missing")
            continue
        yt = sub.loc[sub[exp.gcol] == arm, out].to_numpy(float)
        yc = sub.loc[sub[exp.gcol] == exp.ctrl, out].to_numpy(float)
        est, se = dm_hc2(yt, yc)
        lin, lin_se = lin_hc2(sub, out, exp.gcol, arm, exp.covs)
        gap = abs(est - lin) / se if se > 0 else 0.0
        worst_gap = max(worst_gap, gap)
        rep_est, rep_se = s["estimate"], s["se"]
        miss = abs(rep_est - est) / se if se > 0 else abs(rep_est - est)
        se_rel = abs(rep_se - se) / se if se > 0 else 0.0
        row = dict(outcome=out, arm=arm, role=role, estimate=est, se=se, lin_estimate=lin,
                   lin_se=lin_se, gap_se=gap, reported_estimate=rep_est, reported_se=rep_se,
                   reported_miss_se=miss, se_rel_diff=se_rel)
        rows.append(row)
        if gap > t["est_gap_se"]:
            fails.append(f"{out}/{arm}: estimators differ by {gap:.2f} SE")
        if miss > t["est_match_se"]:
            fails.append(f"{out}/{arm}: reported estimate {rep_est:.4g} vs recomputed {est:.4g}")
        if se_rel > t["se_rel_tol"]:
            fails.append(f"{out}/{arm}: reported SE {rep_se:.4g} vs recomputed {se:.4g}")
    numbers = dict(worst_estimator_gap_se=worst_gap, n_comparisons=len(rows))
    if fails:
        return result(NAME, "fail", "; ".join(fails[:3]) + (" ..." if len(fails) > 3 else ""),
                      numbers=numbers, details={"rows": rows, "failed": fails})
    return result(NAME, "pass", f"{len(rows)} comparisons recomputed, largest estimator gap {worst_gap:.2f} SE",
                  numbers=numbers, details={"rows": rows})
