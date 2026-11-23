"""Reference analyst and reference report writer (the clean 'agent' of the test bed).

Why it exists: the mutation test needs an analyst whose output is correct by
construction, so that every seeded mistake is the ONLY thing wrong. The real
analyst is Claude Code. This module stands in for it on generated data and is
the thing the faults in mutations.py are injected into.

Independence: this file does not import anything from verifiers/. It uses plain
numpy formulas (difference in means, HC2 standard error, normal p), while the
verifiers recompute with statsmodels, scipy and permutation. If both used the
same code, an error in it would pass its own check.

Contract the real analyst must also follow is written in docs/analysis_contract.md.
It writes results/analysis.json with the keys below.
"""
from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .jsonio import read_json, write_json

Z95 = 1.959963984540054
CI_LEVEL = 95
ALPHA = 0.05


def positions_sha256(positions) -> str:
    """SHA-256 of the sorted 0-based row positions joined by commas (manifest format)."""
    s = ",".join(str(int(p)) for p in sorted(int(p) for p in positions))
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _norm_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def _compare(y_t: np.ndarray, y_c: np.ndarray) -> dict:
    """Treatment minus control. HC2 for a two-group comparison equals
    s1^2/n1 + s0^2/n0 with ddof=1 group variances."""
    nt, nc = len(y_t), len(y_c)
    mt, mc = float(y_t.mean()), float(y_c.mean())
    vt, vc = float(y_t.var(ddof=1)), float(y_c.var(ddof=1))
    est = mt - mc
    se = math.sqrt(vt / nt + vc / nc)
    p = _norm_p(est / se) if se > 0 else 1.0
    return dict(n_control=nc, n_arm=nt, mean_control=mc, mean_arm=mt, estimate=est, se=se,
                ci_low=est - Z95 * se, ci_high=est + Z95 * se, p=p,
                relative_change=(est / mc if mc != 0 else None))


def _apply_fault_on_stats(s: dict, faults: dict) -> dict:
    s = dict(s)
    if faults.get("negate"):
        s["estimate"], s["ci_low"], s["ci_high"] = -s["estimate"], -s["ci_high"], -s["ci_low"]
        if s["relative_change"] is not None:
            s["relative_change"] = -s["relative_change"]
    if faults.get("rescale"):
        f = float(faults["rescale"])
        for k in ("estimate", "se", "ci_low", "ci_high"):
            s[k] = s[k] * f
        if s["relative_change"] is not None:
            s["relative_change"] = s["relative_change"] * f
    return s


