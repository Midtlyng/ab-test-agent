"""Check 4: are the rows and columns what they should be?

 - Rows in the file equal rows used by the analyst (count and exact row set,
   via the manifest in analysis.json: n_used and positions_sha256, the SHA-256 of
   the 0-based row positions joined by commas).
 - No duplicate ids (not applicable when the data has no id column).
 - Columns equal the codebook's columns. Levels and ranges match. No missing values.
 - For real data: the SHA-256 of the raw file equals the stored checksum
   (design.json key `checksum_file`, path relative to the experiment folder).
Exact match. No tolerance.
"""
from __future__ import annotations

import hashlib

from ..jsonio import sha256_file
from .common import Experiment, result

NAME = "check_rows_codebook"


def _expected_positions_sha(n: int) -> str:
    return hashlib.sha256(",".join(str(i) for i in range(n)).encode("utf-8")).hexdigest()


def run(exp: Experiment, t: dict) -> dict:
    df, fails, notes = exp.df, [], []
    n_file = len(df)

    a = exp.analysis
    if not a or "rows" not in a:
        fails.append("no row manifest (results/analysis.json rows) to compare with the file")
    else:
        r = a["rows"]
        if r.get("n_file") != n_file:
            fails.append(f"analyst saw {r.get('n_file')} rows in the file, the file has {n_file}")
        if r.get("n_used") != n_file:
            fails.append(f"rows used {r.get('n_used')} vs rows in file {n_file}")
        if r.get("positions_sha256") != _expected_positions_sha(n_file):
            fails.append("the set of rows used differs from the rows in the file")

    id_col = exp.design.get("id_col")
    if id_col and id_col in df.columns:
        dups = int(df[id_col].duplicated().sum())
        if dups:
            fails.append(f"{dups} duplicate ids")
    else:
        notes.append("no id column, duplicates not tested")

    cols = exp.codebook["columns"]
    missing = sorted(set(cols) - set(df.columns))
    extra = sorted(set(df.columns) - set(cols))
    if missing:
        fails.append(f"columns missing from file: {missing}")
    if extra:
        fails.append(f"columns not in codebook: {extra}")
    for c, spec in cols.items():
        if c not in df.columns:
            continue
        s = df[c]
        n_na = int(s.isna().sum())
        if n_na:
            fails.append(f"{c}: {n_na} missing values")
            continue
        if "levels" in spec:
            bad = int((~s.isin(spec["levels"])).sum())
            if bad:
                fails.append(f"{c}: {bad} values outside the codebook levels")
        if "min" in spec and (s < spec["min"]).any():
            fails.append(f"{c}: values below {spec['min']}")
        if "max" in spec and (s > spec["max"]).any():
            fails.append(f"{c}: values above {spec['max']}")

    cs = exp.design.get("checksum_file")
    if cs:
        expected = (exp.folder / cs).read_text().split()[0]
        actual = sha256_file(exp.folder / exp.design.get("data_file", "data.csv"))
        if expected != actual:
            fails.append("raw file checksum differs from the stored checksum")
    else:
        notes.append("no checksum file (generated data)")

    numbers = dict(n_file=n_file, n_columns=len(df.columns))
    if fails:
        return result(NAME, "fail", "; ".join(fails[:3]) + (" ..." if len(fails) > 3 else ""),
                      numbers=numbers, details={"failed": fails, "notes": notes})
    return result(NAME, "pass", f"{n_file:,} rows all used, columns and levels match the codebook",
                  numbers=numbers, details={"notes": notes})
