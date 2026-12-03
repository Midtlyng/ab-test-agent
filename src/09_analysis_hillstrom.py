#!/usr/bin/env python3
"""Hillstrom analyst run 1 (plan.md v1.6, section 6; docs/analysis_contract.md).

One script makes every table in results/. It runs step by step:

    python3 src/09_analysis_hillstrom.py --step N      (N = 1..6)

Step N runs steps 1..N-1 silently first where it needs their output, then step N.

    1. Load data, verify the SHA-256 checksum, describe columns (no outcome values).
    2. Row counts after every filter, merge or drop; row manifest (kept in memory).
    3. Balance table on the design.json covariates -> results/balance.csv.
    4. Effects vs control: difference in means, HC2 SE, 95% normal CI, two-sided p -> results/effects.csv.
    5. Newbie subgroup on conversion, plus descriptive difference in effects -> results/subgroup_newbie.csv.
    6. results/analysis.json (contract format) and results/writeup.md (numbers read back from results/).

Written by the Analyst role (Claude Opus 5.5). Does not import reference_analyst.py.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from my_analysis.jsonio import read_json, sha256_file, sha256_text, write_json  # noqa: E402

SEED = 20261203  # fixed; no step draws random numbers, set for completeness
MAX_STEP = 6 # highest step implemented so far


# ---------------------------------------------------------------- step 1
def read_stored_checksum(path: Path) -> str:
    """First token of the first non-empty line of a `shasum -a 256` file."""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            return line.split()[0].lower()
    raise ValueError(f"no checksum in {path}")


def count_data_lines(path: Path) -> int:
    """Number of non-empty lines after the header, read from bytes (independent of pandas)."""
    with open(path, "rb") as f:
        lines = f.read().splitlines()
    return sum(1 for ln in lines[1:] if ln.strip())


def step1_load(verbose: bool = True) -> dict:
    design = read_json(ROOT / "design.json")
    codebook = read_json(ROOT / "codebook.json")["columns"]
    data_path = ROOT / design["data_file"]
    checksum_path = ROOT / design["checksum_file"]

    observed = sha256_file(data_path)
    stored = read_stored_checksum(checksum_path)
    status = "MATCH" if observed == stored else "DIFFERENT"
    if verbose:
        print("== Step 1: load and verify ==")
        print(f"seed: {SEED}")
        print(f"data file: {design['data_file']}")
        print(f"checksum file: {design['checksum_file']}")
        print(f"stored SHA-256:   {stored}")
        print(f"observed SHA-256: {observed}")
        print(f"checksum: {status}")
    if status != "MATCH":
        print("STOP: raw file differs from the stored checksum.", file=sys.stderr)
        sys.exit(2)

    df = pd.read_csv(data_path)
    n_lines = count_data_lines(data_path)
    if verbose:
        print(f"rows read: {len(df)} (reason: all data rows in the raw file, no filter)")
        print(f"non-empty data lines in file (byte count check): {n_lines}")
        print(f"columns: {df.shape[1]}")
        print(f"column names: {list(df.columns)}")
    if len(df) != n_lines:
        print("STOP: pandas row count differs from the line count.", file=sys.stderr)
        sys.exit(3)

    describe_columns(df, design, codebook, verbose)
    return {"design": design, "codebook": codebook, "df": df, "sha256": observed}


def describe_columns(df: pd.DataFrame, design: dict, codebook: dict, verbose: bool) -> None:
    """Types, missing counts and levels or ranges. Outcome columns: dtype and missing count ONLY."""
    outcome_names = {o["name"] for o in design["outcomes"]}
    if not verbose:
        return
    print("\n-- column check (outcomes: dtype and missing count only) --")
    for col in df.columns:
        s = df[col]
        line = f"{col}: dtype={s.dtype}, missing={int(s.isna().sum())}"
        if col in outcome_names:
            print(line + "  [outcome: values not inspected]")
            continue
        cb = codebook.get(col)
        if cb is None:
            print(line + "  [not in codebook.json]")
            continue
        if "levels" in cb:
            observed = sorted(map(str, s.dropna().unique()))
            expected = sorted(map(str, cb["levels"]))
            same = "same as codebook" if observed == expected else f"DIFFERS from codebook {expected}"
            print(line + f", levels={observed} ({same})")
        else:
            lo, hi = s.min(), s.max()
            exp = f"codebook min={cb.get('min')}, max={cb.get('max')}"
            in_range = (cb.get("min") is None or lo >= cb["min"]) and (cb.get("max") is None or hi <= cb["max"])
            print(line + f", min={lo}, max={hi} ({exp}; {'within' if in_range else 'OUTSIDE'})")
            if col == "recency":
                print(f"    recency all whole numbers: {bool((s.dropna() % 1 == 0).all())}")
    g = design["group_col"]
    print(f"\narm sizes ({g}, treatment column; not an outcome):")
    for lvl, n in df[g].value_counts().sort_index().items():
        print(f"  {lvl}: {n}")
    expected_cols = set(codebook)
    extra, missing = set(df.columns) - expected_cols, expected_cols - set(df.columns)
    print(f"columns in file not in codebook: {sorted(extra)}; in codebook not in file: {sorted(missing)}")


# ---------------------------------------------------------------- step 2
def positions_sha256(positions) -> str:
    """Contract: SHA-256 hex of sorted 0-based positions, decimal, joined by ',' with no spaces."""
    text = ",".join(str(int(p)) for p in sorted(positions))
    return sha256_text(text)


def step2_rows(ctx: dict, verbose: bool = True) -> dict:
    """No filter is planned (plan s6, design.json). Count rows that a filter WOULD remove; never drop."""
    design, df = ctx["design"], ctx["df"]
    g = design["group_col"]
    arms = [design["control_label"]] + list(design["treatment_labels"])
    used_cols = [g] + list(design["covariates"]) + [o["name"] for o in design["outcomes"]]
    if design.get("subgroup") and design["subgroup"] not in used_cols:
        used_cols.append(design["subgroup"])

    n_file = len(df)
    if verbose:
        print("== Step 2: rows and manifest ==")
        print(f"seed: {SEED}")
        print(f"rows in file (n_file): {n_file}")

    # The only reasons a row could be lost. Each is counted, none is applied.
    in_arm = df[g].isin(arms)
    complete = ~df[used_cols].isna().any(axis=1)
    not_an_arm = int((~in_arm).sum())
    any_missing = int((in_arm & ~complete).sum())  # sequential: among rows kept by filter 1
    if verbose:
        print(f"filter 1 (check only), {g} in {arms}: would remove {not_an_arm}; "
              f"rows now {n_file - not_an_arm} (reason: row outside the declared arms)")
        print(f"filter 2 (check only), no missing value in {used_cols}: would remove {any_missing}; "
              f"rows now {n_file - not_an_arm - any_missing} (reason: missing value in a used column)")
        print("merges: none (single file). drops: none.")
    if not_an_arm or any_missing:
        print("STOP: a row would have to be dropped. Not dropping it; reporting instead.", file=sys.stderr)
        sys.exit(4)

    used = df.index.to_numpy()  # RangeIndex from read_csv, so index = 0-based file position
    assert np.array_equal(used, np.arange(n_file)), "index is not the 0-based file position"
    manifest = {
        "n_file": n_file,
        "n_used": int(len(used)),
        "n_groups": int(df.loc[used, g].nunique()),
        "positions_sha256": positions_sha256(used),
    }
    if verbose:
        print(f"rows used (n_used): {manifest['n_used']} (reason: no filter, merge or drop in plan s6 / design.json)")
        print(f"n_file == n_used: {manifest['n_file'] == manifest['n_used']}")
        print(f"n_groups (distinct {g} values in rows used): {manifest['n_groups']}")
        print(f"positions_sha256: {manifest['positions_sha256']}")
        print("manifest kept in memory for step 6 (results/analysis.json); no file written in this step")
    ctx["rows"] = manifest
    ctx["used_positions"] = used
    return ctx


# ---------------------------------------------------------------- step 3
def std_diff(x_arm: np.ndarray, x_ctl: np.ndarray) -> tuple[float, float]:
    """(mean_arm - mean_control) / sqrt((var_arm + var_control) / 2), sample variances (ddof=1)."""
    pooled_sd = float(np.sqrt((np.var(x_arm, ddof=1) + np.var(x_ctl, ddof=1)) / 2))
    return float((x_arm.mean() - x_ctl.mean()) / pooled_sd), pooled_sd


def step3_balance(ctx: dict, verbose: bool = True) -> dict:
    """Standardised differences on the design.json covariates. Descriptive only: no test, no threshold."""
    design = ctx["design"]
    df = ctx["df"].loc[ctx["used_positions"]]
    g, ctl, arms = design["group_col"], design["control_label"], list(design["treatment_labels"])
    if verbose:
        print("== Step 3: balance table ==")
        print(f"seed: {SEED}")
        print(f"rows used: {len(df)} (reason: all rows, manifest from step 2)")
    assert len(df) == ctx["rows"]["n_used"] == ctx["rows"]["n_file"]

    is_ctl = (df[g] == ctl).to_numpy()
    records, block = [], {}
    for cov in design["covariates"]:
        x = df[cov].to_numpy(dtype=float)
        x_ctl = x[is_ctl]
        block[cov] = {"std_diff": {}, "mean_control": float(x_ctl.mean())}
        for arm in arms:
            x_arm = x[(df[g] == arm).to_numpy()]
            d, pooled_sd = std_diff(x_arm, x_ctl)
            block[cov]["std_diff"][arm] = d
            records.append({
                "covariate": cov, "arm": arm, "control": ctl,
                "n_control": int(len(x_ctl)), "n_arm": int(len(x_arm)),
                "mean_control": float(x_ctl.mean()), "mean_arm": float(x_arm.mean()),
                "sd_control": float(np.std(x_ctl, ddof=1)), "sd_arm": float(np.std(x_arm, ddof=1)),
                "pooled_sd": pooled_sd, "std_diff": d,
            })
    table = pd.DataFrame(records)

    out = ROOT / "results" / "balance.csv"
    note = "replacing earlier output of this script" if out.exists() else "new file"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out, index=False, float_format="%.6f")
    if not verbose:
        print(f"[step 3] wrote {out.relative_to(ROOT)} ({note})")
    else:
        print(f"wrote {out.relative_to(ROOT)} ({note}), {len(table)} rows "
              f"({len(design['covariates'])} covariates x {len(arms)} arms)")
        with pd.option_context("display.width", 200, "display.max_columns", 20):
            print(table.drop(columns="control").round(4).to_string(index=False))
        print("No omnibus test and no threshold applied here; that is verifier check 1.")
    ctx["balance"] = block
    return ctx


# ---------------------------------------------------------------- step 4
Z975 = float(norm.ppf(0.975))  # 1.959964; normal reference for both CI and p


def diff_in_means(y_arm: np.ndarray, y_ctl: np.ndarray, alpha: float) -> dict:
    """Difference in means with HC2 SE (= sqrt(s2_a/n_a + s2_c/n_c), ddof=1), normal CI and two-sided p."""
    m_a, m_c = float(y_arm.mean()), float(y_ctl.mean())
    est = m_a - m_c
    se = float(np.sqrt(np.var(y_arm, ddof=1) / len(y_arm) + np.var(y_ctl, ddof=1) / len(y_ctl)))
    z = float(norm.ppf(1 - alpha / 2))
    p = float(2 * norm.sf(abs(est / se))) if se > 0 else float("nan")
    return {
        "n_control": int(len(y_ctl)), "n_arm": int(len(y_arm)),
        "mean_control": m_c, "mean_arm": m_a,
        "estimate": est, "se": se, "ci_low": est - z * se, "ci_high": est + z * se, "p": p,
        "relative_change": est / m_c if m_c != 0 else None,
    }


def hc2_crosscheck(y_arm: np.ndarray, y_ctl: np.ndarray) -> tuple[float, float]:
    """Same comparison as OLS y ~ 1 + arm with statsmodels HC2. Returns (estimate, se)."""
    y = np.concatenate([y_arm, y_ctl])
    X = sm.add_constant(np.concatenate([np.ones(len(y_arm)), np.zeros(len(y_ctl))]))
    fit = sm.OLS(y, X).fit(cov_type="HC2")
    return float(fit.params[1]), float(fit.bse[1])


def effects_block(df: pd.DataFrame, design: dict) -> dict:
    """{arm: stats} for every outcome; reused by step 5 on subgroup rows."""
    g, ctl = design["group_col"], design["control_label"]
    out = {}
    for o in design["outcomes"]:
        y = df[o["name"]].to_numpy(dtype=float)  # no drop, cap, trim or transform
        y_ctl = y[(df[g] == ctl).to_numpy()]
        out[o["name"]] = {arm: diff_in_means(y[(df[g] == arm).to_numpy()], y_ctl, design["alpha"])
                          for arm in design["treatment_labels"]}
    return out


def step4_effects(ctx: dict, verbose: bool = True) -> dict:
    design = ctx["design"]
    df = ctx["df"].loc[ctx["used_positions"]]
    g, ctl = design["group_col"], design["control_label"]
    assert len(df) == ctx["rows"]["n_used"] == ctx["rows"]["n_file"]
    if verbose:
        print("== Step 4: effects vs control ==")
        print(f"seed: {SEED}")
        print(f"rows used: {len(df)} (reason: all rows, manifest from step 2; no outcome dropped, capped or transformed)")
        print(f"estimator: difference in means; SE: HC2; CI: estimate +/- {Z975:.6f} x SE (normal); "
              f"p: two-sided normal; alpha: {design['alpha']}; no multiplicity adjustment")

    stats = effects_block(df, design)
    outcomes, records, max_gap = {}, [], 0.0
    for o in design["outcomes"]:
        name = o["name"]
        role = "primary" if name == design["primary_outcome"] else "secondary"
        outcomes[name] = {"type": o["type"], "role": role, "arms": stats[name]}
        y = df[name].to_numpy(dtype=float)
        for arm, s in stats[name].items():
            est_sm, se_sm = hc2_crosscheck(y[(df[g] == arm).to_numpy()], y[(df[g] == ctl).to_numpy()])
            max_gap = max(max_gap, abs(est_sm - s["estimate"]) / s["se"], abs(se_sm - s["se"]) / s["se"])
            records.append({"outcome": name, "role": role, "type": o["type"], "arm": arm, "control": ctl, **s})
    table = pd.DataFrame(records)

    out = ROOT / "results" / "effects.csv"
    note = "replacing earlier output of this script" if out.exists() else "new file"
    table.to_csv(out, index=False, float_format="%.10g")
    if verbose:
        print(f"wrote {out.relative_to(ROOT)} ({note}), {len(table)} rows")
        print(f"cross-check vs statsmodels OLS HC2: max |gap| / SE over all rows = {max_gap:.2e}")
        cols = ["outcome", "role", "arm", "n_control", "n_arm", "mean_control", "mean_arm",
                "estimate", "se", "ci_low", "ci_high", "p", "relative_change"]
        with pd.option_context("display.width", 250, "display.max_columns", 20):
            print(table[cols].to_string(index=False, float_format=lambda v: f"{v:.6g}"))
    else:
        print(f"[step 4] wrote {out.relative_to(ROOT)} ({note})")
    if max_gap > 1e-6:
        print("STOP: own HC2 computation differs from statsmodels.", file=sys.stderr)
        sys.exit(5)
    ctx["outcomes"] = outcomes
    return ctx


# ---------------------------------------------------------------- step 5
def step5_subgroup(ctx: dict, verbose: bool = True) -> dict:
    """Effects on the primary outcome within each level of design.json subgroup (newbie), plus a
    descriptive difference in effects per arm. Contract block keeps only the within-level stats."""
    design = ctx["design"]
    df = ctx["df"].loc[ctx["used_positions"]]
    var, outcome, alpha = design["subgroup"], design["primary_outcome"], design["alpha"]
    sub_design = {**design, "outcomes": [o for o in design["outcomes"] if o["name"] == outcome]}
    levels = sorted(int(v) for v in df[var].unique())
    if verbose:
        print("== Step 5: subgroup ==")
        print(f"seed: {SEED}")
        print(f"subgroup: {var}; outcome: {outcome} (primary); same estimator as step 4 within each level")
        print(f"rows used: {len(df)}; split by {var} (a split, not a drop: every row is in exactly one level)")

    block = {"variable": var, "outcome": outcome, "levels": {}}
    records, n_total = [], 0
    for lvl in levels:
        rows = df[df[var] == lvl]
        n_total += len(rows)
        if verbose:
            print(f"  {var} = {lvl}: {len(rows)} rows (reason: rows with {var} == {lvl})")
        stats = effects_block(rows, sub_design)[outcome]
        block["levels"][str(lvl)] = stats
        for arm, s in stats.items():
            records.append({"kind": "within_level", "level": str(lvl), "arm": arm, **s})
    if verbose:
        print(f"  sum of levels: {n_total} (equals rows used: {n_total == len(df)})")
    if n_total != len(df) or levels != [0, 1]:
        print("STOP: subgroup levels do not cover all rows as 0/1.", file=sys.stderr)
        sys.exit(6)

    z = float(norm.ppf(1 - alpha / 2))
    for arm in design["treatment_labels"]:
        s1, s0 = block["levels"]["1"][arm], block["levels"]["0"][arm]
        d = s1["estimate"] - s0["estimate"]
        se = float(np.sqrt(s1["se"] ** 2 + s0["se"] ** 2))
        records.append({
            "kind": "difference_in_effects_descriptive", "level": "1 minus 0", "arm": arm,
            "estimate": d, "se": se, "ci_low": d - z * se, "ci_high": d + z * se,
            "p": float(2 * norm.sf(abs(d / se))),
        })
    table = pd.DataFrame(records)
    table.insert(0, "outcome", outcome)
    table.insert(0, "subgroup", var)

    out = ROOT / "results" / "subgroup_newbie.csv"
    note = "replacing earlier output of this script" if out.exists() else "new file"
    table.to_csv(out, index=False, float_format="%.10g")
    if verbose:
        print(f"wrote {out.relative_to(ROOT)} ({note}), {len(table)} rows")
        cols = ["kind", "level", "arm", "n_control", "n_arm", "mean_control", "mean_arm",
                "estimate", "se", "ci_low", "ci_high", "p", "relative_change"]
        with pd.option_context("display.width", 250, "display.max_columns", 20):
            print(table[cols].to_string(index=False, float_format=lambda v: f"{v:.6g}", na_rep="-"))
        print("difference_in_effects rows: descriptive, not fixed by the plan, no multiplicity adjustment; "
              "not in the contract subgroup block.")
    else:
        print(f"[step 5] wrote {out.relative_to(ROOT)} ({note})")
    ctx["subgroup"] = block
    return ctx


# ---------------------------------------------------------------- step 6
CONTRACT_KEYS = {
    "constants": ["ci_level", "alpha"],
    "design_echo": ["primary_outcome", "control_label", "treatment_labels", "covariates"],
    "rows": ["n_file", "n_used", "n_groups", "positions_sha256"],
    "headline": ["outcome", "arm"],
}
STAT_KEYS = ["n_control", "n_arm", "mean_control", "mean_arm", "estimate", "se",
             "ci_low", "ci_high", "p", "relative_change"]


def headline_arm(design: dict) -> str:
    """First listed treatment label in design.json (choice; see choices.md). Does not look at estimates."""
    return design["treatment_labels"][0]


def check_contract(a: dict, design: dict) -> None:
    for k, sub in CONTRACT_KEYS.items():
        assert k in a, f"missing {k}"
        for s in sub:
            assert s in a[k], f"missing {k}.{s}"
    for k in ("outcomes", "subgroup", "balance"):
        assert k in a, f"missing {k}"
    for o in design["outcomes"]:
        oc = a["outcomes"][o["name"]]
        assert oc["type"] == o["type"] and oc["role"] in ("primary", "secondary")
        for arm in design["treatment_labels"]:
            for s in STAT_KEYS:
                assert s in oc["arms"][arm], f"missing outcomes.{o['name']}.{arm}.{s}"
    sg = a["subgroup"]
    assert set(sg) == {"variable", "outcome", "levels"} and set(sg["levels"]) == {"0", "1"}
    for lvl in ("0", "1"):
        for arm in design["treatment_labels"]:
            for s in STAT_KEYS:
                assert s in sg["levels"][lvl][arm], f"missing subgroup.{lvl}.{arm}.{s}"
    for cov in design["covariates"]:
        assert "mean_control" in a["balance"][cov]
        for arm in design["treatment_labels"]:
            assert arm in a["balance"][cov]["std_diff"]
    assert a["rows"]["n_used"] == a["rows"]["n_file"]


# number formats for the write-up; every value passed in is read back from results/
def pct(x: float, d: int = 2) -> str:
    return f"{100 * x:.{d}f}%"


def pp(x: float, d: int = 2) -> str:
    return f"{100 * x:.{d}f}"


def usd(x: float) -> str:
    return f"${x:.2f}"


def pval(p: float) -> str:
    if p < 0.001:
        return "p < 0.001"
    return f"p = {p:.3f}" if p < 0.01 else f"p = {p:.2f}"


def rel(x: float) -> str:
    return f"{100 * x:.0f}%"


def build_writeup(a: dict, design: dict, bal: pd.DataFrame, sgcsv: pd.DataFrame) -> str:
    O, ctl = a["outcomes"], design["control_label"]
    mens, wom = design["treatment_labels"]
    c = O["conversion"]["arms"]
    v = O["visit"]["arms"]
    s = O["spend"]["arms"]
    L = a["subgroup"]["levels"]
    diff = sgcsv[sgcsv["kind"] == "difference_in_effects_descriptive"].set_index("arm")
    n = a["rows"]["n_used"]
    n0 = L["0"][mens]["n_control"] + L["0"][mens]["n_arm"] + L["0"][wom]["n_arm"]
    n1 = L["1"][mens]["n_control"] + L["1"][mens]["n_arm"] + L["1"][wom]["n_arm"]
    sd_lo, sd_hi = bal["std_diff"].min(), bal["std_diff"].max()
    # Guards: sentences below that describe signs or interval positions are only true if these hold.
    for arm in (mens, wom):
        assert c[arm]["ci_low"] > 0, "text says both conversion intervals lie above zero"
        assert v[arm]["estimate"] > 0 and s[arm]["estimate"] > 0, "text says 'higher' for visit and spend"
    assert diff.loc[mens, "ci_low"] < 0 < diff.loc[mens, "ci_high"], "text: men's consistent with same effect"
    assert diff.loc[wom, "ci_low"] > 0, "text: women's larger for new customers"
    assert L["0"][wom]["ci_low"] < 0 < L["0"][wom]["ci_high"], "text: existing-customer interval includes zero"
    assert n0 + n1 == n

    def conv_line(arm, st):
        return (f"- **{arm}**: {pct(st['mean_arm'])} bought, against {pct(st['mean_control'])} with no e-mail. "
                f"Estimated effect: {pp(st['estimate'])} percentage points higher "
                f"(95% interval {pp(st['ci_low'])} to {pp(st['ci_high'])} percentage points, {pval(st['p'])}). "
                f"Relative change: {rel(st['relative_change'])}.")

    def sub_line(arm, st):
        return (f"  - {arm}: {pct(st['mean_arm'])} against {pct(st['mean_control'])}. "
                f"Estimated effect {pp(st['estimate'])} percentage points "
                f"(95% interval {pp(st['ci_low'])} to {pp(st['ci_high'])} percentage points, {pval(st['p'])}).")

    def diff_line(arm):
        r = diff.loc[arm]
        return (f"- {arm}: the estimated effect for new customers minus the estimated effect for "
                f"existing customers is {pp(r['estimate'])} percentage points "
                f"(95% interval {pp(r['ci_low'])} to {pp(r['ci_high'])} percentage points, {pval(r['p'])}).")

    text = f"""# Hillstrom e-mail test: results in plain words

