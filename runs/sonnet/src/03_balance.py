"""Step 3: balance table on the pre-declared covariates. Makes results/balance.csv."""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("common", Path(__file__).with_name("01_common.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)

import pandas as pd


def main() -> None:
    c.start("03_balance.py")
    d = c.design()
    df = c.load_data(d)
    g, ctl = d["group_col"], d["control_label"]
    covs = d["covariates"]
    if not covs:
        print("no covariates in design.json: balance block is empty")
    control = df[df[g] == ctl]
    print(f"filter {g} == {ctl}: {len(control)} rows (control arm for the comparison)")
    arm_data = {}
    for arm in d["treatment_labels"]:
        arm_data[arm] = df[df[g] == arm]
        print(f"filter {g} == {arm}: {len(arm_data[arm])} rows (treatment arm for the comparison)")

    rows, block = [], {}
    for cov in covs:
        x0 = control[cov].astype(float)
        block[cov] = {"std_diff": {}, "mean_control": float(x0.mean())}
        for arm, sub in arm_data.items():
            x1 = sub[cov].astype(float)
            sd0, sd1 = float(x0.std(ddof=1)), float(x1.std(ddof=1))
            pooled = math.sqrt((sd0 ** 2 + sd1 ** 2) / 2)
            std = (float(x1.mean()) - float(x0.mean())) / pooled
            block[cov]["std_diff"][arm] = std
            rows.append({"covariate": cov, "arm": arm, "control": ctl, "n_control": len(x0), "n_arm": len(x1),
                         "mean_control": float(x0.mean()), "mean_arm": float(x1.mean()),
                         "sd_control": sd0, "sd_arm": sd1, "pooled_sd": pooled, "std_diff": std})
    cols = ["covariate", "arm", "control", "n_control", "n_arm", "mean_control", "mean_arm",
            "sd_control", "sd_arm", "pooled_sd", "std_diff"]
    table = pd.DataFrame(rows, columns=cols)
    c.RESULTS.mkdir(parents=True, exist_ok=True)
    table.to_csv(c.RESULTS / "balance.csv", index=False)
    print("\n" + table.to_string(index=False))
    if rows:
        top = table.loc[table["std_diff"].abs().idxmax()]
        print(f"\nlargest absolute standardised difference: {abs(top['std_diff']):.6f} ({top['covariate']}, {top['arm']})")
    print("wrote results/balance.csv")
    c.write_derived("balance.json", block)


if __name__ == "__main__":
    main()
