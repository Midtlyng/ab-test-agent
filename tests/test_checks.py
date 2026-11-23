"""Each check: a known answer, and a case where it must fail."""
import json
import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from helpers import exp_of, make, pipeline, tiny_experiment
from my_analysis.jsonio import write_json
from my_analysis.reference_analyst import run_analysis
from my_analysis.verdict import compute_verdict
from my_analysis.verifiers import (check_assignment, check_capped, check_estimators, check_narration,
                                   check_permutation, check_rows_codebook)
from my_analysis.verifiers.common import load_thresholds

T = load_thresholds()


def analysed(folder, faults=None):
    run_analysis(folder, faults or {}, 0)
    return exp_of(folder)


# ------------------------------------------------------------ check 1 ----
def _counts_experiment(tmp_path, n_c, n_t):
    return tiny_experiment(tmp_path, [1.0] * n_t, [0.0] * n_c, name=f"c{n_c}_{n_t}")


def test_srm_known_answer(tmp_path):
    exp = exp_of(_counts_experiment(tmp_path, 4860, 5140))
    r = check_assignment.run(exp, T)
    expected = stats.chisquare([4860, 5140]).pvalue          # about 0.005
    assert r["numbers"]["srm_p"] == pytest.approx(expected)
    assert r["status"] == "pass" and r["warn"]               # warning band, does not fail


def test_srm_fails_when_split_is_off(tmp_path):
    r = check_assignment.run(exp_of(_counts_experiment(tmp_path, 4800, 5200)), T)
    assert r["status"] == "fail"


def test_srm_passes_when_balanced(tmp_path):
    r = check_assignment.run(exp_of(_counts_experiment(tmp_path, 5000, 5000)), T)
    assert r["status"] == "pass" and not r["warn"]


def test_balance_fails_when_assignment_depends_on_covariate(tmp_path):
    folder, _ = make(tmp_path, "cov", n=4000, assignment="covariate", cov_strength=1.0)
    r = check_assignment.run(exp_of(folder), T)
    assert r["status"] == "fail" and r["numbers"]["balance_p"] < 0.001


def test_balance_passes_under_random_assignment(tmp_path):
    ps = []
    for s in range(30):
        folder, _ = make(tmp_path, f"r{s}", seed=s, n=2000)
        ps.append(check_assignment.run(exp_of(folder), T)["numbers"]["balance_p"])
    assert min(ps) > 0.0005 and 0.2 < np.mean(ps) < 0.8       # roughly uniform


def test_balance_not_applicable_without_covariates(tmp_path):
    folder, _ = make(tmp_path, "app", family="app", n=2000)
    r = check_assignment.run(exp_of(folder), T)
    assert "balance_p" not in r["numbers"] and r["status"] == "pass"


def test_balance_statistic_matches_hotelling_form(tmp_path):
    """For two groups the omnibus statistic equals n_t n_c / N x d' S^-1 d."""
    folder, res = make(tmp_path, "h", n=3000)
    df = res.df
    covs = res.design["covariates"]
    X, g = df[covs].to_numpy(float), (df.group == "email").to_numpy()
    d = X[g].mean(0) - X[~g].mean(0)
    S = np.cov(X, rowvar=False)
    want = g.sum() * (~g).sum() / len(df) * d @ np.linalg.inv(S) @ d
    assert check_assignment.run(exp_of(folder), T)["numbers"]["balance_stat"] == pytest.approx(want, rel=1e-6)


# ------------------------------------------------------------ check 2 ----
def test_estimators_known_answer_and_pass(tmp_path):
    folder = tiny_experiment(tmp_path, [3, 4, 5, 6], [1, 2, 3, 4])
    r = check_estimators.run(analysed(folder), T)
    row = r["details"]["rows"][0]
    assert row["estimate"] == pytest.approx(2.0) and r["status"] == "pass"
    # HC2 for two groups = s1^2/n1 + s0^2/n0 with ddof 1
    assert row["se"] == pytest.approx(math.sqrt(np.var([3, 4, 5, 6], ddof=1) / 4 + np.var([1, 2, 3, 4], ddof=1) / 4))