Made by `src/09_analysis_hillstrom.py` (analyst run 1). Every number below is rounded from a file in `results/`.
These results have not yet been through the independent checks. The verdict comes later, from the checks, not from this text.

## The question

"{design['business_question']}"

## What was tested

Customers were split at random into three groups: a men's e-mail, a women's e-mail, and no e-mail.
Because the split was random, comparing the groups estimates the effect of being sent each e-mail.
All {n} customers are used. No one was removed and no value was changed or capped.
Each group was followed for two weeks after the e-mail.

The main measure (the primary outcome) is **conversion**: did the customer buy anything in those two weeks.
Visits to the website and dollars spent are also shown. They are secondary: they support the answer but are not the answer.

## Terms used once

- **Percentage point**: the plain gap between two percentages, found by subtracting one from the other.
- **Relative change**: the gap as a share of the no-e-mail level. If the e-mail group's share is double the no-e-mail share, the relative change is one hundred percent.
- **95% interval**: the range of effects the data are consistent with. Values outside it fit the data poorly.
- **p-value**: how often a gap this large would show up by chance if the e-mail had no effect at all. Small means chance alone is an unlikely explanation. We use 0.05 as the line.

## Answer: did the e-mails make people buy more?

Source: `results/analysis.json` (same numbers in `results/effects.csv`).

