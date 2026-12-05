"""Shared helpers for run sonnet. Loaded with importlib by the later scripts."""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from statistics import NormalDist

sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

SEED = 20261205
RUN = Path(__file__).resolve().parents[1]
ROOT = RUN.parents[1]
RESULTS = RUN / "results"
DERIVED = RUN / "derived"

_spec = importlib.util.spec_from_file_location("jsonio", ROOT / "src" / "my_analysis" / "jsonio.py")
jsonio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(jsonio)


def start(script: str) -> None:
    np.random.seed(SEED)
    print(f"=== {script} ===")
    print(f"seed: {SEED} (no step in this run draws random numbers)")


def design() -> dict:
    return jsonio.read_json(RUN / "design.json")


def codebook() -> dict:
    return jsonio.read_json(RUN / "codebook.json")


def load_data(d: dict) -> pd.DataFrame:
    """Read the data file named in design.json and verify the checksum if one is named."""
    path = (RUN / d.get("data_file", "data.csv")).resolve()
    key = d.get("checksum_file")
    if key is None:
        state = "missing, treated as null" if "checksum_file" not in d else "null"
        print(f"checksum_file: {state}; no checksum comparison")
    else:
        expected = (RUN / key).resolve().read_text(encoding="utf-8").split()[0].lower()
        actual = jsonio.sha256_file(path)
        print(f"checksum expected: {expected}")
        print(f"checksum actual:   {actual}")
        if actual != expected:
            raise SystemExit("STOP: SHA-256 of the data file differs from the checksum file")
        print("checksum: MATCH")
    df = pd.read_csv(path)
    print(f"read {d['data_file']}: {len(df)} rows, {df.shape[1]} columns")
    return df


def write_derived(name: str, obj) -> None:
    """Write intermediate JSON. Never overwrite a different earlier version."""
    DERIVED.mkdir(parents=True, exist_ok=True)
    p = DERIVED / name
    text = jsonio.dumps(obj) + "\n"
    if p.exists():
        if p.read_text(encoding="utf-8") == text:
            print(f"derived/{name}: already exists with identical content, left as is")
            return
        raise SystemExit(f"STOP: derived/{name} exists with different content; not overwriting")
    p.write_text(text, encoding="utf-8")
    print(f"wrote derived/{name}")


def read_derived(name: str):
    return jsonio.read_json(DERIVED / name)


def arm_stats(y_control: np.ndarray, y_arm: np.ndarray, alpha: float) -> dict:
    """Difference in means, HC2 SE, normal interval, two-sided normal p, relative change."""
    y0 = np.asarray(y_control, dtype=float)
    y1 = np.asarray(y_arm, dtype=float)
    n0, n1 = len(y0), len(y1)
    m0, m1 = y0.mean(), y1.mean()
    est = m1 - m0
    se = math.sqrt(y1.var(ddof=1) / n1 + y0.var(ddof=1) / n0)
    z = NormalDist().inv_cdf(1 - alpha / 2)
    p = math.erfc(abs(est / se) / math.sqrt(2))
    return {
        "n_control": n0, "n_arm": n1, "mean_control": m0, "mean_arm": m1,
        "estimate": est, "se": se, "ci_low": est - z * se, "ci_high": est + z * se,
        "p": p, "relative_change": (est / m0) if m0 != 0 else None,
    }


def hc2_by_regression(y: np.ndarray, t: np.ndarray) -> tuple[float, float]:
    """Cross-check: OLS of y on a constant and a treatment dummy, HC2 covariance."""
    X = np.column_stack([np.ones(len(y)), t.astype(float)])
    xtx_inv = np.linalg.inv(X.T @ X)
    beta = xtx_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.einsum("ij,jk,ik->i", X, xtx_inv, X)
    meat = X.T @ (X * (resid ** 2 / (1 - h))[:, None])
    cov = xtx_inv @ meat @ xtx_inv
    return float(beta[1]), float(math.sqrt(cov[1, 1]))


def estimand_text(d: dict) -> str:
    arms = ", ".join(f"{a} versus {d['control_label']}" for a in d["treatment_labels"])
    return (
        f"Estimand: the average effect of being assigned to each treatment arm versus control ({arms}).\n"
        "Estimator: difference in means (arm mean minus control mean), all rows, no adjustment, no capping.\n"
        "Standard errors: robust HC2.\n"
        f"Interval: 95% normal interval. p-value: two-sided. alpha: {d['alpha']}.\n"
        "p-value meaning: how often a gap at least this large would turn up by chance if the treatment did nothing.\n"
        "Relative change: estimate / control mean (stored as a ratio). No correction for multiple comparisons."
    )
