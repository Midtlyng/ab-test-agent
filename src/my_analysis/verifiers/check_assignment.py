"""Check 1: was assignment as intended?

(a) Sample-ratio test. Chi-square of arm counts against the intended split.
    Fail at p < srm_p_fail, warn at srm_p_fail <= p < srm_p_warn.
(b) Omnibus balance test on the pre-declared covariates (one test, not one per
    covariate; Hansen and Bowers 2008). Statistic
        sum_k n_k (m_k - m)' S^-1 (m_k - m)
    with m the pooled mean vector and S the pooled sample covariance. Under random
    assignment it is about chi-square with (k-1) x rank(S) degrees of freedom.
    Fail at p < balance_p_fail. Not applicable without covariates.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from .common import Experiment, result

NAME = "check_assignment"


def run(exp: Experiment, t: dict) -> dict:
    df, g = exp.df, exp.gcol
    labels = [exp.ctrl] + exp.arms
    counts = np.array([(df[g] == a).sum() for a in labels], dtype=float)
    n = counts.sum()
    numbers: dict = {"n_total": int(n), **{f"n_{a}": int(c) for a, c in zip(labels, counts)}}
    details: dict = {}
    fails, warn, parts = [], False, []

    unexpected = sorted(set(df[g].unique()) - set(labels))
    if unexpected:
        return result(NAME, "fail", f"group values not in design: {unexpected}", numbers=numbers)

    split = exp.design.get("intended_split")
    if split:
        exp_share = np.array([split[a] for a in labels], dtype=float)
        exp_share = exp_share / exp_share.sum()
        chi2, p_srm = stats.chisquare(counts, f_exp=exp_share * n)
        numbers.update(srm_chi2=float(chi2), srm_p=float(p_srm))
        if p_srm < t["srm_p_fail"]:
            fails.append("sample ratio")
            parts.append(f"sample ratio off (p={p_srm:.2g})")
        elif p_srm < t["srm_p_warn"]:
            warn = True
            parts.append(f"sample ratio borderline (p={p_srm:.3f})")
        else:
            parts.append(f"sample ratio ok (p={p_srm:.3f})")
    else:
        details["srm"] = "no intended split declared, not tested"

    covs = exp.covs
    if covs:
        X = df[covs].to_numpy(float)
        S = np.atleast_2d(np.cov(X, rowvar=False))
        rank = int(np.linalg.matrix_rank(S))
        Sinv = np.linalg.pinv(S)
        m = X.mean(axis=0)
        stat = 0.0
        for a, nk in zip(labels, counts):
            mk = X[(df[g] == a).to_numpy()].mean(axis=0)
            diff = mk - m
            stat += nk * float(diff @ Sinv @ diff)
        dof = (len(labels) - 1) * rank
        p_bal = float(stats.chi2.sf(stat, dof)) if dof > 0 else 1.0
        numbers.update(balance_stat=float(stat), balance_dof=int(dof), balance_p=p_bal)
        if p_bal < t["balance_p_fail"]:
            fails.append("covariate balance")
            parts.append(f"covariates unbalanced (p={p_bal:.2g})")
        else:
            parts.append(f"balance ok (p={p_bal:.3f})")
    else:
        details["balance"] = "no covariates, not applicable"

    if not split and not covs:
        return result(NAME, "na", "nothing to test: no intended split and no covariates",
                      numbers=numbers, details=details)
    if fails:
        return result(NAME, "fail", "; ".join(parts), warn=warn, numbers=numbers,
                      details={**details, "failed": fails})
    return result(NAME, "pass", "; ".join(parts), warn=warn, numbers=numbers, details=details)