{conv_line(mens, c[mens])}
{conv_line(wom, c[wom])}

The data are consistent with both e-mails raising the share of customers who bought, over these two weeks.
For both, the 95% interval lies above zero. The men's e-mail is the headline comparison. This was a choice, explained in `choices.md`. Both are reported in full.

The relative changes look large because few customers buy at all in two weeks. A small gap in percentage points becomes a large relative change.

## Secondary measures (no correction for running several tests)

Source: `results/analysis.json` (same numbers in `results/effects.csv`).

Website visits:
- {mens}: {pct(v[mens]['mean_arm'], 1)} visited, against {pct(v[mens]['mean_control'], 1)}. Estimated effect {pp(v[mens]['estimate'], 1)} percentage points higher (95% interval {pp(v[mens]['ci_low'], 1)} to {pp(v[mens]['ci_high'], 1)} percentage points, {pval(v[mens]['p'])}).
- {wom}: {pct(v[wom]['mean_arm'], 1)} visited, against {pct(v[wom]['mean_control'], 1)}. Estimated effect {pp(v[wom]['estimate'], 1)} percentage points higher (95% interval {pp(v[wom]['ci_low'], 1)} to {pp(v[wom]['ci_high'], 1)} percentage points, {pval(v[wom]['p'])}).

Spend per customer (everyone counted, including those who spent nothing):
- {mens}: {usd(s[mens]['mean_arm'])} per customer, against {usd(s[mens]['mean_control'])}. Estimated effect {usd(s[mens]['estimate'])} higher (95% interval {usd(s[mens]['ci_low'])} to {usd(s[mens]['ci_high'])}, {pval(s[mens]['p'])}).
- {wom}: {usd(s[wom]['mean_arm'])} per customer, against {usd(s[wom]['mean_control'])}. Estimated effect {usd(s[wom]['estimate'])} higher (95% interval {usd(s[wom]['ci_low'])} to {usd(s[wom]['ci_high'])}, {pval(s[wom]['p'])}).