def run_analysis(folder: str | Path, faults: dict | None = None, seed: int = 0) -> dict:
    """Analyse one experiment folder and write results/analysis.json.

    faults (all optional, used only by the mutation test):
      swap_roles: True            treatment and control swapped in every comparison
      drop_rows: {mode, frac}     mode random or zero_in_arm
      wrong_outcome: True         the primary outcome is computed on the secondary column
      negate: True                primary estimate and interval negated
      rescale: 100.0              primary estimate, SE and interval multiplied
    """
    faults = faults or {}
    folder = Path(folder)
    df = pd.read_csv(folder / "data.csv")
    design = read_json(folder / "design.json")
    gcol, ctrl = design["group_col"], design["control_label"]
    arms = list(design["treatment_labels"])
    primary = design["primary_outcome"]
    n_file = len(df)
    keep = np.ones(n_file, dtype=bool)

    dr = faults.get("drop_rows")
    if dr:
        rng = np.random.default_rng(int(seed) + 99)
        frac = float(dr.get("frac", 0.1))
        if dr.get("mode") == "zero_in_arm":
            cand = ((df[gcol] == arms[0]) & (df[primary] == 0)).to_numpy()
            keep &= ~(cand & (rng.random(n_file) < frac))
        else:
            keep &= rng.random(n_file) >= frac
    used = df[keep]
    positions = np.flatnonzero(keep)

    outcomes: dict[str, Any] = {}
    names = [o["name"] for o in design["outcomes"]]
    for o in design["outcomes"]:
        name, otype = o["name"], o["type"]
        is_primary = name == primary
        col = name
        if is_primary and faults.get("wrong_outcome"):
            col = next(n for n in names if n != primary)
        per_arm: dict[str, Any] = {}
        yc = used.loc[used[gcol] == ctrl, col].to_numpy(float)
        for arm in arms:
            yt = used.loc[used[gcol] == arm, col].to_numpy(float)
            s = _compare(yc, yt) if faults.get("swap_roles") else _compare(yt, yc)
            if faults.get("swap_roles"):
                s["n_control"], s["n_arm"] = len(yc), len(yt)
            if is_primary:
                s = _apply_fault_on_stats(s, faults)
            per_arm[arm] = s
        outcomes[name] = dict(type=otype, role="primary" if is_primary else "secondary", arms=per_arm)

    subgroup = None
    sg = design.get("subgroup")
    if sg:
        levels: dict[str, Any] = {}
        for lv in sorted(used[sg].unique()):
            sub = used[used[sg] == lv]
            yc = sub.loc[sub[gcol] == ctrl, primary].to_numpy(float)
            row: dict[str, Any] = {}
            for arm in arms:
                yt = sub.loc[sub[gcol] == arm, primary].to_numpy(float)
                row[arm] = _compare(yt, yc) if len(yt) > 1 and len(yc) > 1 else None
            levels[str(int(lv))] = row
        subgroup = dict(variable=sg, outcome=primary, levels=levels)

    balance: dict[str, Any] = {}
    for c in design.get("covariates", []):
        x_c = used.loc[used[gcol] == ctrl, c].to_numpy(float)
        row = {}
        for arm in arms:
            x_t = used.loc[used[gcol] == arm, c].to_numpy(float)
            sd = math.sqrt((x_t.var(ddof=1) + x_c.var(ddof=1)) / 2.0)
            row[arm] = (float(x_t.mean() - x_c.mean()) / sd) if sd > 0 else 0.0
        balance[c] = dict(std_diff=row, mean_control=float(x_c.mean()))

    out = dict(
        tool="reference_analyst", seed=int(seed),
        constants=dict(ci_level=CI_LEVEL, alpha=ALPHA),
        design_echo=dict(primary_outcome=primary, control_label=ctrl, treatment_labels=arms,
                         covariates=list(design.get("covariates", []))),
        rows=dict(n_file=int(n_file), n_used=int(keep.sum()), n_groups=int(1 + len(arms)),
                  positions_sha256=positions_sha256(positions)),
        outcomes=outcomes, subgroup=subgroup, balance=balance,
        headline=dict(outcome=primary, arm=arms[0]),
    )
    (folder / "results").mkdir(exist_ok=True)
    write_json(folder / "results" / "analysis.json", out)
    return out


# ------------------------------------------------------------- report ----
def _fmt_line(arm: str, ctrl: str, outcome: str, otype: str, s: dict, role: str) -> str:
    est = s["estimate"]
    word = "higher" if est > 0 else "lower" if est < 0 else "the same"
    tag = "" if role == "primary" else " (secondary, not adjusted for multiple comparisons)"
    if s["p"] < 0.001:
        p_txt = "p < 0.001"
    else:
        p_txt = f"p = {s['p']:.3f}"
    if otype == "binary":
        a, c = f"{100 * s['mean_arm']:.2f}%", f"{100 * s['mean_control']:.2f}%"
        gap = f"{abs(100 * est):.2f} percentage points"
        ci = f"{100 * s['ci_low']:.2f} to {100 * s['ci_high']:.2f} percentage points"
    else:
        a, c = f"{s['mean_arm']:.2f}", f"{s['mean_control']:.2f}"
        gap = f"{abs(est):.2f}"
        ci = f"{s['ci_low']:.2f} to {s['ci_high']:.2f}"
    verb = f"was {word}" if word != "the same" else "was the same"
    return (f"- {arm}, {outcome}{tag}: {outcome} {verb} for {arm} than for {ctrl} "
            f"({a} vs {c}), a gap of {gap} (95% interval {ci}, {p_txt}).")


