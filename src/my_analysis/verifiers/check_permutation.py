"""Check 3: does a label-shuffling test agree with the analyst's p-value?

For every reported outcome and arm, shuffle the group labels B times (default
10,000) inside the control-plus-arm rows, recompute the difference in means each
time, and take p = (b + 1) / (B + 1), where b counts shuffles at least as extreme
as the observed difference (Phipson and Smyth 2010: never exactly zero).

Pass rule: the permutation p and the analyst's p fall on the same side of alpha.
If they differ in side but |p_perm - p_analyst| <= perm_border_margin, the case is
treated as borderline and passes (margin 0 means no such leniency).
Also: the analyst's p must be consistent with the analyst's own estimate and SE
(normal approximation) within p_consistency_tol.

Binary outcomes use the exact hypergeometric distribution of the number of
successes in the treated group, which is the same distribution that shuffling
labels produces, just faster.
"""
from __future__ import annotations

import math

import numpy as np

from .common import Experiment, result, stable_seed

NAME = "check_permutation"
_CACHE: dict[tuple, float] = {}
_TOL = 1e-12


def perm_p(yt: np.ndarray, yc: np.ndarray, B: int, rng: np.random.Generator) -> float:
    nt, nc = len(yt), len(yc)
    n = nt + nc
    t_obs = float(yt.mean() - yc.mean())
    y = np.concatenate([yt, yc]).astype(float)
    total = float(y.sum())
    is_binary = bool(np.all((y == 0) | (y == 1)))
    if is_binary:
        k = int(round(total))
        x = rng.hypergeometric(k, n - k, nt, size=B)
        t = x / nt - (k - x) / nc
        b = int(np.sum(np.abs(t) >= abs(t_obs) - _TOL))
    else:
        b = 0
        done = 0
        chunk = max(50, min(500, int(2_000_000 // n)))
        while done < B:
            c = min(chunk, B - done)
            keys = rng.random((c, n))
            idx = np.argpartition(keys, nt - 1, axis=1)[:, :nt]
            s = y[idx].sum(axis=1)
            t = s / nt - (total - s) / nc
            b += int(np.sum(np.abs(t) >= abs(t_obs) - _TOL))
            done += c
    return (b + 1) / (B + 1)


def run(exp: Experiment, t: dict) -> dict:
    if not exp.analysis:
        return result(NAME, "fail", "no results/analysis.json to check")
    B = int(t["perm_B"])
    alpha = t["alpha"]
    rows, fails = [], []
    dh = exp.data_hash
    for out, otype, role, arm, s in exp.reported():
        sub = exp.pair(arm)
        if out not in sub.columns:
            fails.append(f"{out}/{arm}: column missing")
            continue
        key = (dh, out, arm, B)
        if key not in _CACHE:
            rng = np.random.default_rng(stable_seed(dh, out, arm, str(B)))
            yt = sub.loc[sub[exp.gcol] == arm, out].to_numpy(float)
            yc = sub.loc[sub[exp.gcol] == exp.ctrl, out].to_numpy(float)
            _CACHE[key] = perm_p(yt, yc, B, rng)
        p_perm = _CACHE[key]
        p_an = s["p"]
        side_perm, side_an = p_perm < alpha, p_an < alpha
        diff = abs(p_perm - p_an)
        side_ok = (side_perm == side_an) or diff <= t["perm_border_margin"]
        se = s["se"]
        p_norm = math.erfc(abs(s["estimate"] / se) / math.sqrt(2)) if se and se > 0 else 1.0
        consist = abs(p_norm - p_an)
        rows.append(dict(outcome=out, arm=arm, role=role, p_perm=p_perm, p_analyst=p_an,
                         p_from_est_se=p_norm, same_side=side_ok, consistency_gap=consist))
        if not side_ok:
            fails.append(f"{out}/{arm}: permutation p {p_perm:.4f} vs analyst p {p_an:.4f}")
        if consist > t["p_consistency_tol"]:
            fails.append(f"{out}/{arm}: analyst p {p_an:.4f} does not follow from its estimate and SE ({p_norm:.4f})")
    numbers = dict(B=B, n_comparisons=len(rows))
    if fails:
        return result(NAME, "fail", "; ".join(fails[:3]) + (" ..." if len(fails) > 3 else ""),
                      numbers=numbers, details={"rows": rows, "failed": fails})
    return result(NAME, "pass", f"{len(rows)} comparisons agree with {B:,} label shuffles",
                  numbers=numbers, details={"rows": rows})