These were tested alongside the main measure with no correction for the number of tests. Treat them as support, not as separate findings.

## Does it work differently for new customers?

Source: `results/analysis.json` (subgroup block) and `results/subgroup_newbie.csv`.

"New" means the customer first bought within the year before the test. The analysis split all customers into existing ({n0}) and new ({n1}) and repeated the main comparison in each part.

Existing customers:
{sub_line(mens, L['0'][mens])}
{sub_line(wom, L['0'][wom])}

New customers:
{sub_line(mens, L['1'][mens])}
{sub_line(wom, L['1'][wom])}

Two separate intervals do not show a difference by themselves. One interval can include zero and the other not, even when the two effects are close. To ask the question directly, I also compared the two effects. This comparison is descriptive: the plan did not fix it in advance, and there is no correction for multiple tests.

{diff_line(mens)}
{diff_line(wom)}

For the men's e-mail, the data are consistent with the same effect for new and existing customers.
For the women's e-mail, the data are consistent with a larger effect for new customers than for existing ones. For existing customers the interval includes zero.
I am not sure this difference is real. It is one extra test, chosen after the main plan, and it should be confirmed in a new test before anyone acts on it.

## Were the groups alike before the e-mail?

Source: `results/balance.csv`.
The three groups were compared on five things known before the e-mail: months since the last purchase, last year's spend, men's purchases, women's purchases, and new-customer status.
All standardised differences (gap in averages divided by the typical spread) are between {sd_lo:.3f} and {sd_hi:.3f}. The groups look alike on these measures. The formal balance test is part of the independent checks.

