import numpy as np
import pytest

from my_analysis.datagen import ALL_FAMILIES, generate


@pytest.mark.parametrize("family", ALL_FAMILIES)
def test_truth_matches_large_simulation(family):
    r = generate(7, family, "medium", n=600_000)
    ctrl = r.spec["arms"][0]
    for out, d in r.truth["effects"].items():
        for arm, tv in d.items():
            a, c = r.df[r.df.group == arm][out], r.df[r.df.group == ctrl][out]
            se = np.sqrt(a.var() / len(a) + c.var() / len(c))
            assert abs((a.mean() - c.mean()) - tv) < 4 * se, (family, out, arm)


def test_null_effect_has_exactly_zero_truth():
    r = generate(3, "shop", "null")
    assert all(v == 0 for d in r.truth["effects"].values() for v in d.values())


def test_reproducible_and_seeds_differ():
    a, b, c = generate(11, "shop"), generate(11, "shop"), generate(12, "shop")
    assert a.df.equals(b.df) and a.truth == b.truth
    assert not a.df.equals(c.df)


def test_split_off_shifts_the_share():
    r = generate(3, "app", "null", n=100_000, assignment="split_off", split_error=0.05)
    assert abs((r.df.group == "variant").mean() - 0.55) < 0.01


def test_covariate_assignment_keeps_sizes_equal_but_shifts_covariate():
    r = generate(3, "shop", "null", n=100_000, assignment="covariate", cov_strength=0.5)
    assert abs((r.df.group == "email").mean() - 0.5) < 0.01
    m = r.df.groupby("group").history.mean()
    assert m["email"] > 1.15 * m["control"]


def test_covariate_assignment_needs_covariates():
    with pytest.raises(ValueError):
        generate(3, "app", "null", assignment="covariate", cov_strength=0.5)


def test_truth_is_not_in_data_or_design():
    r = generate(3, "shop")
    assert "truth" not in str(r.design).lower() and "tau" not in r.df.columns
