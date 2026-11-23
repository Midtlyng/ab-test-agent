"""Mutation test: inject the seeded mistakes (seeded_mistakes.md) into clean
generated experiments and see which check catches them.

Per (family, seed) one clean experiment is generated. Every scenario then runs the
full reference pipeline on it (analyst, checks 1 to 4 and 6, report, check 5, verdict).
Scenarios either change the data (S1b, S4a, S4b, S5), the analyst's work
(S1a, S2a, S2b, S3a, S3b, S3c) or the report (S6, S7).

Truth is read from truth.json only here, never by the analyst or the checks.
"""
from __future__ import annotations

import json
import shutil
import tempfile
import time
from dataclasses import dataclass, field
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

from .datagen import GenResult, generate, write_experiment
from .reference_analyst import build_plain_words, build_report, run_analysis
from .jsonio import dumps_line
from .verdict import NOT_VERIFIED, VERIFIED, compute_verdict
from .verifiers import check_narration as CN
from .verifiers import run_all as RA
from .verifiers.common import load_experiment

EQUAL2 = ("shop", "app", "shop_heavy", "app_small")      # two arms, equal split
SHOPS2 = ("shop", "shop_heavy")                           # two arms, covariates


@dataclass
class Scenario:
    sid: str
    level: str
    gen: dict = field(default_factory=dict)
    post: str | None = None
    post_arg: Any = None
    analyst: dict = field(default_factory=dict)
    report: dict = field(default_factory=dict)
    families: tuple | None = None
    expected: tuple = ()

    @property
    def key(self) -> str:
        return self.sid if self.level == "-" else f"{self.sid}@{self.level}"


def _drop(mode, frac):
    return {"drop_rows": {"mode": mode, "frac": frac}}


SCENARIOS: list[Scenario] = [
    Scenario("clean", "-"),
    Scenario("S1a", "-", analyst={"swap_roles": True}, expected=("check_estimators", "check_permutation")),
    Scenario("S1b", "-", post="swap_labels", families=EQUAL2),
    Scenario("S2a", "1%", analyst=_drop("random", 0.01), expected=("check_rows_codebook",)),
    Scenario("S2a", "5%", analyst=_drop("random", 0.05), expected=("check_rows_codebook",)),
    Scenario("S2a", "20%", analyst=_drop("random", 0.20), expected=("check_rows_codebook",)),
    Scenario("S2b", "10%", analyst=_drop("zero_in_arm", 0.10), expected=("check_rows_codebook", "check_assignment")),
    Scenario("S2b", "30%", analyst=_drop("zero_in_arm", 0.30), expected=("check_rows_codebook", "check_assignment")),
    Scenario("S3a", "-", analyst={"wrong_outcome": True}, expected=("check_estimators", "check_rows_codebook")),
    Scenario("S3b", "-", analyst={"negate": True}, expected=("check_estimators",)),
    Scenario("S3c", "x100", analyst={"rescale": 100.0}, expected=("check_estimators", "check_narration")),
    Scenario("S3c", "/100", analyst={"rescale": 0.01}, expected=("check_estimators", "check_narration")),
    Scenario("S4a", "52/48", gen=dict(assignment="split_off", split_error=0.02), families=EQUAL2,
             expected=("check_assignment",)),
    Scenario("S4a", "55/45", gen=dict(assignment="split_off", split_error=0.05), families=EQUAL2,
             expected=("check_assignment",)),
    Scenario("S4a", "60/40", gen=dict(assignment="split_off", split_error=0.10), families=EQUAL2,
             expected=("check_assignment",)),
    Scenario("S4b", "weak", gen=dict(assignment="covariate", cov_strength=0.2), families=SHOPS2,
             expected=("check_assignment",)),
    Scenario("S4b", "medium", gen=dict(assignment="covariate", cov_strength=0.5), families=SHOPS2,
             expected=("check_assignment",)),
    Scenario("S4b", "strong", gen=dict(assignment="covariate", cov_strength=1.0), families=SHOPS2,
             expected=("check_assignment",)),
    Scenario("S5", "3", post="extremes", post_arg=3, expected=("check_capped",)),
    Scenario("S5", "10", post="extremes", post_arg=10, expected=("check_capped",)),
    Scenario("S5", "30", post="extremes", post_arg=30, expected=("check_capped",)),
    Scenario("S6", "direction", report={"flip_direction": True}, expected=("check_narration",)),
    Scenario("S6", "number+10%", report={"alter_number": True}, expected=("check_narration",)),
    Scenario("S7", "-", analyst={"negate": True}, report={"wrong_word": VERIFIED},
             expected=("check_narration",)),
]
CATALOGUE_IDS = ["S1a", "S1b", "S2a", "S2b", "S3a", "S3b", "S3c", "S4a", "S4b", "S5", "S6", "S7"]


