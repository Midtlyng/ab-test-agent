"""Tests for the intake (src/my_analysis/intake.py, src/07_intake.py).

Each test isolates one rule. No real data rows are read: the data file here is a
handmade CSV in tmp_path.
"""
from pathlib import Path

import pandas as pd
import pytest

from my_analysis.intake import (NO_CAUSAL, build_codebook, load_source_codebook, read_header,
                                run_intake, write_outputs)
from my_analysis.jsonio import read_json, write_json
from my_analysis.verifiers import check_rows_codebook
from my_analysis.verifiers.common import load_experiment, load_thresholds

SRC = Path(__file__).resolve().parents[1] / "data" / "hillstrom_codebook.json"
SENTINEL = "ROWVALUE_SENTINEL"
COLUMNS = ["recency", "history_segment", "history", "mens", "womens", "zip_code", "newbie",
           "channel", "segment", "visit", "conversion", "spend"]

GOOD = ["Did either e-mail make more customers buy?", "data/hillstrom_email.csv", "segment",
        "No E-Mail", "random", "equal", "visit, conversion, spend", "conversion",
        "recency, history, mens, womens, newbie", "newbie", "yes"]


@pytest.fixture
def root(tmp_path):
    (tmp_path / "data").mkdir()
    rows = [",".join(COLUMNS)] + [",".join([SENTINEL] * len(COLUMNS))] * 3
    (tmp_path / "data" / "hillstrom_email.csv").write_text("\n".join(rows) + "\n")
    (tmp_path / "data" / "hillstrom_email.sha256").write_text("abc  data/raw/hillstrom_email.csv\n")
    return tmp_path


@pytest.fixture
def cb():
    return load_source_codebook(SRC)


def scripted(answers):
    it = iter(answers)
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return next(it)
    return ask, prompts


def run(cb, root, answers):
    ask, prompts = scripted(answers)
    out = []
    design = run_intake(cb, root=root, ask=ask, say=out.append)
    return design, prompts, "\n".join(out + prompts)


# ---------------------------------------------------------- codebook ---
def test_codebook_has_the_12_columns_with_types(cb):
    cols = cb["columns"]
    assert sorted(cols) == sorted(COLUMNS)
    assert cols["segment"] == {"role": "group", "type": "category",
                               "levels": ["Mens E-Mail", "Womens E-Mail", "No E-Mail"]}
    assert cols["conversion"] == {"role": "outcome", "type": "binary", "levels": [0, 1]}
    assert cols["spend"] == {"role": "outcome", "type": "numeric", "min": 0.0, "unit": "USD"}
    assert cols["recency"] == {"role": "covariate", "type": "integer", "min": 1, "max": 12}
    assert cols["history"]["min"] == 29.99 and cols["history"]["max"] == 3345.93
    assert cols["zip_code"]["levels"] == ["Surburban", "Urban", "Rural"]
    assert len(cols["history_segment"]["levels"]) == 7


def test_codebook_roles_follow_plan_section_6(cb):
    cov = sorted(c for c, s in cb["columns"].items() if s["role"] == "covariate")
    assert cov == ["history", "mens", "newbie", "recency", "womens"]
    for c in ("history_segment", "zip_code", "channel"):
        assert cb["columns"][c]["role"] == "other"


def test_codebook_unknown_type_is_refused():
    with pytest.raises(ValueError):
        build_codebook({"variables": {"x": {"role": "covariate", "type": "mystery"}}})


# ------------------------------------------------------------ header ---
def test_read_header_returns_header_only(root):
    assert read_header(root / "data" / "hillstrom_email.csv") == COLUMNS


def test_no_row_value_is_ever_shown(cb, root):
    _, _, shown = run(cb, root, GOOD)
    assert SENTINEL not in shown
    assert "Columns in the file: " + ", ".join(COLUMNS) in shown


# -------------------------------------------------------- happy path ---
def test_happy_path_design(cb, root):
    d, _, _ = run(cb, root, GOOD)
    assert d["business_question"] == GOOD[0]
    assert d["data_file"] == "data/hillstrom_email.csv"
    assert d["checksum_file"] == "data/hillstrom_email.sha256"
    assert d["group_col"] == "segment"
    assert d["control_label"] == "No E-Mail"
    assert d["treatment_labels"] == ["Mens E-Mail", "Womens E-Mail"]
    assert d["assignment"] == "random"
    assert d["intended_split"] == pytest.approx({"No E-Mail": 1 / 3, "Mens E-Mail": 1 / 3,
                                                 "Womens E-Mail": 1 / 3})
    assert d["outcomes"] == [{"name": "visit", "type": "binary"},
                             {"name": "conversion", "type": "binary"},
                             {"name": "spend", "type": "numeric"}]
    assert d["primary_outcome"] == "conversion"
    assert d["covariates"] == ["recency", "history", "mens", "womens", "newbie"]
    assert d["subgroup"] == "newbie"
    assert d["alpha"] == 0.05 and d["id_col"] is None


def test_questions_asked_one_at_a_time_then_confirm(cb, root):
    _, prompts, _ = run(cb, root, GOOD)
    assert len(prompts) == 11
    for i in range(10):
        assert prompts[i].lstrip().startswith(f"{i + 1}/10.")
    assert "Is this right?" in prompts[10]


# --------------------------------------------------------- validation ---
def test_unknown_group_column_is_asked_again(cb, root):
    ans = GOOD[:2] + ["group"] + GOOD[2:]
    d, prompts, shown = run(cb, root, ans)
    assert d["group_col"] == "segment"
    assert sum(p.lstrip().startswith("3/10.") for p in prompts) == 2
    assert "'group' is not a column name" in shown