@pytest.mark.parametrize("fault", [{"negate": True}, {"rescale": 100.0}, {"swap_roles": True},
                                   {"wrong_outcome": True}, {"drop_rows": {"mode": "random", "frac": 0.1}}])
def test_estimators_fail_when_analyst_number_is_wrong(tmp_path, fault):
    folder, _ = make(tmp_path, "e", n=3000)
    assert check_estimators.run(analysed(folder, fault), T)["status"] == "fail"


def test_estimators_fail_when_covariates_change_the_answer(tmp_path):
    folder, _ = make(tmp_path, "c", n=6000, effect="null", assignment="covariate", cov_strength=1.5)
    r = check_estimators.run(analysed(folder), T)
    assert r["numbers"]["worst_estimator_gap_se"] > 0.4          # the two estimators disagree visibly


def test_estimators_fail_when_difference_in_means_is_confounded(tmp_path):
    """Treatment goes to high-x units and y depends on x; the true effect is 0. The difference in means is far
    from zero, the Lin estimator is near zero, so the gap is several SE and the check must fail."""
    rng = np.random.default_rng(8)
    n = 4000
    x = rng.standard_normal(n)
    d = rng.random(n) < 1 / (1 + np.exp(-2 * x))
    y = 3 * x + rng.standard_normal(n)
    df = pd.DataFrame({"id": np.arange(n), "group": np.where(d, "treat", "control"), "x": x, "y": y})
    folder = tmp_path / "conf"
    folder.mkdir()
    df.to_csv(folder / "data.csv", index=False)
    write_json(folder / "design.json", {"data_file": "data.csv", "id_col": "id", "group_col": "group",
               "control_label": "control", "treatment_labels": ["treat"], "intended_split": None,
               "outcomes": [{"name": "y", "type": "numeric"}], "primary_outcome": "y",
               "covariates": ["x"], "subgroup": None, "alpha": 0.05})
    write_json(folder / "codebook.json", {"columns": {"id": {}, "group": {}, "x": {}, "y": {}}})
    r = check_estimators.run(analysed(folder), T)
    row = r["details"]["rows"][0]
    assert abs(row["lin_estimate"]) < 0.2 and abs(row["estimate"]) > 2
    assert r["status"] == "fail" and r["numbers"]["worst_estimator_gap_se"] > 3


def test_estimators_fail_without_analysis_file(tmp_path):
    folder, _ = make(tmp_path, "n")
    assert check_estimators.run(exp_of(folder), T)["status"] == "fail"


# ------------------------------------------------------------ check 3 ----
def test_permutation_known_answer_numeric_and_binary_paths():
    rng = np.random.default_rng(0)
    exact = 2 / 20                                              # 2 of the 20 splits are as extreme
    for yt, yc in [(np.array([2.0, 2, 2]), np.zeros(3)), (np.ones(3), np.zeros(3))]:
        p = check_permutation.perm_p(yt, yc, 20000, rng)
        assert abs(p - exact) < 0.015


def test_permutation_p_is_never_zero():
    rng = np.random.default_rng(1)
    for yt, yc in [(np.full(200, 5.0), np.zeros(200)), (np.ones(200), np.zeros(200))]:
        assert check_permutation.perm_p(yt, yc, 1000, rng) == pytest.approx(1 / 1001)


def test_permutation_agrees_on_clean_and_fails_when_analyst_p_is_on_the_wrong_side(tmp_path):
    folder, _ = make(tmp_path, "p", n=3000, effect="medium")
    exp = analysed(folder)
    assert check_permutation.run(exp, T)["status"] == "pass"
    ap = folder / "results" / "analysis.json"
    a = json.loads(ap.read_text())
    s = a["outcomes"]["spend"]["arms"]["email"]
    s["p"] = 0.5 if s["p"] < 0.05 else 0.001                      # other side of alpha
    write_json(ap, a)
    assert check_permutation.run(exp_of(folder), T)["status"] == "fail"