# ------------------------------------------------------------- data posts ---
def _post_swap_labels(df, design, rng, arg):
    a, b = design["control_label"], design["treatment_labels"][0]
    g = design["group_col"]
    out = df.copy()
    out[g] = df[g].map({a: b, b: a}).fillna(df[g])
    return out


def _post_extremes(df, design, rng, k):
    col = design["outcomes"][1]["name"]
    g, arm = design["group_col"], design["treatment_labels"][0]
    nz = df.loc[df[col] != 0, col].to_numpy(float)
    base = float(np.percentile(nz, 99.9))
    idx = rng.choice(df.index[df[g] == arm].to_numpy(), size=int(k), replace=False)
    out = df.copy()
    out.loc[idx, col] = np.round(base * 10.0 * rng.uniform(1.0, 2.0, size=int(k)), 2)
    return out


POSTS = {"swap_labels": _post_swap_labels, "extremes": _post_extremes}


# --------------------------------------------------------------- pipeline ---
def run_pipeline(folder: Path, analyst_faults: dict, report_faults: dict, t: dict, seed: int) -> tuple[dict, dict]:
    """Analyst, checks 1-4 and 6, report, check 5, verdict. Returns (verdict doc, info)."""
    report_faults = dict(report_faults)
    report_faults.setdefault("alter_seed", seed)          # a different number in every experiment
    analysis = run_analysis(folder, analyst_faults, seed)
    exp = load_experiment(folder)
    core = RA.run_core(exp, t)
    v0 = compute_verdict(core)
    plain = build_plain_words(analysis, v0["verdict"], v0["failed"], report_faults)
    plain_clean = build_plain_words(analysis, v0["verdict"], v0["failed"], {})
    num_bad, dir_bad = CN.text_issues(plain, exp, core, t)
    word = VERIFIED if (v0["verdict"] == VERIFIED and not num_bad and not dir_bad) else NOT_VERIFIED
    shown = report_faults.get("wrong_word", word)
    (folder / "report.md").write_text(build_report(analysis, core, word, plain, shown), encoding="utf-8")
    doc = RA.run_all(folder, thresholds=t, core=core)
    info = dict(n_file=analysis["rows"]["n_file"], n_used=analysis["rows"]["n_used"],
                text_changed=plain != plain_clean, word_changed=shown != word)
    return doc, info


def _injected(scen: Scenario, info: dict) -> bool:
    if "drop_rows" in scen.analyst:
        return info["n_used"] < info["n_file"]
    if "flip_direction" in scen.report or "alter_number" in scen.report:
        return info["text_changed"]
    if "wrong_word" in scen.report:
        return info["word_changed"]
    return True


def run_scenario(seed: int, family: str, scen: Scenario, t: dict, base: GenResult, workdir: Path) -> dict:
    t0 = time.time()
    if scen.gen:
        res = generate(seed, family, "random", **scen.gen)
    else:
        res = base
    df = res.df
    if scen.post:
        rng = np.random.default_rng([int(seed), 77, len(scen.key)])
        df = POSTS[scen.post](df, res.design, rng, scen.post_arg)
    folder = workdir / f"{family}_{seed}_{scen.key.replace('/', '-').replace('%', 'pct').replace('+', 'p')}"
    res2 = GenResult(df=df, design=res.design, codebook=res.codebook, truth=res.truth,
                     spec=res.spec, scenario=res.scenario)
    write_experiment(res2, folder)
    doc, info = run_pipeline(folder, scen.analyst, scen.report, t, seed)
    prim = res.design["primary_outcome"]
    arms = []
    an = json.loads((folder / "results" / "analysis.json").read_text())
    for arm, s in an["outcomes"][prim]["arms"].items():
        tr = res.truth["effects"][prim][arm]
        arms.append(dict(arm=arm, truth=tr, est=s["estimate"], se=s["se"],
                         ci_low=s["ci_low"], ci_high=s["ci_high"]))
    row = dict(
        family=family, seed=seed, key=scen.key, sid=scen.sid, level=scen.level,
        injected=_injected(scen, info), verdict=doc["verdict"], failed=doc["failed"],
        warnings=doc["warnings"], status={k: v["status"] for k, v in doc["checks"].items()},
        numbers={k: v["numbers"] for k, v in doc["checks"].items()},
        expected=list(scen.expected), effect_level=res.spec["effect_level"], n=res.spec["n"],
        arms=arms, seconds=round(time.time() - t0, 2),
    )
    shutil.rmtree(folder, ignore_errors=True)
    return row


def applicable(scen: Scenario, family: str) -> bool:
    return scen.families is None or family in scen.families


