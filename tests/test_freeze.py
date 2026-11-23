import pytest

from my_analysis.jsonio import write_json
from my_analysis.verifiers import common


@pytest.fixture
def scratch(tmp_path, monkeypatch):
    monkeypatch.setattr(common, "THRESHOLDS_PATH", tmp_path / "thresholds.json")
    monkeypatch.setattr(common, "FREEZE_PATH", tmp_path / "thresholds.sha256")
    return tmp_path


def test_load_defaults_and_overrides_before_freeze(scratch):
    assert common.load_thresholds()["est_gap_se"] == 1.0
    assert common.load_thresholds({"est_gap_se": 0.5})["est_gap_se"] == 0.5
    with pytest.raises(KeyError):
        common.load_thresholds({"not_a_threshold": 1})


def test_freeze_blocks_overrides_and_edits(scratch):
    common.freeze_thresholds(dict(common.DEFAULT_THRESHOLDS, est_gap_se=0.75))
    assert common.load_thresholds()["est_gap_se"] == 0.75
    with pytest.raises(common.FrozenThresholdsChanged):
        common.load_thresholds({"est_gap_se": 0.5})
    write_json(common.THRESHOLDS_PATH, dict(common.DEFAULT_THRESHOLDS, est_gap_se=9.0))
    with pytest.raises(common.FrozenThresholdsChanged):
        common.load_thresholds()