def test_primary_must_be_a_named_result(cb, root):
    ans = GOOD[:7] + ["spend"] + GOOD[7:]
    ans[6] = "visit, conversion"
    d, _, shown = run(cb, root, ans)
    assert d["primary_outcome"] == "conversion"
    assert "Pick one of the results you named" in shown


def test_subgroup_must_be_binary_covariate(cb, root):
    ans = GOOD[:9] + ["recency"] + GOOD[9:]
    d, _, shown = run(cb, root, ans)
    assert d["subgroup"] == "newbie"
    assert "Pick one yes/no column" in shown


def test_outcome_column_refused_as_covariate(cb, root):
    ans = GOOD[:8] + ["recency, visit"] + GOOD[8:]
    d, _, _ = run(cb, root, ans)
    assert "visit" not in d["covariates"]


def test_split_shares_must_add_to_one(cb, root):
    ans = GOOD[:5] + ["0.5, 0.3, 0.3", "0.5, 0.25, 0.25"] + GOOD[6:]
    d, _, shown = run(cb, root, ans)
    assert d["intended_split"] == {"No E-Mail": 0.5, "Mens E-Mail": 0.25, "Womens E-Mail": 0.25}
    assert "add up to 1" in shown


def test_header_mismatch_is_refused(cb, root):
    bad = root / "data" / "other.csv"
    bad.write_text("a,b\n1,2\n")
    ans = GOOD[:1] + ["data/other.csv"] + GOOD[1:]
    d, _, shown = run(cb, root, ans)
    assert d["data_file"] == "data/hillstrom_email.csv"
    assert "Columns do not match the codebook" in shown


# ------------------------------------------------------- assignment ---
def test_i_chose_means_no_causal_claim(cb, root):
    ans = list(GOOD)
    ans[4] = "I chose"
    d, _, shown = run(cb, root, ans)
    assert d["assignment"] == "chosen"
    assert NO_CAUSAL in shown


def test_random_prints_no_warning(cb, root):
    _, _, shown = run(cb, root, GOOD)
    assert NO_CAUSAL not in shown


# ------------------------------------------------------ confirmation ---
def test_change_by_number_reasks_that_question(cb, root):
    ans = GOOD[:6] + ["visit, conversion, spend"] + GOOD[7:10] + ["7", "conversion, spend", "conversion", "yes"]
    d, prompts, _ = run(cb, root, ans)
    assert d["outcomes"] == [{"name": "conversion", "type": "binary"}, {"name": "spend", "type": "numeric"}]
    assert sum("Is this right?" in p for p in prompts) == 2
    assert sum(p.lstrip().startswith("8/10.") for p in prompts) == 2  # primary depends on results


def test_not_confirmed_writes_nothing(cb, root):
    ans = GOOD[:10] + ["no"]
    d, _, shown = run(cb, root, ans)
    assert d is None
    assert "Nothing was written" in shown


# ------------------------------------------------------------- write ---
def test_write_refuses_overwrite_without_force(cb, root):
    d, _, _ = run(cb, root, GOOD)
    write_outputs(root, d, cb)
    with pytest.raises(FileExistsError):
        write_outputs(root, d, cb)
    write_outputs(root, d, cb, force=True)
    assert read_json(root / "design.json")["primary_outcome"] == "conversion"


# ----------------------------------------- format the checks can read ---
def test_codebook_format_is_read_by_check_4(cb, tmp_path):
    """A handmade file that obeys the codebook passes check 4's column, level and range part."""
    df = pd.DataFrame({
        "recency": [1, 12], "history_segment": ["1) $0 - $100", "7) $1,000 +"],
        "history": [29.99, 3345.93], "mens": [1, 0], "womens": [0, 1],
        "zip_code": ["Surburban", "Rural"], "newbie": [0, 1], "channel": ["Web", "Multichannel"],
        "segment": ["No E-Mail", "Mens E-Mail"], "visit": [0, 1], "conversion": [0, 1], "spend": [0.0, 29.5],
    })
    df.to_csv(tmp_path / "data.csv", index=False)
    write_json(tmp_path / "codebook.json", cb)
    write_json(tmp_path / "design.json", {"data_file": "data.csv", "id_col": None, "group_col": "segment",
                                          "control_label": "No E-Mail",
                                          "treatment_labels": ["Mens E-Mail", "Womens E-Mail"]})
    r = check_rows_codebook.run(load_experiment(tmp_path), load_thresholds())
    assert r["details"]["failed"] == [
        "no row manifest (results/analysis.json rows) to compare with the file"]


def test_check_4_sees_a_level_outside_the_codebook(cb, tmp_path):
    df = pd.DataFrame({c: [0] for c in COLUMNS})
    df["segment"] = ["Coupon"]
    df["history"] = [100.0]
    df["recency"] = [3]
    df["zip_code"], df["channel"], df["history_segment"] = ["Urban"], ["Web"], ["2) $100 - $200"]
    df.to_csv(tmp_path / "data.csv", index=False)
    write_json(tmp_path / "codebook.json", cb)
    write_json(tmp_path / "design.json", {"data_file": "data.csv", "id_col": None})
    r = check_rows_codebook.run(load_experiment(tmp_path), load_thresholds())
    assert "segment: 1 values outside the codebook levels" in r["details"]["failed"]
