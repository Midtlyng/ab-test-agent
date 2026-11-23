"""Run the verifier checks on one experiment folder and apply the verdict rule.

The folder needs data.csv, design.json, codebook.json and results/analysis.json.
Check 5 also needs report.md.

    --core-only   run checks 1, 2, 3, 4 and 6 (no report needed). Prints a provisional
                  verdict and writes verdict_core.json. The orchestrator uses this to
                  know which verdict word the report must carry.
    (default)     run all six checks and write verdict.json.

Exit code 0 = VERIFIED, 1 = NOT VERIFIED.
"""
import argparse
import sys
from pathlib import Path

from my_analysis.jsonio import write_json
from my_analysis.verdict import compute_verdict
from my_analysis.verifiers import run_all as RA
from my_analysis.verifiers.common import load_experiment, load_thresholds

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("folder")
p.add_argument("--core-only", action="store_true")
a = p.parse_args()
folder = Path(a.folder)
t = load_thresholds()

if a.core_only:
    core = RA.run_core(load_experiment(folder), t)
    v = compute_verdict(core)
    write_json(folder / "verdict_core.json", dict(verdict=v["verdict"], failed=v["failed"],
                                                  warnings=v["warnings"], checks=core, thresholds=t))
    checks = core
    verdict, failed, warnings = v["verdict"], v["failed"], v["warnings"]
    print("(provisional: check_narration not run)")
else:
    doc = RA.run_all(folder, thresholds=t)
    checks, verdict, failed, warnings = doc["checks"], doc["verdict"], doc["failed"], doc["warnings"]

for name, r in checks.items():
    mark = {"pass": "PASS", "fail": "FAIL", "na": "n/a "}[r["status"]] + (" (warning)" if r["warn"] else "")
    print(f"{name:22s} {mark:16s} {r['summary']}")
print(f"\nVerdict: {verdict}" + (f"  failed: {', '.join(failed)}" if failed else ""))
if warnings:
    print("Warnings:", ", ".join(warnings))
sys.exit(0 if verdict == "VERIFIED" else 1)
