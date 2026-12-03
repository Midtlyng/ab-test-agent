#!/usr/bin/env python3
"""Intake for a real-data run (plan section 5.1).

Usage (from the project root):
    uv run python src/07_intake.py [--codebook data/hillstrom_codebook.json] [--out .] [--force]

Asks 10 short questions one at a time, shows column names only (never rows),
repeats the answers back and asks "Is this right?". On "yes" it writes
design.json and codebook.json ({"columns": ...}) to --out. Existing files are
not overwritten unless --force is given. No random numbers are used, so there
is no seed.
"""
import argparse
import sys
from pathlib import Path

from my_analysis.intake import load_source_codebook, run_intake, write_outputs

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codebook", type=Path, default=ROOT / "data" / "hillstrom_codebook.json")
    ap.add_argument("--out", type=Path, default=ROOT)
    ap.add_argument("--force", action="store_true", help="overwrite existing design.json / codebook.json")
    a = ap.parse_args()

    out = a.out.resolve()
    if not a.force and ((out / "design.json").exists() or (out / "codebook.json").exists()):
        print(f"design.json or codebook.json already exists in {out}. Use --force to replace them.")
        return 1
    codebook = load_source_codebook(a.codebook)
    try:
        design = run_intake(codebook, root=ROOT)
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Nothing was written.")
        return 1
    if design is None:
        return 1
    for p in write_outputs(out, design, codebook, force=a.force):
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
