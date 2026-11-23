"""Shared helpers for the six verifier checks.

Every check returns the same dict (see `result`). Checks are deterministic: the
same folder and thresholds always give the same result. Randomness (the
permutation test) is seeded from a hash of the data.

Thresholds live in thresholds.json. After Loop A they are frozen: the SHA-256
of thresholds.json is stored in thresholds.sha256 and every run refuses to
start if the file no longer matches.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import statsmodels.api as sm

from ..jsonio import read_json, sha256_file, write_json

PKG = Path(__file__).resolve().parent
THRESHOLDS_PATH = PKG / "thresholds.json"
FREEZE_PATH = PKG / "thresholds.sha256"

# Starting values come from docs/verifier_defaults.md. Rows marked "tune" in plan.md
# section 7 may change in Loop A, then the whole file is frozen.
DEFAULT_THRESHOLDS: dict[str, Any] = {
    "alpha": 0.05,
    "srm_p_fail": 0.001,          # sourced (vendor docs)
    "srm_p_warn": 0.01,           # tune: warn band upper edge
    "balance_p_fail": 0.001,      # tune
    "est_gap_se": 1.0,            # tune: |diff in means - Lin| <= this x SE(diff in means)
    "est_match_se": 0.01,         # reported estimate equals recomputation within this x SE
    "se_rel_tol": 0.02,           # tune: reported SE vs recomputed HC2 SE, relative
    "perm_B": 10000,              # sourced (FSL guidance)
    "perm_border_margin": 0.0,    # tune: ignore side-of-alpha flips when |p_perm - p_analyst| <= margin
    "p_consistency_tol": 0.01,    # analyst p vs its own estimate/SE, absolute
    "cap_percentile": 99.9,       # sourced (experiment platforms)
    "cap_gap_se": 1.0,            # tune: |uncapped - capped| <= this x SE(uncapped)
    "cap_rule": "gap",            # tune: "gap" (plan) or "keep_half" (the plan's named alternative)
    "cap_reference": "pooled",    # tune: percentile of "pooled" non-zero values (plan) or of "control" only (added in Loop A)
}


class FrozenThresholdsChanged(RuntimeError):
    pass


def thresholds_sha256(path: Path = THRESHOLDS_PATH) -> str:
    return sha256_file(path)


def load_thresholds(overrides: dict | None = None, path: Path | None = None) -> dict:
    path = Path(path) if path else THRESHOLDS_PATH
    t = dict(DEFAULT_THRESHOLDS)
    if path == THRESHOLDS_PATH and FREEZE_PATH.exists():  # verify the freeze before reading the file
        stored = FREEZE_PATH.read_text().split()[0]
        if not path.exists() or stored != sha256_file(path):
            raise FrozenThresholdsChanged("thresholds.json differs from thresholds.sha256 (freeze broken)")
        if overrides:
            raise FrozenThresholdsChanged("thresholds are frozen; overrides are not allowed")
    if path.exists():
        t.update(read_json(path))
    if overrides:
        unknown = set(overrides) - set(DEFAULT_THRESHOLDS)
        if unknown:
            raise KeyError(f"unknown thresholds: {sorted(unknown)}")
        t.update(overrides)
    return t


def freeze_thresholds(t: dict) -> str:
    """Write thresholds.json and thresholds.sha256. Returns the hash."""
    write_json(THRESHOLDS_PATH, {k: t[k] for k in DEFAULT_THRESHOLDS})
    h = sha256_file(THRESHOLDS_PATH)
    FREEZE_PATH.write_text(h + "  thresholds.json\n")
    return h


def result(check: str, status: str, summary: str, warn: bool = False,
           numbers: dict | None = None, details: dict | None = None) -> dict:
    assert status in ("pass", "fail", "na"), status
    return dict(check=check, status=status, warn=bool(warn), summary=summary,
                numbers=numbers or {}, details=details or {})


@dataclass
class Experiment:
    folder: Path
    df: pd.DataFrame
    design: dict
    codebook: dict
    analysis: dict | None

    @property
    def gcol(self) -> str:
        return self.design["group_col"]

    @property
    def ctrl(self) -> str:
        return self.design["control_label"]

    @property
    def arms(self) -> list[str]:
        return list(self.design["treatment_labels"])

    @property
    def covs(self) -> list[str]:
        return list(self.design.get("covariates") or [])

    @property
    def data_hash(self) -> str:
        return sha256_file(self.folder / self.design.get("data_file", "data.csv"))

    def pair(self, arm: str) -> pd.DataFrame:
        return self.df[self.df[self.gcol].isin([self.ctrl, arm])]

    def reported(self):
        """Yield (outcome, type, role, arm, stats) for every reported outcome and arm."""
        if not self.analysis:
            return
        for name, o in self.analysis["outcomes"].items():
            for arm, s in o["arms"].items():
                yield name, o["type"], o["role"], arm, s


def load_experiment(folder: str | Path) -> Experiment:
    folder = Path(folder)
    design = read_json(folder / "design.json")
    codebook = read_json(folder / "codebook.json")
    df = pd.read_csv(folder / design.get("data_file", "data.csv"))
    ap = folder / "results" / "analysis.json"
    analysis = read_json(ap) if ap.exists() else None
    return Experiment(folder, df, design, codebook, analysis)


def dm_hc2(y_t: np.ndarray, y_c: np.ndarray) -> tuple[float, float]:
    """Difference in means (treatment minus control) and HC2 SE, via statsmodels."""
    y = np.concatenate([y_c, y_t]).astype(float)
    d = np.concatenate([np.zeros(len(y_c)), np.ones(len(y_t))])
    fit = sm.OLS(y, sm.add_constant(d)).fit(cov_type="HC2")
    return float(fit.params[1]), float(fit.bse[1])


def lin_hc2(sub: pd.DataFrame, ycol: str, gcol: str, arm: str, covs: list[str]) -> tuple[float, float]:
    """Lin (2013) estimator: y ~ D + X_c + D*X_c with X_c centred. Robust HC2 SE."""
    y = sub[ycol].to_numpy(float)
    d = (sub[gcol] == arm).to_numpy(float)
    if not covs:
        return dm_hc2(y[d == 1], y[d == 0])
    x = sub[covs].to_numpy(float)
    x = x - x.mean(axis=0)
    X = np.column_stack([np.ones(len(y)), d, x, x * d[:, None]])
    fit = sm.OLS(y, X).fit(cov_type="HC2")
    return float(fit.params[1]), float(fit.bse[1])


def stable_seed(*parts: str) -> int:
    h = hashlib.sha256("|".join(parts).encode()).hexdigest()
    return int(h[:12], 16)
