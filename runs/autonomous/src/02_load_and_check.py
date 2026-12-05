"""02_load_and_check.py - steps 1 and 2.

Reads the data file named in design.json, compares its SHA-256 with checksum_file, prints seed, rows,
columns and column names, lists the analyst's column assumptions next to data/README.md and codebook.json,
checks observed type and missing values (outcomes: type and missing count only), and builds the row manifest.
Writes derived/rows.json. No rows are dropped.
"""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("common", Path(__file__).resolve().parent / "01_common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.set_seed("02_load_and_check")
design = C.load_design()
codebook = C.load_codebook()["columns"]

# ---- step 1a: checksum ---------------------------------------------------------------------------
dpath = C.data_path(design)
print(f"data_file (design.json) = {design['data_file']} -> {dpath}")
if "checksum_file" not in design:
    print("checksum_file key is MISSING from design.json; treated as null (contract). No checksum compared.")
    checksum_status = "missing key, treated as null"
elif design["checksum_file"] is None:
    print("checksum_file is null; no checksum compared.")
    checksum_status = "null"
else:
    cpath = (C.RUN / design["checksum_file"]).resolve()
    print(f"checksum_file (design.json) = {design['checksum_file']} -> {cpath}")
    lines = [ln.split() for ln in cpath.read_text(encoding="utf-8").splitlines() if ln.strip()]
    match = [ln for ln in lines if len(ln) >= 2 and Path(ln[-1].lstrip("*")).name == dpath.name]
    if match:
        expected = match[0][0].lower()
    elif len(lines) == 1:
        expected = lines[0][0].lower()
    else:
        raise SystemExit("STOP: cannot find the data file's entry in the checksum file")
    actual = C.sha256_file(dpath)
    print(f"SHA-256 expected = {expected}")
    print(f"SHA-256 actual   = {actual}")
    if actual != expected:
        raise SystemExit("STOP: SHA-256 differs from checksum_file. Analysis not run.")
    print("SHA-256 MATCH")
    checksum_status = "match"

# ---- step 1b: read -----------------------------------------------------------------------------
df = C.read_data(design)
n_file = len(df)
print(f"rows read = {n_file}")
print(f"columns = {df.shape[1]}")
print(f"column names = {list(df.columns)}")

# ---- step 1c: assumptions vs data/README.md vs codebook.json --------------------------------------
# My assumption, written before looking at the observed columns below.
ASSUME = {
    "segment":    dict(meaning="e-mail arm assigned at random", unit="none", type="category (3 labels)", missing="none"),
    "conversion": dict(meaning="1 if bought in the two weeks after the e-mail", unit="0/1", type="binary", missing="none"),
    "visit":      dict(meaning="1 if visited the website in the two weeks after", unit="0/1", type="binary", missing="none"),
    "spend":      dict(meaning="dollars spent in the two weeks after", unit="USD", type="numeric >= 0", missing="none"),
    "recency":    dict(meaning="months since last purchase", unit="months", type="integer 1 to 12", missing="none"),
    "history":    dict(meaning="dollars spent in the previous year", unit="USD", type="numeric > 0", missing="none"),
    "mens":       dict(meaning="1 if bought men's merchandise in the previous year", unit="0/1", type="binary", missing="none"),
    "womens":     dict(meaning="1 if bought women's merchandise in the previous year", unit="0/1", type="binary", missing="none"),
    "newbie":     dict(meaning="1 if a new customer in the previous 12 months", unit="0/1", type="binary", missing="none"),
}
# data/README.md section 1 table, transcribed by hand (meaning | type | role).
README = {
    "segment":    ("E-mail group: Mens E-Mail, Womens E-Mail, No E-Mail", "category", "treatment"),
    "conversion": ("1 if the customer bought in the following two weeks", "0/1", "outcome"),
    "visit":      ("1 if the customer visited the website in the following two weeks", "0/1", "outcome"),
    "spend":      ("Dollars spent in the following two weeks", "number, USD", "outcome"),
    "recency":    ("Months since last purchase", "integer, 1 to 12", "covariate"),
    "history":    ("Dollars spent in the previous year", "number, USD", "covariate"),
    "mens":       ("1 if the customer bought men's merchandise in the previous year", "0/1", "covariate"),
    "womens":     ("1 if the customer bought women's merchandise in the previous year", "0/1", "covariate"),
    "newbie":     ("1 if a new customer in the previous 12 months", "0/1", "covariate"),
}
outcome_names = [o["name"] for o in design["outcomes"]]
design_unit = {o["name"]: o.get("unit") for o in design["outcomes"]}
used = [design["group_col"]] + outcome_names + list(design["covariates"])
if design.get("subgroup") and design["subgroup"] not in used:
    used.append(design["subgroup"])

print("\nCOLUMN ASSUMPTIONS (analyst) vs data/README.md vs codebook.json vs observed")
diffs = []
for col in used:
    a = ASSUME[col]
    r = README.get(col)
    cb = codebook.get(col, {})
    s = df[col]
    nmiss = int(s.isna().sum())
    line = (f"- {col}: assume [{a['meaning']}; unit {a['unit']}; {a['type']}; missing {a['missing']}] | "
            f"README [{r[0]}; {r[1]}; role {r[2]}] | codebook [type {cb.get('type')}; role {cb.get('role')}; "
            f"unit {cb.get('unit')}; levels {cb.get('levels')}; min {cb.get('min')}; max {cb.get('max')}] | "
            f"observed dtype {s.dtype}, missing {nmiss}")
    if col not in outcome_names:
        if s.dtype.kind in "iuf":
            line += f", min {s.min()}, max {s.max()}"
            if set(cb.get("levels") or []) and not set(s.unique()).issubset(set(cb["levels"])):
                diffs.append(f"{col}: observed values outside codebook levels")
            if cb.get("min") is not None and s.min() < cb["min"]:
                diffs.append(f"{col}: observed min below codebook min")
            if cb.get("max") is not None and s.max() > cb["max"]:
                diffs.append(f"{col}: observed max above codebook max")
        else:
            lv = sorted(s.dropna().unique().tolist())
            line += f", levels {lv}"
            if cb.get("levels") and set(lv) != set(cb["levels"]):
                diffs.append(f"{col}: observed levels differ from codebook levels")
    else:
        if s.dtype.kind not in "iuf":
            diffs.append(f"{col}: outcome is not numeric in the file")
    if nmiss:
        diffs.append(f"{col}: {nmiss} missing values")
    print(line)

# documented differences between the sources (not between assumption and data)
diffs.append("spend: data/README.md and codebook.json give unit USD; design.json gives no unit for spend, "
             "so the write-up says 'in the outcome's own units' (contract rule)")
diffs.append("recency: analyst assumed unit 'months'; codebook.json gives no unit (README says 'Months since last purchase')")
diffs.append("segment: codebook.json role 'group', README role 'treatment' (same meaning)")
diffs.append("mens/womens: README notes they are not exclusive; analyst made no exclusivity assumption")
for o in outcome_names:
    if design_unit.get(o) is None:
        print(f"design.json unit for outcome {o}: none given")
print("\nDIFFERENCES FOUND:")
for d in diffs:
    print(f"- {d}")

# ---- step 2: rows ------------------------------------------------------------------------------
print(f"\nrows in file: {n_file}")
print(f"rows after filters: {n_file} (no filter, merge or drop; plan.md names none)")
groups = df[design["group_col"]].value_counts().to_dict()
expected_groups = {design["control_label"], *design["treatment_labels"]}
if set(groups) != expected_groups:
    raise SystemExit(f"STOP: arm labels in file {set(groups)} differ from design.json {expected_groups}")
for g in [design["control_label"], *design["treatment_labels"]]:
    print(f"rows in arm {g}: {groups[g]}")
positions = list(range(n_file))
pos_str = ",".join(str(i) for i in positions)
pos_sha = hashlib.sha256(pos_str.encode("utf-8")).hexdigest()
print(f"n_used = {len(positions)}; n_groups = {len(groups)}; positions_sha256 = {pos_sha}")

C.write_derived("rows.json", {
    "n_file": n_file,
    "n_used": len(positions),
    "n_groups": len(groups),
    "positions_sha256": pos_sha,
    "checksum_status": checksum_status,
    "columns": list(df.columns),
    "differences": diffs,
})
