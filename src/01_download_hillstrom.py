#!/usr/bin/env python3
"""Download the Hillstrom MineThatData e-mail experiment CSV, byte for byte.

Usage (from the project root):
    python3 src/01_download_hillstrom.py [--out PATH] [--force]

Default output: data/raw/hillstrom_email.csv. An existing file is never
overwritten unless --force is given. The file is saved exactly as served (no
re-encoding), then its SHA-256 is compared with the checksum recorded for this
project. Exit code 0 = match, 3 = different, 1 = other error.
"""
import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

URL = (
    "http://www.minethatdata.com/"
    "Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
)
EXPECTED_SHA256 = "0e5893329d8b93cefecc571777672028290ab69865718020c78c7284f291aece"
DEFAULT_OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "hillstrom_email.csv"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--force", action="store_true", help="overwrite an existing file")
    args = ap.parse_args()

    if args.out.exists() and not args.force:
        print(f"{args.out} already exists. Not overwriting (use --force).", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)

    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    args.out.write_bytes(raw)

    digest = hashlib.sha256(raw).hexdigest()
    print(f"Saved {len(raw)} bytes to {args.out}")
    print(f"SHA-256 {digest}")
    if digest == EXPECTED_SHA256:
        print("MATCH with the checksum recorded for this project.")
        return 0
    print("DIFFERENT from the checksum recorded for this project. See data/README.md.", file=sys.stderr)
    return 3


if __name__ == "__main__":
    sys.exit(main())