def _edit_analysis(folder, outcome, arm, **changes):
    ap = folder / "results" / "analysis.json"
    a = json.loads(ap.read_text())
    a["outcomes"][outcome]["arms"][arm].update(changes)
    write_json(ap, a)


def test_permutation_fails_when_p_does_not_follow_from_estimate_and_se(tmp_path):
    """Isolated: the new p stays on the same side of alpha as the permutation p, so only the
    consistency rule (p must follow from the analyst's own estimate and SE) can fail."""
    for seed in range(60):
        folder, _ = make(tmp_path, f"q{seed}", seed=seed, n=3000, effect="null")
        analysed(folder)
        p0 = json.loads((folder / "results" / "analysis.json").read_text())["outcomes"]["conversion"]["arms"]["email"]["p"]
        if 0.3 < p0 < 0.7:
            break
    else:
        pytest.skip("no suitable seed")
    assert check_permutation.run(exp_of(folder), T)["status"] == "pass"
    _edit_analysis(folder, "conversion", "email", p=0.99)
    r = check_permutation.run(exp_of(folder), T)
    assert r["status"] == "fail" and "does not follow" in r["summary"] and "permutation p" not in r["summary"]


def test_permutation_border_margin_lets_borderline_flips_pass(tmp_path):
    """Put alpha between the permutation p and the analyst's p, 0.004 apart. Margin 0 fails, margin 0.005 passes."""
    folder, _ = make(tmp_path, "m", n=3000, effect="null")
    analysed(folder)
    p_perm = check_permutation.run(exp_of(folder), T)["details"]["rows"][0]["p_perm"]
    p_an = p_perm + 0.004
    se = json.loads((folder / "results" / "analysis.json").read_text())["outcomes"]["conversion"]["arms"]["email"]["se"]
    _edit_analysis(folder, "conversion", "email", p=p_an, estimate=float(stats.norm.isf(p_an / 2)) * se)
    t = dict(T, alpha=p_perm + 0.002)
    # only look at the first comparison (conversion/email); the other outcomes are untouched and agree
    r0 = check_permutation.run(exp_of(folder), dict(t, perm_border_margin=0.0))
    r1 = check_permutation.run(exp_of(folder), dict(t, perm_border_margin=0.005))
    first = [row for row in r0["details"]["rows"] if row["outcome"] == "conversion"][0]
    assert first["p_perm"] < t["alpha"] <= first["p_analyst"]
    assert "conversion/email: permutation p" in r0["summary"] or any("conversion/email" in f for f in r0["details"]["failed"])
    assert not any("conversion/email: permutation p" in f for f in r1["details"].get("failed", []))


# ------------------------------------------------------------ check 4 ----
def test_rows_pass_on_clean_data(tmp_path):
    folder, _ = make(tmp_path, "r")
    assert check_rows_codebook.run(analysed(folder), T)["status"] == "pass"


@pytest.mark.parametrize("fault", [{"drop_rows": {"mode": "random", "frac": 0.01}},
                                   {"drop_rows": {"mode": "zero_in_arm", "frac": 0.1}}])
def test_rows_fail_when_rows_are_dropped(tmp_path, fault):
    folder, _ = make(tmp_path, "d")
    assert check_rows_codebook.run(analysed(folder, fault), T)["status"] == "fail"


