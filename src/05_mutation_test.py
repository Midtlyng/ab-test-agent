"""Mutation test (Loop A and the held-out scoring).

Injects the seeded mistakes S1a to S7 into clean generated experiments, runs the full pipeline and
scores detection, false alarms and interval coverage. See docs/loop_a_protocol.md.

Tuning run (dev seeds below 5000, dev families shop and app only):
    uv run python src/05_mutation_test.py --tag round1 --seeds 1000:1120 --families shop,app
    uv run python src/05_mutation_test.py --tag round2 --seeds 1000:1120 --families shop,app --set est_gap_se=0.75

Held-out run (seeds 5000 and above, any family; thresholds must be frozen; allowed once):
    uv run python src/05_mutation_test.py --heldout --tag heldout --seeds 5000:5080 \
        --families shop,app,shop3,shop_heavy,app_small
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from my_analysis.datagen import DEV_FAMILIES, HELDOUT_FAMILIES
from my_analysis.jsonio import write_json
from my_analysis.mutations import format_summary, run_many, summarize
from my_analysis.verifiers.common import FREEZE_PATH, load_thresholds, thresholds_sha256

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--tag", required=True)
p.add_argument("--seeds", required=True, help="start:stop, stop excluded")
p.add_argument("--families", default="shop,app")
p.add_argument("--out-dir", default="mutation_results")
p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="threshold override (not when frozen)")
p.add_argument("--workers", type=int, default=2)
p.add_argument("--keys", default=None, help="comma list of scenario keys to run (clean always runs)")
p.add_argument("--heldout", action="store_true")
p.add_argument("--again", action="store_true", help="allow a second held-out run (will be logged)")
a = p.parse_args()

lo, hi = (int(x) for x in a.seeds.split(":"))
fams = a.families.split(",")
out = Path(a.out_dir)
if a.heldout:
    if lo < 5000:
        sys.exit("held-out seeds start at 5000")
    if not FREEZE_PATH.exists():
        sys.exit("thresholds are not frozen; run src/06_freeze_thresholds.py first")
    flag = out / "heldout_scored.json"
    if flag.exists() and not a.again:
        sys.exit(f"held-out scoring already done ({flag}). A second look needs --again and is logged.")
else:
    if hi > 5000:
        sys.exit("tuning runs must use seeds below 5000")
    bad = [f for f in fams if f not in DEV_FAMILIES]
    if bad:
        sys.exit(f"tuning runs use dev families only; not allowed: {bad} (held-out variants: {list(HELDOUT_FAMILIES)})")

overrides = {}
for item in a.set:
    k, v = item.split("=", 1)
    try:
        overrides[k] = json.loads(v)
    except json.JSONDecodeError:
        overrides[k] = v
t = load_thresholds(overrides or None)
keys = set(a.keys.split(",")) if a.keys else None

rows = run_many(fams, range(lo, hi), t, out / f"{a.tag}.jsonl", workers=a.workers, keys=keys)
s = summarize(rows)
s["thresholds"] = t
s["thresholds_sha256"] = thresholds_sha256() if FREEZE_PATH.exists() else None
write_json(out / f"{a.tag}_summary.json", s)
(out / f"{a.tag}_summary.md").write_text(
    format_summary(s, f"Mutation test: {a.tag}") + "\nThresholds: `" + json.dumps(t) + "`\n", encoding="utf-8")
if a.heldout:
    write_json(out / "heldout_scored.json", dict(tag=a.tag, when=datetime.now().isoformat(timespec="seconds"),
                                                 thresholds_sha256=thresholds_sha256(), repeat=bool(a.again)))
print(format_summary(s, f"Mutation test: {a.tag}"))
