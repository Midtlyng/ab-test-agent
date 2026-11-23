"""Small builders used by the tests."""
from pathlib import Path

import numpy as np
import pandas as pd

from my_analysis.datagen import generate, write_experiment
from my_analysis.jsonio import write_json
from my_analysis.mutations import run_pipeline
from my_analysis.verifiers.common import load_experiment, load_thresholds


def make(tmp_path: Path, name: str, seed=1, family="shop", effect="medium", n=2500, **gen):
    res = generate(seed, family, effect, n=n, **gen)
    folder = tmp_path / name
    write_experiment(res, folder)
    return folder, res


def pipeline(folder: Path, analyst=None, report=None, seed=0, t=None):
    return run_pipeline(folder, analyst or {}, report or {}, t or load_thresholds(), seed)[0]


def tiny_experiment(tmp_path: Path, yt, yc, name="tiny", ycol="y", binary=False):
    """Two groups, no covariates, handmade outcome values."""
    df = pd.DataFrame({"id": np.arange(len(yt) + len(yc)),
                       "group": ["control"] * len(yc) + ["treat"] * len(yt),
                       ycol: list(yc) + list(yt)})
    folder = tmp_path / name
    folder.mkdir()
    df.to_csv(folder / "data.csv", index=False)
    design = {"data_file": "data.csv", "id_col": "id", "group_col": "group", "control_label": "control",
              "treatment_labels": ["treat"], "intended_split": {"control": 0.5, "treat": 0.5},
              "outcomes": [{"name": ycol, "type": "binary" if binary else "numeric"}],
              "primary_outcome": ycol, "covariates": [], "subgroup": None, "alpha": 0.05}
    write_json(folder / "design.json", design)
    write_json(folder / "codebook.json", {"columns": {
        "id": {"role": "id", "type": "integer"},
        "group": {"role": "group", "type": "category", "levels": ["control", "treat"]},
        ycol: {"role": "outcome", "type": "binary" if binary else "numeric"}}})
    return folder


def exp_of(folder):
    return load_experiment(folder)