def test_rows_fail_on_duplicate_ids_bad_levels_missing_values_and_extra_columns(tmp_path):
    folder, _ = make(tmp_path, "x")
    run_analysis(folder, {}, 0)
    base = pd.read_csv(folder / "data.csv")

    def broken(mutate):
        df = base.copy()
        mutate(df)
        df.to_csv(folder / "data.csv", index=False)
        a = json.loads((folder / "results" / "analysis.json").read_text())
        # make the manifest match the new file so only the tested defect remains
        from my_analysis.reference_analyst import positions_sha256
        a["rows"].update(n_file=len(df), n_used=len(df), positions_sha256=positions_sha256(range(len(df))))
        write_json(folder / "results" / "analysis.json", a)
        return check_rows_codebook.run(exp_of(folder), T)

    assert broken(lambda d: d.__setitem__("id", d["id"].where(d.index > 0, d["id"].iloc[1])))["status"] == "fail"
    assert broken(lambda d: d.__setitem__("group", d["group"].where(d.index > 0, "other")))["status"] == "fail"
    assert broken(lambda d: d.__setitem__("conversion", d["conversion"].where(d.index > 0, 2)))["status"] == "fail"
    assert broken(lambda d: d.__setitem__("spend", d["spend"].astype(float).where(d.index > 0, np.nan)))["status"] == "fail"
    assert broken(lambda d: d.__setitem__("extra", 1))["status"] == "fail"
    assert broken(lambda d: None)["status"] == "pass"             # control: unchanged file passes


def test_rows_checksum(tmp_path):
    folder, _ = make(tmp_path, "s")
    analysed(folder)
    from my_analysis.jsonio import sha256_file
    d = json.loads((folder / "design.json").read_text())
    (folder / "data.csv.sha256").write_text(sha256_file(folder / "data.csv") + "  data.csv\n")
    d["checksum_file"] = "data.csv.sha256"
    write_json(folder / "design.json", d)
    assert check_rows_codebook.run(exp_of(folder), T)["status"] == "pass"
    (folder / "data.csv.sha256").write_text("0" * 64 + "  data.csv\n")
    assert check_rows_codebook.run(exp_of(folder), T)["status"] == "fail"


def test_rows_no_id_column_is_noted_not_failed(tmp_path):
    folder, _ = make(tmp_path, "i")
    analysed(folder)
    d = json.loads((folder / "design.json").read_text())
    d["id_col"] = None
    write_json(folder / "design.json", d)
    r = check_rows_codebook.run(exp_of(folder), T)
    assert r["status"] == "pass" and any("duplicates" in n for n in r["details"]["notes"])


# ------------------------------------------------------------ check 5 ----
def _report_run(tmp_path, report=None, analyst=None, seed=2):
    folder, _ = make(tmp_path, f"n{abs(hash(str(report)+str(analyst)))%10**6}", seed=seed, n=3000)
    return folder, pipeline(folder, analyst, report)


def test_narration_passes_on_clean_report(tmp_path):
    _, doc = _report_run(tmp_path)
    assert doc["checks"]["check_narration"]["status"] == "pass"


@pytest.mark.parametrize("report", [{"flip_direction": True}, {"alter_number": True, "alter_seed": 1},
                                    {"alter_number": True, "alter_seed": 5}])
def test_narration_fails_on_flipped_direction_or_changed_number(tmp_path, report):
    _, doc = _report_run(tmp_path, report)
    assert doc["checks"]["check_narration"]["status"] == "fail"


def test_narration_fails_when_report_word_differs_from_rule(tmp_path):
    _, doc = _report_run(tmp_path, {"wrong_word": "NOT VERIFIED"})
    assert doc["checks"]["check_narration"]["status"] == "fail"
    _, doc = _report_run(tmp_path, {"wrong_word": "VERIFIED"}, {"negate": True})
    assert doc["checks"]["check_narration"]["status"] == "fail"


def test_narration_numbers_are_typed(tmp_path):
    """A percentage must match a percentage, not a coincidence among other values."""
    folder, _ = _report_run(tmp_path)
    exp = exp_of(folder)
    text = (folder / "report.md").read_text()
    plain = check_narration.plain_block(text)
    bad, _ = check_narration.text_issues(plain + "\n- email, conversion: conversion was 12.34% here.", exp, None, T)
    assert any(b["token"] == "12.34" for b in bad)
    bad, _ = check_narration.text_issues(plain, exp, None, T)
    assert bad == []


def test_narration_without_report_or_heading_fails(tmp_path):
    folder, _ = make(tmp_path, "nr")
    assert check_narration.run(analysed(folder), T)["status"] == "fail"
    (folder / "report.md").write_text("Verdict: VERIFIED\n")
    assert check_narration.run(exp_of(folder), T)["status"] == "fail"


