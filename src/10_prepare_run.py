#!/usr/bin/env python3
"""Set up runs/<name>/ for /analyse-test (reuse path only).

Usage (from the project root):
    uv run python src/10_prepare_run.py --run NAME --reuse-design FOLDER --reuse-expectation FILE

Copies FOLDER/design.json (data_file and checksum_file rebased to the run folder),
FOLDER/codebook.json and FILE (as expectation.md) into runs/NAME/, and writes
runs/NAME/record.md with SHA-256 values and the design diff. Refuses a non-empty
run folder. Reads no data rows. No randomness, so there is no seed.
"""
import argparse
import subprocess
import sys
from pathlib import Path

from my_analysis.runprep import RunSetupError, prepare_run

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--reuse-design", required=True)
    ap.add_argument("--reuse-expectation", required=True)
    a = ap.parse_args()
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    try:
        r = prepare_run(ROOT, a.run, a.reuse_design, a.reuse_expectation, git_head=head or "unknown")
    except RunSetupError as e:
        print(f"refused: {e}. Nothing was written.", file=sys.stderr)
        return 1
    print("seed: none (no randomness)")
    print(f"wrote {r['run'].relative_to(ROOT)}/: design.json, codebook.json, expectation.md, record.md")
    print(f"design.json keys rebased: {', '.join(r['changed']) or 'none'}")
    for k, v in r["sha256"].items():
        print(f"sha256 {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
