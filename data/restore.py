"""Restore just the primary analysis inputs, without replacing existing files."""

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

RAW = Path(__file__).resolve().parent / "raw"
# Relative destination, public URL, decoded bytes, SHA-256 of original capture.
INPUTS = {
    "units": (
        "units/drugproducts-q3-2026.csv",
        "https://download.medicaid.gov/data/drugproducts-q3-2026.csv",
        338003941,
        "9e91d82332202789c2c1d7a281ca47991f5c35dc63f0866fbe755b26264867b5",
    ),
    "sdud": (
        "0/sdud2025_updated11242026.csv",
        "https://download.medicaid.gov/data/sdud2025_updated11242026.csv",
        509785751,
        "967c142333655e00d53b061ca8728bddc0155305aeb10cc1077fe8e2fce6a88a",
    ),
    "nadac": (
        "1/nadac-national-average-drug-acquisition-cost-12-23-2026.csv",
        "https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-23-2026.csv",
        133485403,
        "64aeddf6bacf658003a6ee7de71bcc340da07482b6987ed949159070c0b05101",
    ),
    "nadac2025": (
        "aligned/nadac.csv",
        "https://download.medicaid.gov/data/nadac-national-average-drug-acquisition-cost-12-31-2025.csv",
        139475442,
        "317c0387d2005b18ade760029bf61b3ff5a3aab74ef96e322d319432c410ed80",
    ),
    "partd": (
        "2/partd.csv",
        "https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv",
        5326806,
        "5dcc9d7bd7d7f88d9f6b24485c06d961ed6d70f9aa6deffa50dd47a6854c2a55",
    ),
    "rxnorm": (
        "3/rx.zip",
        "https://download.nlm.nih.gov/rxnorm/RxNorm_full_prescribe_12072026.zip",
        75153777,
        "aed29ece757239fb5fab943ae4ac779576b781c13631b497ad0f370885389487",
    ),
    "costplus": (
        "costplus/cpd.json",
        "https://api.costplusdrugs.com/pricelist/cpd",
        4150819,
        "acae94e25fc5acf8fd9c91477f746ccceb859948b807b4c81643aad9288b5bea",
    ),
}


def verify(path, size, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or not a regular file: {path}")
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    length = path.stat().st_size
    if (length, actual) != (size, expected):
        raise ValueError(
            f"expected {size} bytes SHA256 {expected}, got {length} bytes SHA256 {actual}"
        )


def restore(name, root, check, snapshot):
    relative, url, size, expected = INPUTS[name]
    dest = root / relative
    if check or dest.exists() or dest.is_symlink():
        verify(dest, size, expected)
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=dest.parent, prefix=".restore-") as tmp:
            if name == "costplus" and snapshot:
                if snapshot.startswith("https://"):
                    url = snapshot
                else:
                    with Path(snapshot).open("rb") as source:
                        tmp.write(source.read(size + 1))
                    tmp.flush()
                    url = None
            if url:
                subprocess.run(
                    [
                        "curl",
                        "-q",
                        "--proto",
                        "=https",
                        "--fail",
                        "--silent",
                        "--show-error",
                        "--location",
                        "--compressed",
                        "--retry",
                        "3",
                        "--connect-timeout",
                        "20",
                        "--max-time",
                        "900",
                        "--output",
                        tmp.name,
                        "--url",
                        url,
                    ],
                    check=True,
                )
            verify(Path(tmp.name), size, expected)
            os.link(tmp.name, dest)  # Atomic and fails if a concurrent writer won.
    print(f"OK {expected}  {dest}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=RAW)
    parser.add_argument("--only", nargs="+", choices=INPUTS, default=list(INPUTS))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="offline verification only")
    mode.add_argument(
        "--cpd-snapshot", help="exact cpd.json file path or public HTTPS URL"
    )
    args = parser.parse_args()
    failed = False
    for name in dict.fromkeys(args.only):
        try:
            restore(name, args.raw_dir, args.check, args.cpd_snapshot)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"FAILED {name}: {error}", file=sys.stderr)
            if name == "costplus":
                print(
                    "Exact CPD capture required. See data/RESTORE.md.", file=sys.stderr
                )
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