# ------------------------------------------------------------ check 6 ----
def test_capped_not_applicable_for_yes_no_outcomes(tmp_path):
    folder = tiny_experiment(tmp_path, [1, 0, 1, 0, 1, 1], [0, 0, 1, 0, 0, 1], binary=True)
    assert check_capped.run(analysed(folder), T)["status"] == "na"


def _outlier_experiment(tmp_path, k, name):
    rng = np.random.default_rng(3)
    yc = rng.lognormal(3, 1, 2000)
    yt = rng.lognormal(3, 1, 2000)
    yt[:k] = 1e6
    return analysed(tiny_experiment(tmp_path, yt, yc, name=name))


def test_capped_fails_when_a_few_huge_values_create_the_effect(tmp_path):
    exp = _outlier_experiment(tmp_path, 6, "cap6")                  # 6 values of 1,000,000 among 2,000
    ctrl = dict(T, cap_reference="control")
    assert check_capped.run(exp, ctrl)["status"] == "fail"
    r = check_capped.run(exp, dict(ctrl, cap_rule="keep_half"))
    assert r["status"] == "fail" and "keeps less than half" in r["summary"]


def test_gap_rule_and_keep_half_rule_differ_on_two_outliers(tmp_path):
    """Two huge values inflate their own SE, so the fake effect is only about 1.4 SE. The gap rule still
    sees that capping moves the estimate by more than 1 SE. The keep-half rule only protects effects of at
    least 2 SE, so it passes. This is the trade-off Loop A has to weigh."""
    exp = _outlier_experiment(tmp_path, 2, "cap2")
    ctrl = dict(T, cap_reference="control")
    r = check_capped.run(exp, ctrl)
    assert r["status"] == "fail" and 1.0 < r["numbers"]["worst_cap_gap_se"] < 2.0
    assert check_capped.run(exp, dict(ctrl, cap_rule="keep_half"))["status"] == "pass"


def test_capped_passes_on_ordinary_data(tmp_path):
    rng = np.random.default_rng(4)
    folder = tiny_experiment(tmp_path, rng.lognormal(3, 1, 3000), rng.lognormal(3, 1, 3000), name="ok")
    exp = analysed(folder)
    for rule in ("gap", "keep_half"):
        for ref in ("pooled", "control"):
            assert check_capped.run(exp, dict(T, cap_rule=rule, cap_reference=ref))["status"] == "pass"


def test_pooled_cap_hides_many_extreme_values_control_cap_does_not(tmp_path):
    """Why cap_reference exists: with many extreme values the pooled percentile is itself extreme."""
    rng = np.random.default_rng(5)
    yc = rng.lognormal(3, 1, 3000)
    yt = rng.lognormal(3, 1, 3000)
    yt[:30] = 1e5
    exp = analysed(tiny_experiment(tmp_path, yt, yc, name="many"))
    assert check_capped.run(exp, dict(T, cap_reference="pooled"))["status"] == "pass"
    assert check_capped.run(exp, dict(T, cap_reference="control"))["status"] == "fail"


# ------------------------------------------------------------ verdict ----
def _c(status, warn=False):
    return dict(status=status, warn=warn)


def test_verdict_truth_table():
    assert compute_verdict({"a": _c("pass"), "b": _c("pass")})["verdict"] == "VERIFIED"
    assert compute_verdict({"a": _c("pass"), "b": _c("na")})["verdict"] == "VERIFIED"      # n/a counts as pass
    assert compute_verdict({"a": _c("pass", True), "b": _c("pass")})["verdict"] == "VERIFIED"  # warnings do not fail
    v = compute_verdict({"a": _c("pass"), "b": _c("fail"), "c": _c("na")})
    assert v["verdict"] == "NOT VERIFIED" and v["failed"] == ["b"]
    assert compute_verdict({"a": _c("na")})["verdict"] == "VERIFIED"
    assert compute_verdict({"a": _c("fail", True)})["warnings"] == []                      # a fail is not also a warning