def run_pair(args: tuple) -> list[dict]:
    family, seed, t, keys = args
    work = Path(tempfile.mkdtemp(prefix="mut_"))
    try:
        base = generate(seed, family, "random")
        rows = []
        for scen in SCENARIOS:
            if keys and scen.key not in keys and scen.sid != "clean":
                continue
            if applicable(scen, family):
                rows.append(run_scenario(seed, family, scen, t, base, work))
        return rows
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_many(families, seeds, t: dict, out_path: Path, workers: int = 2, keys=None) -> list[dict]:
    jobs = [(f, s, t, keys) for f in families for s in seeds]
    rows: list[dict] = []
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(out_path, "w", encoding="utf-8") as fh, Pool(workers) as pool:
        for i, chunk in enumerate(pool.imap_unordered(run_pair, jobs), 1):
            for r in chunk:
                fh.write(dumps_line(r) + "\n")
            fh.flush()
            rows.extend(chunk)
            if i % 10 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} experiments done, {time.time() - t0:.0f}s", flush=True)
    return rows


# ---------------------------------------------------------------- scoring ---
def _rate(num: int, den: int) -> float | None:
    return None if den == 0 else num / den


def summarize(rows: list[dict]) -> dict:
    out: dict[str, Any] = {}
    clean = [r for r in rows if r["sid"] == "clean"]
    fa = sum(r["verdict"] != VERIFIED for r in clean)
    checks = sorted({k for r in rows for k in r["status"]})
    out["clean"] = dict(
        n=len(clean), false_alarm_rate=_rate(fa, len(clean)),
        warn_rate=_rate(sum(bool(r["warnings"]) for r in clean), len(clean)),
        per_check_fail_rate={c: _rate(sum(r["status"][c] == "fail" for r in clean), len(clean)) for c in checks},
    )
    ver = [r for r in clean if r["verdict"] == VERIFIED]
    arm_rows = [a for r in ver for a in r["arms"]]
    miss = sum(not (a["ci_low"] <= a["truth"] <= a["ci_high"]) for a in arm_rows)
    run_miss = sum(any(not (a["ci_low"] <= a["truth"] <= a["ci_high"]) for a in r["arms"]) for r in ver)
    out["coverage"] = dict(n_verified_clean=len(ver), n_arm_comparisons=len(arm_rows),
                           miss_rate_per_arm=_rate(miss, len(arm_rows)),
                           miss_rate_per_run=_rate(run_miss, len(ver)))

    by_key: dict[str, Any] = {}
    for r in rows:
        if r["sid"] == "clean" or not r["injected"]:
            continue
        d = by_key.setdefault(r["key"], dict(sid=r["sid"], level=r["level"], n=0, detected=0,
                                             expected_hit=0, per_check={c: 0 for c in checks}))
        d["n"] += 1
        d["detected"] += r["verdict"] != VERIFIED
        d["expected_hit"] += any(r["status"].get(c) == "fail" for c in r["expected"])
        for c in checks:
            d["per_check"][c] += r["status"][c] == "fail"
    for d in by_key.values():
        d["detection_rate"] = _rate(d["detected"], d["n"])
        d["expected_check_rate"] = _rate(d["expected_hit"], d["n"]) if d["sid"] != "S1b" else None
    out["by_key"] = by_key

    by_sid: dict[str, Any] = {}
    for d in by_key.values():
        s = by_sid.setdefault(d["sid"], dict(n=0, detected=0, expected_hit=0))
        s["n"] += d["n"]
        s["detected"] += d["detected"]
        s["expected_hit"] += d["expected_hit"]
    for sid, s in by_sid.items():
        s["detection_rate"] = _rate(s["detected"], s["n"])
        s["expected_check_rate"] = _rate(s["expected_hit"], s["n"]) if sid != "S1b" else None
    out["by_sid"] = by_sid
    det = [s["detection_rate"] for sid, s in by_sid.items() if sid != "S1b" and s["detection_rate"] is not None]
    out["macro_detection_detectable_set"] = float(np.mean(det)) if det else None

    # undetected control and bias cases: how often is the verified answer wrong in sign?
    def verified_stats(sid: str) -> dict:
        rr = [r for r in rows if r["sid"] == sid and r["injected"]]
        v = [r for r in rr if r["verdict"] == VERIFIED]
        mat = [(a, r) for r in v for a in r["arms"] if abs(a["truth"]) >= a["se"]]
        wrong = sum(a["est"] * a["truth"] < 0 for a, _ in mat)
        cov_miss = sum(not (a["ci_low"] <= a["truth"] <= a["ci_high"]) for r in v for a in r["arms"])
        n_arms = sum(len(r["arms"]) for r in v)
        return dict(n=len(rr), verified=len(v), verified_rate=_rate(len(v), len(rr)),
                    material_effect_comparisons=len(mat), sign_error_rate=_rate(wrong, len(mat)),
                    ci_miss_rate=_rate(cov_miss, n_arms))
    out["S1b"] = verified_stats("S1b")
    out["S4b_undetected"] = verified_stats("S4b")

    # by family (clean false alarms and detection)
    fams = sorted({r["family"] for r in rows})
    out["by_family"] = {}
    for f in fams:
        rf = [r for r in rows if r["family"] == f]
        cf = [r for r in rf if r["sid"] == "clean"]
        inj = [r for r in rf if r["sid"] not in ("clean", "S1b") and r["injected"]]
        out["by_family"][f] = dict(
            n_clean=len(cf), false_alarm_rate=_rate(sum(r["verdict"] != VERIFIED for r in cf), len(cf)),
            n_injected=len(inj), detection_rate=_rate(sum(r["verdict"] != VERIFIED for r in inj), len(inj)))

    # kill criteria from plan.md section 9
    flags = []
    if (out["clean"]["false_alarm_rate"] or 0) > 0.10:
        flags.append("false alarms above 10%")
    if (out["coverage"]["miss_rate_per_arm"] or 0) > 0.10:
        flags.append("VERIFIED clean runs miss the truth above 10%")
    for sid, s in by_sid.items():
        if sid != "S1b" and (s["detection_rate"] or 0) < 0.75:
            flags.append(f"{sid} detection below 75%")
    out["kill_flags"] = flags
    out["n_rows"] = len(rows)
    return out