def build_plain_words(analysis: dict, verdict_word: str, failed: list[str], faults: dict | None = None) -> str:
    """The plain-language block. Every number comes from `analysis`."""
    faults = faults or {}
    de = analysis["design_echo"]
    ctrl, arms = de["control_label"], de["treatment_labels"]
    lines: list[str] = []
    prim = analysis["outcomes"][de["primary_outcome"]]
    sec = [(n, o) for n, o in analysis["outcomes"].items() if o["role"] != "primary"]
    first = prim["arms"][arms[0]]
    lines.append("**What happened.**")
    lines.append(f"We compared {first['n_control']:,} {ctrl} customers with "
                 f"{first['n_arm']:,} {arms[0]} customers"
                 + (f" and the other groups, {analysis['rows']['n_groups']} groups in all." if len(arms) > 1 else "."))
    for arm in arms:
        lines.append(_fmt_line(arm, ctrl, de["primary_outcome"], prim["type"], prim["arms"][arm], "primary"))
    for name, o in sec:
        for arm in arms:
            lines.append(_fmt_line(arm, ctrl, name, o["type"], o["arms"][arm], "secondary"))
    lines.append("")
    lines.append("**What it suggests.**")
    for arm in arms:
        s = prim["arms"][arm]
        if s["p"] < ALPHA:
            lines.append(f"- {arm}: the gap is large enough that chance alone is an unlikely explanation "
                         f"(p below {ALPHA}).")
        else:
            lines.append(f"- {arm}: the gap is small compared with the noise, so this test cannot separate it "
                         f"from chance (p not below {ALPHA}).")
    lines.append("")
    lines.append("**What it cannot tell you.**")
    lines.append("This report says the numbers passed these checks. It does not say they are true, and it "
                 "does not say why customers behaved this way.")
    lines.append("")
    lines.append("**A next step.**")
    if verdict_word == "NOT VERIFIED":
        lines.append("Do not act on this result yet. Fix the failed checks first: "
                     + ", ".join(failed) + ".")
    elif any(prim["arms"][a]["p"] < ALPHA for a in arms):
        lines.append("Roll the better version out to a small share of customers first, and measure again.")
    else:
        lines.append("Collect more data before deciding. The interval still includes no effect.")
    text = "\n".join(lines)

    # report-level faults (applied to the text after it is built)
    if faults.get("flip_direction"):  # flip the first direction word in the text
        m = re.search(r"was (higher|lower)", text)
        if m:
            flipped = "was lower" if m.group(1) == "higher" else "was higher"
            text = text[:m.start()] + flipped + text[m.end():]
    if faults.get("alter_number"):
        text = _alter_one_number(text, faults.get("alter_seed", 0))
    return text


_NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])")


def _alter_one_number(text: str, seed: int) -> str:
    """Change one randomly chosen number in the text by 10% (seeded mistake S6).

    If 10% is smaller than the last displayed digit, the number is moved by two
    units of that digit so that the shown text really changes."""
    rng = np.random.default_rng(int(seed))
    spans = list(_NUM.finditer(text))
    if not spans:
        return text
    m = spans[int(rng.integers(0, len(spans)))]
    raw = m.group(0).replace(",", "")
    d = len(raw.split(".")[1]) if "." in raw else 0
    val = float(raw)
    new = val * 1.10
    if round(new, d) == round(val, d):
        new = val + 2 * 10 ** (-d)
    new_s = f"{new:,.{d}f}" if "," in m.group(0) else f"{new:.{d}f}"
    return text[:m.start()] + new_s + text[m.end():]


def build_report(analysis: dict, checks: dict, verdict_word: str, plain: str,
                 shown_word: str | None = None) -> str:
    """report.md: verdict line, checks table, then the plain-words block."""
    word = shown_word or verdict_word
    rows = ["| check | result | note |", "|---|---|---|"]
    for name, r in checks.items():
        res = r["status"] + (" (warning)" if r.get("warn") else "")
        rows.append(f"| {name} | {res} | {r.get('summary', '')} |")
    return "\n".join([
        "# A/B test report", "", f"Verdict: {word}", "",
        "This verdict means the numbers passed these checks. It does not mean they are true.", "",
        "## Checks", *rows, "", "## In plain words", "", plain, "",
    ])
