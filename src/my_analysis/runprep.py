"""Set up a run folder for /analyse-test (reuse path).

Copies design.json and codebook.json from a source run folder into runs/<name>/,
rewriting only data_file and checksum_file so they point at the same files from
the new folder (the verifiers read both relative to the run folder). Copies an
existing expectation.md byte for byte. Writes runs/<name>/record.md with the
SHA-256 of every source and copy, and the design diff.

Reads no data rows. No randomness (seed not applicable).
"""
from __future__ import annotations

import datetime as _dt
import difflib
import os
import re
import shutil
from pathlib import Path

from .jsonio import dumps, read_json, sha256_file

PATH_KEYS = ("data_file", "checksum_file")
NAME_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_-]*$")


class RunSetupError(Exception):
    pass


def _rebase(value: str | None, src: Path, dst: Path) -> str | None:
    """Path written relative to src -> same file, written relative to dst."""
    if value is None:
        return None
    p = Path(value)
    target = p if p.is_absolute() else (src / p)
    target = Path(os.path.normpath(target.resolve()))
    if not target.is_file():
        raise RunSetupError(f"{value!r} (relative to {src}) is not a file")
    return Path(os.path.relpath(target, dst.resolve())).as_posix()


def rebase_design(design: dict, src: Path, dst: Path) -> dict:
    out = dict(design)
    for k in PATH_KEYS:
        if k in design:
            out[k] = _rebase(design[k], src, dst)
    return out


def prepare_run(root: str | Path, name: str, reuse_design: str | Path,
                reuse_expectation: str | Path, git_head: str = "unknown") -> dict:
    """Create runs/<name>/ with design.json, codebook.json, expectation.md and record.md."""
    root = Path(root).resolve()
    if not NAME_RE.match(name or ""):
        raise RunSetupError(f"run name {name!r}: use letters, digits, '_' or '-' only")
    run = root / "runs" / name
    if run.exists() and any(run.iterdir()):
        raise RunSetupError(f"{run.relative_to(root)} exists and is not empty; refusing to overwrite")

    src = Path(reuse_design)
    src = (src if src.is_absolute() else root / src).resolve()
    exp_src = Path(reuse_expectation)
    exp_src = (exp_src if exp_src.is_absolute() else root / exp_src).resolve()
    for f in (src / "design.json", src / "codebook.json", exp_src):
        if not f.is_file():
            raise RunSetupError(f"missing source file: {f}")
    if src == run:
        raise RunSetupError("the source folder is the run folder")

    design = read_json(src / "design.json")
    new_design = rebase_design(design, src, run)  # raises before anything is written

    run.mkdir(parents=True, exist_ok=True)
    (run / "design.json").write_text(dumps(new_design) + "\n", encoding="utf-8")
    shutil.copyfile(src / "codebook.json", run / "codebook.json")
    shutil.copyfile(exp_src, run / "expectation.md")

    changed = sorted(k for k in set(design) | set(new_design) if design.get(k) != new_design.get(k))
    assert set(changed) <= set(PATH_KEYS), changed
    diff = "".join(difflib.unified_diff(
        (dumps(design) + "\n").splitlines(keepends=True),
        (dumps(new_design) + "\n").splitlines(keepends=True),
        fromfile=f"{_rel(src / 'design.json', root)} (source, normalised)",
        tofile=f"{_rel(run / 'design.json', root)}"))

    shas = {
        "design.json (source file)": sha256_file(src / "design.json"),
        "design.json (run copy, paths rebased)": sha256_file(run / "design.json"),
        "codebook.json (source)": sha256_file(src / "codebook.json"),
        "codebook.json (run copy)": sha256_file(run / "codebook.json"),
        "expectation.md (source)": sha256_file(exp_src),
        "expectation.md (run copy)": sha256_file(run / "expectation.md"),
    }
    now = _dt.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [
        f"# Run record: {name}", "",
        f"- Set up: {now}, by src/10_prepare_run.py (reuse path).",
        f"- Git HEAD at set-up: {git_head}",
        f"- Design source: {_rel(src, root)}/design.json and codebook.json",
        f"- Expectation source: {_rel(exp_src, root)}",
        "", "## SHA-256", "",
        *[f"- {k}: `{v}`" for k, v in shas.items()],
        "", "## design.json changes against the source", "",
        f"Changed keys: {', '.join(changed) if changed else 'none'}. "
        "Only data_file and checksum_file may change: they are rebased so they name the same files "
        "from the run folder.", "",
        "```diff", diff.rstrip("\n") or "(no change)", "```", "",
    ]
    (run / "record.md").write_text("\n".join(lines), encoding="utf-8")
    return dict(run=run, changed=changed, sha256=shas, diff=diff)


def _rel(p: Path, root: Path) -> str:
    try:
        return p.resolve().relative_to(root).as_posix() or "."
    except ValueError:
        return str(p)
