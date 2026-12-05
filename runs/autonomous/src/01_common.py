"""01_common.py - shared helpers for run autonomous. Loaded with importlib by scripts 02 to 06.

No results are written here. Paths are resolved relative to the run folder (runs/autonomous/).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from scipy import stats

SEED = 20261205  # fixed seed; no step in this run draws random numbers, it is set and printed anyway

RUN = Path(__file__).resolve().parents[1]          # runs/autonomous
PROJECT = RUN.parents[1]                           # project root (for src/my_analysis/jsonio.py only)
RESULTS = RUN / "results"
DERIVED = RUN / "derived"

sys.path.insert(0, str(PROJECT / "src"))
from my_analysis import jsonio  # noqa: E402  (allowed: JSON writing helper)

Z95 = stats.norm.ppf(0.975)


def set_seed(script: str) -> None:
    random.seed(SEED)
    np.random.seed(SEED)
    print(f"[{script}] seed = {SEED}")


def load_design() -> dict:
    return json.loads((RUN / "design.json").read_text(encoding="utf-8"))


def load_codebook() -> dict:
    return json.loads((RUN / "codebook.json").read_text(encoding="utf-8"))


def data_path(design: dict) -> Path:
    return (RUN / design["data_file"]).resolve()


def read_data(design: dict):
    import pandas as pd
    df = pd.read_csv(data_path(design))
    return df


def write_derived(name: str, obj) -> Path:
    """Write intermediate data to derived/. Never overwrite silently: stop if a different file exists."""
    DERIVED.mkdir(parents=True, exist_ok=True)
    p = DERIVED / name
    new = jsonio.dumps(obj) + "\n"
    if p.exists():
        old = p.read_text(encoding="utf-8")
        if old == new:
            print(f"derived/{name} exists with identical content; left unchanged")
            return p
        raise SystemExit(f"STOP: derived/{name} exists with different content. "
                         f"Not overwriting silently. Move or delete it by hand and rerun.")
    p.write_text(new, encoding="utf-8")
    print(f"wrote derived/{name}")
    return p


def read_derived(name: str):
    return json.loads((DERIVED / name).read_text(encoding="utf-8"))


def hc2_diff_in_means(y_control: np.ndarray, y_arm: np.ndarray) -> dict:
    """Difference in means (arm minus control) with HC2 robust SE.

    Computed as OLS of y on [1, d] over the two groups with the HC2 sandwich
    (residual^2 / (1 - leverage)). With one binary regressor the leverage is 1/n_g in group g,
    so this equals sqrt(s_c^2/n_c + s_a^2/n_a) with n - 1 variances; both are computed and must agree.
    """
    y0 = np.asarray(y_control, dtype=float)
    y1 = np.asarray(y_arm, dtype=float)
    n0, n1 = len(y0), len(y1)
    m0, m1 = y0.mean(), y1.mean()
    est = m1 - m0
    # sandwich form
    y = np.concatenate([y0, y1])
    d = np.concatenate([np.zeros(n0), np.ones(n1)])
    X = np.column_stack([np.ones_like(d), d])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    h = np.einsum("ij,jk,ik->i", X, XtX_inv, X)
    w = resid ** 2 / (1.0 - h)
    meat = (X * w[:, None]).T @ X
    V = XtX_inv @ meat @ XtX_inv
    se_sandwich = math.sqrt(V[1, 1])
    # closed form
    se_closed = math.sqrt(y0.var(ddof=1) / n0 + y1.var(ddof=1) / n1)
    if not math.isclose(se_sandwich, se_closed, rel_tol=1e-8, abs_tol=1e-12):
        raise SystemExit(f"STOP: HC2 sandwich {se_sandwich} and closed form {se_closed} disagree")
    if not math.isclose(beta[1], est, rel_tol=1e-10, abs_tol=1e-12):
        raise SystemExit("STOP: OLS slope and difference in means disagree")
    se = se_sandwich
    z = est / se if se > 0 else float("nan")
    p = 2.0 * stats.norm.sf(abs(z)) if se > 0 else float("nan")
    return {
        "n_control": int(n0),
        "n_arm": int(n1),
        "mean_control": float(m0),
        "mean_arm": float(m1),
        "estimate": float(est),
        "se": float(se),
        "ci_low": float(est - Z95 * se),
        "ci_high": float(est + Z95 * se),
        "p": float(p),
        "relative_change": (float(est / m0) if m0 != 0 else None),
    }


def load_module(filename: str):
    """Load a numbered module from this src/ folder with importlib."""
    path = Path(__file__).resolve().parent / filename
    spec = importlib.util.spec_from_file_location(path.stem.replace(".", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
