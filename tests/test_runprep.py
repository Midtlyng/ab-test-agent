"""Tests for the run set-up helper (src/my_analysis/runprep.py, src/10_prepare_run.py).

Handmade files in tmp_path only. No real data rows are read.
"""
import hashlib
from pathlib import Path

import pytest

from my_analysis.jsonio import read_json, write_json
from my_analysis.runprep import RunSetupError, prepare_run


@pytest.fixture
def root(tmp_path):
    (tmp_path / "data" / "raw").mkdir(parents=True)
    (tmp_path / "data" / "raw" / "x.csv").write_text("a,b\n1,2\n")
    (tmp_path / "data" / "x.sha256").write_text("abc  data/raw/x.csv\n")
    write_json(tmp_path / "design.json", {"data_file": "data/raw/x.csv", "checksum_file": "data/x.sha256",
                                          "group_col": "g", "control_label": "c", "alpha": 0.05})
    (tmp_path / "codebook.json").write_text('{"columns": {}}\n')
    (tmp_path / "expectation.md").write_text("# expectation\nsign up\n")
    return tmp_path


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_paths_rebased_to_same_files(root):
    prepare_run(root, "r1", ".", "expectation.md")
    run = root / "runs" / "r1"
    d = read_json(run / "design.json")
    assert d["data_file"] == "../../data/raw/x.csv"
    assert d["checksum_file"] == "../../data/x.sha256"
    assert (run / d["data_file"]).resolve() == (root / "data/raw/x.csv").resolve()
    assert (run / d["checksum_file"]).resolve() == (root / "data/x.sha256").resolve()


def test_only_path_keys_change(root):
    r = prepare_run(root, "r1", ".", "expectation.md")
    src, new = read_json(root / "design.json"), read_json(root / "runs/r1/design.json")
    assert r["changed"] == ["checksum_file", "data_file"]
    assert {k: v for k, v in src.items() if k not in r["changed"]} == \
           {k: v for k, v in new.items() if k not in r["changed"]}


def test_null_checksum_stays_null(root):
    write_json(root / "design.json", {"data_file": "data/raw/x.csv", "checksum_file": None})
    prepare_run(root, "r1", ".", "expectation.md")
    assert read_json(root / "runs/r1/design.json")["checksum_file"] is None


def test_copies_are_byte_identical_and_sha_recorded(root):
    prepare_run(root, "r1", ".", "expectation.md")
    run = root / "runs" / "r1"
    assert (run / "expectation.md").read_bytes() == (root / "expectation.md").read_bytes()
    assert (run / "codebook.json").read_bytes() == (root / "codebook.json").read_bytes()
    rec = (run / "record.md").read_text()
    assert sha(root / "expectation.md") in rec
    assert sha(root / "codebook.json") in rec
    assert sha(run / "design.json") in rec
    assert "```diff" in rec and "+  \"data_file\": \"../../data/raw/x.csv\"" in rec


def test_refuses_non_empty_run_folder(root):
    run = root / "runs" / "r1"
    run.mkdir(parents=True)
    (run / "old.txt").write_text("keep")
    with pytest.raises(RunSetupError, match="not empty"):
        prepare_run(root, "r1", ".", "expectation.md")
    assert sorted(p.name for p in run.iterdir()) == ["old.txt"]


def test_empty_run_folder_is_allowed(root):
    (root / "runs" / "r1").mkdir(parents=True)
    prepare_run(root, "r1", ".", "expectation.md")
    assert (root / "runs/r1/record.md").is_file()


def test_leading_underscore_accepted(root):
    """Dry-run folders are named runs/_dry_*/ (plan v1.7, .gitignore)."""
    prepare_run(root, "_dry_a", ".", "expectation.md")
    assert (root / "runs/_dry_a/record.md").is_file()


@pytest.mark.parametrize("name", ["../x", "a/b", "", ".hidden", ".", "..", "_/x", "-a"])
def test_refuses_bad_run_names(root, name):
    with pytest.raises(RunSetupError):
        prepare_run(root, name, ".", "expectation.md")


def test_missing_data_file_writes_nothing(root):
    (root / "data" / "raw" / "x.csv").unlink()
    with pytest.raises(RunSetupError, match="not a file"):
        prepare_run(root, "r1", ".", "expectation.md")
    assert not (root / "runs" / "r1").exists()


def test_missing_expectation_writes_nothing(root):
    with pytest.raises(RunSetupError, match="missing source"):
        prepare_run(root, "r1", ".", "nope.md")
    assert not (root / "runs" / "r1").exists()


def test_source_in_subfolder(root):
    """A source design that lives in another run folder is rebased from there."""
    sub = root / "runs" / "src_run"
    sub.mkdir(parents=True)
    write_json(sub / "design.json", {"data_file": "../../data/raw/x.csv", "checksum_file": None})
    (sub / "codebook.json").write_text("{}\n")
    prepare_run(root, "r2", "runs/src_run", "expectation.md")
    d = read_json(root / "runs/r2/design.json")
    assert (root / "runs/r2" / d["data_file"]).resolve() == (root / "data/raw/x.csv").resolve()
