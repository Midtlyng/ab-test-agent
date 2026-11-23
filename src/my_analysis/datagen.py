"""Generated A/B experiments with a known true effect (the test bed).

Parameter ranges are wide and generic on purpose. They are NOT fitted to, or
centred on, any real outcome value. The author had seen some real-data
summaries before this file was written (see mistakes.md M4 and M8), so the
ranges are deliberately broad and were chosen from the dataset documentation
and common sense only.

Families
- dev (used for tuning):          shop, app
- held-out variants (scoring):    shop3, shop_heavy, app_small

shop: customers get an e-mail or not. Covariates recency, history, mens,
      womens, newbie. Outcomes conversion (yes/no, primary) and spend
      (zero-heavy, skewed).
app:  players get a variant of a game. No covariates. Outcomes retention_7
      (yes/no, primary) and rounds (skewed count-like).

The true effect of each arm on each outcome is computed in closed form
(Gauss-Hermite quadrature over the covariate distribution), so there is no
simulation noise in the truth.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .jsonio import write_json

DEV_FAMILIES = ("shop", "app")
HELDOUT_FAMILIES = ("shop3", "shop_heavy", "app_small")
ALL_FAMILIES = DEV_FAMILIES + HELDOUT_FAMILIES

FAMILY_CFG: dict[str, dict[str, Any]] = {
    "shop": dict(kind="shop", arms=["control", "email"], split=[0.5, 0.5],
                 n=(1500, 5000), p0=(0.02, 0.20), sig=(0.7, 1.2), m0=(2.5, 4.0)),
    "shop3": dict(kind="shop", arms=["control", "email_a", "email_b"],
                  split=[0.4, 0.3, 0.3], n=(2500, 6000), p0=(0.02, 0.20),
                  sig=(0.7, 1.2), m0=(2.5, 4.0)),
    "shop_heavy": dict(kind="shop", arms=["control", "email"], split=[0.5, 0.5],
                       n=(3000, 7000), p0=(0.005, 0.04), sig=(1.4, 2.0), m0=(2.5, 4.0)),
    "app": dict(kind="app", arms=["control", "variant"], split=[0.5, 0.5],
                n=(1500, 5000), p0=(0.08, 0.45), sig=(0.9, 1.4), m0=(2.0, 3.5),
                z0=(0.0, 0.05)),
    "app_small": dict(kind="app", arms=["control", "variant"], split=[0.5, 0.5],
                      n=(600, 1500), p0=(0.08, 0.45), sig=(1.2, 1.8), m0=(2.0, 3.5),
                      z0=(0.0, 0.05)),
}

SD_R = float(np.sqrt((12 ** 2 - 1) / 12))  # sd of a uniform integer 1..12
U_COEF_RET = 0.4   # app: retention depends on latent engagement
U_COEF_RND = 0.8   # app: rounds depend on latent engagement


def _expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def _logit(p):
    return np.log(p / (1.0 - p))


def _gh_normal(m: int = 60):
    x, w = np.polynomial.hermite_e.hermegauss(m)
    return x, w / np.sqrt(2.0 * np.pi)


@dataclass
class GenResult:
    df: pd.DataFrame
    design: dict
    codebook: dict
    truth: dict
    spec: dict
    scenario: dict = field(default_factory=dict)


def _effect_params(rng: np.random.Generator, level: str, k_treat: int):
    if level == "random":
        level = str(rng.choice(["null", "small", "medium"], p=[0.4, 0.3, 0.3]))
    if level == "null":
        return level, [0.0] * k_treat, [0.0] * k_treat
    lo_t, hi_t, lo_d, hi_d = (0.04, 0.12, 0.04, 0.15) if level == "small" else (0.15, 0.35, 0.15, 0.50)
    sign = lambda: float(rng.choice([-1.0, 1.0]))  # noqa: E731
    tau = [sign() * float(rng.uniform(lo_t, hi_t)) for _ in range(k_treat)]
    delta = [sign() * float(rng.uniform(lo_d, hi_d)) for _ in range(k_treat)]
    return level, tau, delta


def _make_spec(rng: np.random.Generator, family: str, effect: str, n: int | None) -> dict:
    cfg = FAMILY_CFG[family]
    arms = list(cfg["arms"])
    level, tau, delta = _effect_params(rng, effect, len(arms) - 1)
    spec: dict[str, Any] = dict(
        family=family, kind=cfg["kind"], arms=arms, split=list(cfg["split"]),
        n=int(n if n is not None else rng.integers(cfg["n"][0], cfg["n"][1] + 1)),
        effect_level=level, tau=tau, delta=delta,
        p0=float(rng.uniform(*cfg["p0"])), sig=float(rng.uniform(*cfg["sig"])),
        m0=float(rng.uniform(*cfg["m0"])),
    )
    if cfg["kind"] == "shop":
        spec.update(
            b_g=float(rng.uniform(0.2, 0.6)), b_r=float(rng.uniform(-0.3, 0.3)),
            b_n=float(rng.uniform(-0.5, 0.2)), h_mu=float(rng.uniform(3.5, 5.5)),
            h_sd=float(rng.uniform(0.6, 1.0)), p_new=float(rng.uniform(0.2, 0.6)),
            c_g=float(rng.uniform(0.1, 0.4)),
        )
    else:
        spec.update(z0=float(rng.uniform(*cfg["z0"])))
    return spec


# ----------------------------------------------------------------- truth ---
def _truth_shop(spec: dict) -> dict:
    x, w = _gh_normal()
    zr = (np.arange(1, 13) - 6.5) / SD_R
    G, R, N = np.meshgrid(x, zr, [0, 1], indexing="ij")
    W = w[:, None, None] * (1.0 / 12.0) * np.where(N == 1, spec["p_new"], 1.0 - spec["p_new"])
    base = _logit(spec["p0"]) + spec["b_g"] * G + spec["b_r"] * R + spec["b_n"] * N
    mu = spec["m0"] + spec["c_g"] * G

    def means(tau: float, delta: float):
        p = _expit(base + tau)
        amt = np.exp(mu + delta + spec["sig"] ** 2 / 2.0)
        return float((W * p).sum()), float((W * p * amt).sum())

    c0, s0 = means(0.0, 0.0)
    eff = {"conversion": {}, "spend": {}}
    for arm, tau, delta in zip(spec["arms"][1:], spec["tau"], spec["delta"]):
        ck, sk = means(tau, delta)
        eff["conversion"][arm] = ck - c0
        eff["spend"][arm] = sk - s0
    return {"effects": eff, "control_mean": {"conversion": c0, "spend": s0}}


def _truth_app(spec: dict) -> dict:
    x, w = _gh_normal()
    a = _logit(spec["p0"]) + U_COEF_RET * x
    r0 = float(np.sum(w * _expit(a)))
    rnd0 = (1.0 - spec["z0"]) * np.exp(spec["m0"] + spec["sig"] ** 2 / 2.0 + U_COEF_RND ** 2 / 2.0)
    eff = {"retention_7": {}, "rounds": {}}
    for arm, tau, delta in zip(spec["arms"][1:], spec["tau"], spec["delta"]):
        eff["retention_7"][arm] = float(np.sum(w * _expit(a + tau))) - r0
        eff["rounds"][arm] = rnd0 * (np.exp(delta) - 1.0)
    return {"effects": eff, "control_mean": {"retention_7": r0, "rounds": rnd0}}


# ------------------------------------------------------------ simulation ---
def _assign(rng, n, probs, assignment, cov_strength, g):
    k = len(probs)
    if assignment == "covariate":
        if k != 2 or g is None:
            raise ValueError("covariate-dependent assignment needs 2 arms and a covariate")
        p1 = _expit(_logit(probs[1]) + cov_strength * g)
        return (rng.random(n) < p1).astype(int)
    return rng.choice(k, size=n, p=probs)


def _sim_shop(rng, spec, assignment, cov_strength, probs):
    n = spec["n"]
    g = rng.standard_normal(n)
    hist = np.exp(spec["h_mu"] + spec["h_sd"] * g)
    rec = rng.integers(1, 13, size=n)
    mens = rng.integers(0, 2, size=n)
    womens = rng.integers(0, 2, size=n)
    newbie = (rng.random(n) < spec["p_new"]).astype(int)
    arm_idx = _assign(rng, n, probs, assignment, cov_strength, g)
    tau = np.array([0.0] + list(spec["tau"]))
    delta = np.array([0.0] + list(spec["delta"]))
    zr = (rec - 6.5) / SD_R
    lp = (_logit(spec["p0"]) + spec["b_g"] * g + spec["b_r"] * zr
          + spec["b_n"] * newbie + tau[arm_idx])
    conv = (rng.random(n) < _expit(lp)).astype(int)
    amt = np.exp(spec["m0"] + spec["c_g"] * g + delta[arm_idx]
                 + spec["sig"] * rng.standard_normal(n))
    spend = np.where(conv == 1, amt, 0.0)
    arms = np.array(spec["arms"])
    return pd.DataFrame({
        "id": np.arange(1, n + 1), "group": arms[arm_idx], "recency": rec,
        "history": np.round(hist, 2), "mens": mens, "womens": womens,
        "newbie": newbie, "conversion": conv, "spend": np.round(spend, 2),
    })


def _sim_app(rng, spec, assignment, cov_strength, probs):
    n = spec["n"]
    u = rng.standard_normal(n)
    arm_idx = _assign(rng, n, probs, assignment, cov_strength, None)
    tau = np.array([0.0] + list(spec["tau"]))
    delta = np.array([0.0] + list(spec["delta"]))
    zero = rng.random(n) < spec["z0"]
    rounds = np.where(zero, 0.0, np.exp(spec["m0"] + U_COEF_RND * u + delta[arm_idx]
                                         + spec["sig"] * rng.standard_normal(n)))
    ret = (rng.random(n) < _expit(_logit(spec["p0"]) + U_COEF_RET * u + tau[arm_idx])).astype(int)
    arms = np.array(spec["arms"])
    return pd.DataFrame({
        "id": np.arange(1, n + 1), "group": arms[arm_idx],
        "rounds": np.round(rounds, 2), "retention_7": ret,
    })


# ---------------------------------------------------- design + codebook ---
def _design_and_codebook(spec: dict):
    arms = spec["arms"]
    shop = spec["kind"] == "shop"
    primary, secondary = ("conversion", "spend") if shop else ("retention_7", "rounds")
    covs = ["recency", "history", "mens", "womens", "newbie"] if shop else []
    design = {
        "data_file": "data.csv", "id_col": "id", "group_col": "group",
        "control_label": arms[0], "treatment_labels": arms[1:],
        "intended_split": dict(zip(arms, spec["split"])), "assignment": "random",
        "outcomes": [{"name": primary, "type": "binary"},
                     {"name": secondary, "type": "numeric"}],
        "primary_outcome": primary, "covariates": covs,
        "subgroup": "newbie" if shop else None, "alpha": 0.05,
        "cap_percentile": 99.9,
    }
    cols: dict[str, Any] = {
        "id": {"role": "id", "type": "integer"},
        "group": {"role": "group", "type": "category", "levels": arms},
        primary: {"role": "outcome", "type": "binary", "levels": [0, 1]},
        secondary: {"role": "outcome", "type": "numeric", "min": 0.0},
    }
    if shop:
        cols.update({
            "recency": {"role": "covariate", "type": "integer", "min": 1, "max": 12},
            "history": {"role": "covariate", "type": "numeric", "min": 0.0},
            "mens": {"role": "covariate", "type": "binary", "levels": [0, 1]},
            "womens": {"role": "covariate", "type": "binary", "levels": [0, 1]},
            "newbie": {"role": "covariate", "type": "binary", "levels": [0, 1]},
        })
    return design, {"columns": cols}


# --------------------------------------------------------------- public ---
def generate(seed: int, family: str = "shop", effect: str = "random", n: int | None = None,
             assignment: str = "random", split_error: float = 0.0,
             cov_strength: float = 0.0) -> GenResult:
    """Generate one experiment.

    effect: null, small, medium or random.
    assignment: random (as intended), split_off (actual treatment share differs
      from the intended one by split_error, 2 arms only) or covariate
      (assignment depends on a covariate with strength cov_strength, shop only).
    """
    if family not in FAMILY_CFG:
        raise ValueError(f"unknown family {family}")
    ss = np.random.SeedSequence([int(seed), ALL_FAMILIES.index(family)])
    rng_spec, rng_data = (np.random.default_rng(s) for s in ss.spawn(2))
    spec = _make_spec(rng_spec, family, effect, n)
    probs = list(spec["split"])
    if assignment == "split_off":
        if len(probs) != 2:
            raise ValueError("split_off needs 2 arms")
        probs = [1.0 - (probs[1] + split_error), probs[1] + split_error]
    if assignment == "covariate" and spec["kind"] != "shop":
        raise ValueError("covariate assignment needs the shop kind")
    sim = _sim_shop if spec["kind"] == "shop" else _sim_app
    df = sim(rng_data, spec, assignment, cov_strength, probs)
    truth = _truth_shop(spec) if spec["kind"] == "shop" else _truth_app(spec)
    design, codebook = _design_and_codebook(spec)
    scenario = dict(seed=int(seed), family=family, effect=effect, assignment=assignment,
                    split_error=split_error, cov_strength=cov_strength)
    return GenResult(df=df, design=design, codebook=codebook, truth=truth,
                     spec=spec, scenario=scenario)


def write_experiment(res: GenResult, folder: str | Path) -> None:
    """Write data.csv, design.json, codebook.json. truth.json is kept apart on purpose."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    res.df.to_csv(folder / "data.csv", index=False)
    write_json(folder / "design.json", res.design)
    write_json(folder / "codebook.json", res.codebook)
    write_json(folder / "truth.json", {"truth": res.truth, "spec": res.spec, "scenario": res.scenario})