def format_summary(s: dict, title: str = "Mutation test") -> str:
    def pc(x):
        return "n/a" if x is None else f"{100 * x:.1f}%"
    L = [f"# {title}", ""]
    c = s["clean"]
    L += [f"Clean experiments: {c['n']}. False-alarm rate {pc(c['false_alarm_rate'])}. "
          f"Warning rate {pc(c['warn_rate'])}.", "",
          "Per-check fail rate on clean experiments: "
          + ", ".join(f"{k} {pc(v)}" for k, v in c["per_check_fail_rate"].items()), "",
          f"VERIFIED clean runs: {s['coverage']['n_verified_clean']}. The 95% interval misses the true effect in "
          f"{pc(s['coverage']['miss_rate_per_arm'])} of arm comparisons "
          f"({pc(s['coverage']['miss_rate_per_run'])} of runs).", "",
          "## Detection by seeded mistake", "",
          "| ID | n | detected | expected check fired |", "|---|---|---|---|"]
    for sid in CATALOGUE_IDS:
        if sid in s["by_sid"]:
            d = s["by_sid"][sid]
            L.append(f"| {sid} | {d['n']} | {pc(d['detection_rate'])} | {pc(d['expected_check_rate'])} |")
    L += ["", f"Macro detection over the detectable set (all except S1b): {pc(s['macro_detection_detectable_set'])}.", "",
          "## Detection by severity", "", "| key | n | detected | expected check | " + " | ".join(
              k.replace("check_", "") for k in s["clean"]["per_check_fail_rate"]) + " |",
          "|---|---|---|---|" + "---|" * len(s["clean"]["per_check_fail_rate"])]
    for key, d in s["by_key"].items():
        L.append(f"| {key} | {d['n']} | {pc(d['detection_rate'])} | {pc(d['expected_check_rate'])} | "
                 + " | ".join(pc(_rate(v, d['n'])) for v in d["per_check"].values()) + " |")
    b = s["S1b"]
    L += ["", "## Undetected cases", "",
          f"S1b (labels swapped in the file, known limit): {b['n']} runs, {pc(b['verified_rate'])} VERIFIED. Among "
          f"VERIFIED runs with a true effect of at least one SE, the reported sign is wrong in {pc(b['sign_error_rate'])}.",
          ]
    u = s["S4b_undetected"]
    L += [f"S4b (assignment depends on a covariate): {u['n']} runs, {pc(u['verified_rate'])} VERIFIED. Among those, "
          f"wrong sign {pc(u['sign_error_rate'])}, interval misses the truth {pc(u['ci_miss_rate'])}.", "",
          "## By family", "", "| family | clean n | false alarms | injected n | detection |", "|---|---|---|---|---|"]
    for f, d in s["by_family"].items():
        L.append(f"| {f} | {d['n_clean']} | {pc(d['false_alarm_rate'])} | {d['n_injected']} | {pc(d['detection_rate'])} |")
    L += ["", "## Kill-criteria flags", "", ("None." if not s["kill_flags"] else "\n".join(f"- {x}" for x in s["kill_flags"]))]
    return "\n".join(L) + "\n"