## What this cannot tell you

- Whether the e-mails are worth sending. There is no cost data, so nothing here is about profit.
- What happens after two weeks. The effect could fade or last; this test does not show it.
- Whether the same holds for other customers, other shops or other times. This is one test in one shop.
- Why the e-mails worked. The data show the size of the gap, not the reason.

## Limits

- One dataset, one two-week window.
- The visit and spend results and the new-customer comparison are not corrected for running several tests.
- The difference between new and existing customers was not fixed in the plan. It is descriptive.
- The headline arm was chosen after the results were seen (see `choices.md`).

## A next step

If you plan to send one of these e-mails again, run a new test that names its main question in advance. Include costs, so the result can speak to profit. If the new-customer pattern matters to you, make it the main question of that test.
"""
    return text


def step6_write(ctx: dict, verbose: bool = True) -> dict:
    design = ctx["design"]
    print("== Step 6: write outputs ==")
    print(f"seed: {SEED}")
    print(f"rows used: {ctx['rows']['n_used']} of {ctx['rows']['n_file']} (reason: no filter, merge or drop)")
    analysis = {
        "constants": {"ci_level": 95, "alpha": design["alpha"]},
        "design_echo": {k: design[k] for k in CONTRACT_KEYS["design_echo"]},
        "rows": ctx["rows"],
        "outcomes": ctx["outcomes"],
        "subgroup": ctx["subgroup"],
        "balance": ctx["balance"],
        "headline": {"outcome": design["primary_outcome"], "arm": headline_arm(design)},
    }
    out = ROOT / "results" / "analysis.json"
    print(f"{out.relative_to(ROOT)}: {'exists, replacing earlier output of this script' if out.exists() else 'new file'}")
    write_json(out, analysis)
    back = read_json(out)
    check_contract(back, design)
    print(f"read back {out.relative_to(ROOT)}: all contract keys present")
    print(f"headline: {back['headline']}")
    print(f"SHA-256 {out.relative_to(ROOT)}: {sha256_file(out)}")

    bal = pd.read_csv(ROOT / "results" / "balance.csv")
    sgcsv = pd.read_csv(ROOT / "results" / "subgroup_newbie.csv")
    wu = ROOT / "results" / "writeup.md"
    print(f"{wu.relative_to(ROOT)}: {'exists, replacing earlier output of this script' if wu.exists() else 'new file'}")
    wu.write_text(build_writeup(back, design, bal, sgcsv), encoding="utf-8")
    for f in sorted((ROOT / "results").iterdir()):
        print(f"SHA-256 {f.relative_to(ROOT)}: {sha256_file(f)}")
    return ctx


# ---------------------------------------------------------------- driver
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", type=int, required=True, choices=range(1, 7))
    a = ap.parse_args()
    np.random.seed(SEED)
    if a.step > MAX_STEP:
        print(f"step {a.step} is not written yet (highest step: {MAX_STEP}).", file=sys.stderr)
        return 1
    ctx = step1_load(verbose=(a.step == 1))
    if a.step >= 2:
        ctx = step2_rows(ctx, verbose=(a.step == 2))
    if a.step >= 3:
        ctx = step3_balance(ctx, verbose=(a.step == 3))
    if a.step >= 4:
        ctx = step4_effects(ctx, verbose=(a.step == 4))
    if a.step >= 5:
        ctx = step5_subgroup(ctx, verbose=(a.step == 5))
    if a.step >= 6:
        ctx = step6_write(ctx, verbose=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
