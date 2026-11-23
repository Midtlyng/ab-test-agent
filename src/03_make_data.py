"""Generate one experiment with a known true effect.

Writes data.csv, design.json, codebook.json and truth.json into --out.
truth.json is for scoring only. Nobody who analyses the experiment reads it.

Example:
    uv run python src/03_make_data.py --seed 1 --family shop --out runs/shop_1
"""
import argparse

from my_analysis.datagen import ALL_FAMILIES, generate, write_experiment

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--seed", type=int, required=True)
p.add_argument("--family", choices=ALL_FAMILIES, default="shop")
p.add_argument("--effect", choices=["null", "small", "medium", "random"], default="random")
p.add_argument("--n", type=int, default=None, help="number of rows (default: drawn by the generator)")
p.add_argument("--assignment", choices=["random", "split_off", "covariate"], default="random")
p.add_argument("--split-error", type=float, default=0.0)
p.add_argument("--cov-strength", type=float, default=0.0)
p.add_argument("--out", required=True)
a = p.parse_args()

res = generate(a.seed, a.family, a.effect, a.n, a.assignment, a.split_error, a.cov_strength)
write_experiment(res, a.out)
print(f"seed {a.seed}, family {a.family}: wrote {len(res.df):,} rows and 4 files to {a.out}")
print("arms:", ", ".join(res.spec["arms"]), "| primary outcome:", res.design["primary_outcome"])
