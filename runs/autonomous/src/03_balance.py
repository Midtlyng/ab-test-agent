"""03_balance.py - step 3. Balance table on the design.json covariates, all rows.

std_diff = (mean_arm - mean_control) / pooled_sd, pooled_sd = sqrt((sd_control^2 + sd_arm^2) / 2), SDs with n - 1.
Writes results/balance.csv (only this script writes it) and derived/balance.json (block for analysis.json).
"""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location("common", Path(__file__).resolve().parent / "01_common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.set_seed("03_balance")
design = C.load_design()
df = C.read_data(design)
print(f"rows read = {len(df)}; rows used for balance = {len(df)} (no filter)")

g, ctrl, arms, covs = design["group_col"], design["control_label"], design["treatment_labels"], design["covariates"]
rows, block = [], {}
if not covs:
    print("design.json lists no covariates; the balance block is empty.")
for cov in covs:
    xc = df.loc[df[g] == ctrl, cov].astype(float)
    block[cov] = {"std_diff": {}, "mean_control": float(xc.mean())}
    for arm in arms:
        xa = df.loc[df[g] == arm, cov].astype(float)
        sdc, sda = xc.std(ddof=1), xa.std(ddof=1)
        psd = math.sqrt((sdc ** 2 + sda ** 2) / 2)
        sd = (xa.mean() - xc.mean()) / psd if psd > 0 else float("nan")
        block[cov]["std_diff"][arm] = float(sd)
        rows.append({"covariate": cov, "arm": arm, "control": ctrl, "n_control": len(xc), "n_arm": len(xa),
                     "mean_control": xc.mean(), "mean_arm": xa.mean(), "sd_control": sdc, "sd_arm": sda,
                     "pooled_sd": psd, "std_diff": sd})

cols = ["covariate", "arm", "control", "n_control", "n_arm", "mean_control", "mean_arm",
        "sd_control", "sd_arm", "pooled_sd", "std_diff"]
out = pd.DataFrame(rows, columns=cols)
C.RESULTS.mkdir(parents=True, exist_ok=True)
out.to_csv(C.RESULTS / "balance.csv", index=False)
print("wrote results/balance.csv")
with pd.option_context("display.width", 200, "display.max_columns", 20):
    print(out.to_string(index=False))
C.write_derived("balance.json", block)
