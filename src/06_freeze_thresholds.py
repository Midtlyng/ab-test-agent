"""Freeze (or inspect) the verifier thresholds.

    uv run python src/06_freeze_thresholds.py --set est_gap_se=0.75 --set cap_rule=keep_half
    uv run python src/06_freeze_thresholds.py --show
    uv run python src/06_freeze_thresholds.py --check

Freezing writes src/my_analysis/verifiers/thresholds.json and thresholds.sha256. After that every
verifier run refuses to start if the file changes, and held-out scoring becomes possible.
Run it once, at the end of Loop A.
"""
import argparse
import json
import sys

from my_analysis.verifiers.common import (DEFAULT_THRESHOLDS, FREEZE_PATH, THRESHOLDS_PATH,
                                          FrozenThresholdsChanged, freeze_thresholds,
                                          load_thresholds, thresholds_sha256)

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
p.add_argument("--show", action="store_true")
p.add_argument("--check", action="store_true")
a = p.parse_args()

if a.show or a.check:
    try:
        t = load_thresholds()
    except FrozenThresholdsChanged as e:
        print("FREEZE BROKEN:", e)
        sys.exit(1)
    print(json.dumps(t, indent=2))
    print("frozen:", FREEZE_PATH.exists(), "| sha256:", thresholds_sha256())
    sys.exit(0)

if FREEZE_PATH.exists():
    print("Already frozen. Refusing to change. (Delete thresholds.sha256 only with a logged reason.)")
    sys.exit(1)
t = dict(DEFAULT_THRESHOLDS)
t.update(load_thresholds())
for item in a.set:
    k, v = item.split("=", 1)
    if k not in DEFAULT_THRESHOLDS:
        sys.exit(f"unknown threshold {k}")
    try:
        t[k] = json.loads(v)
    except json.JSONDecodeError:
        t[k] = v
h = freeze_thresholds(t)
print("Frozen. sha256 =", h)
print(json.dumps({k: t[k] for k in DEFAULT_THRESHOLDS}, indent=2))
