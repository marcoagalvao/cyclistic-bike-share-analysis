"""Download the Divvy monthly trip files into data/raw/.

By default the script lists the public Divvy bucket and picks the 12 most
recent monthly files, so the analysis always covers a full year (every
season). Use --end to pin a specific last month and make a run reproducible.

    python scripts/download_data.py                 # latest 12 months
    python scripts/download_data.py --end 202611    # Dec 2025 .. Nov 2026

Data provided by Lyft Bikes and Scooters, LLC under the Divvy Data License
Agreement: https://divvybikes.com/data-license-agreement
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree

BUCKET_URL = "https://divvy-tripdata.s3.amazonaws.com"
MONTHLY_KEY = re.compile(r"^(\d{6})-divvy-tripdata\.zip$")
S3_NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"


def list_monthly_files() -> list[str]:
    """Return the YYYYMM ids of every monthly file in the bucket, sorted."""
    months: list[str] = []
    token = None
    while True:
        url = f"{BUCKET_URL}/?list-type=2"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token)
        with urllib.request.urlopen(url, timeout=60) as resp:
            tree = ElementTree.fromstring(resp.read())
        for key in tree.findall("s3:Contents/s3:Key", S3_NS):
            match = MONTHLY_KEY.match(key.text or "")
            if match:
                months.append(match.group(1))
        if tree.findtext("s3:IsTruncated", namespaces=S3_NS) != "true":
            break
        token = tree.findtext("s3:NextContinuationToken", namespaces=S3_NS)
    return sorted(months)


def select_months(available: list[str], n_months: int, end: str | None) -> list[str]:
    """Pick the n consecutive months ending at `end` (or at the latest file)."""
    if end is not None:
        if end not in available:
            raise SystemExit(f"Month {end} is not published in the bucket.")
        available = [m for m in available if m <= end]
    selected = available[-n_months:]
    if len(selected) < n_months:
        raise SystemExit(f"Only {len(selected)} monthly files available, {n_months} requested.")
    return selected


def download_month(month: str, dest: Path, force: bool = False) -> Path:
    """Download one monthly zip and extract its CSV into dest."""
    csv_path = dest / f"{month}-divvy-tripdata.csv"
    if csv_path.exists() and not force:
        print(f"  {month}: already present, skipping")
        return csv_path
    url = f"{BUCKET_URL}/{month}-divvy-tripdata.zip"
    print(f"  {month}: downloading {url}")
    with urllib.request.urlopen(url, timeout=300) as resp:
        payload = resp.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        members = [
            m for m in archive.namelist()
            if m.endswith(".csv") and not m.startswith("__MACOSX")
        ]
        if len(members) != 1:
            raise RuntimeError(f"Expected one CSV in {url}, found {members}")
        # Write under a fixed name: never trust paths stored inside the archive.
        csv_path.write_bytes(archive.read(members[0]))
    return csv_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--months", type=int, default=12, help="number of months (default 12)")
    parser.add_argument("--end", help="last month to include, as YYYYMM (default: latest published)")
    parser.add_argument("--dest", type=Path, default=RAW_DIR, help="output folder (default data/raw)")
    parser.add_argument("--force", action="store_true", help="download again even if the CSV exists")
    args = parser.parse_args(argv)

    available = list_monthly_files()
    months = select_months(available, args.months, args.end)
    print(f"Selected {len(months)} months: {months[0]} .. {months[-1]}")

    args.dest.mkdir(parents=True, exist_ok=True)
    # Keep only the selected period in the folder, so the pipeline glob is exact.
    for stale in args.dest.glob("*-divvy-tripdata.csv"):
        if stale.name[:6] not in months:
            print(f"  removing {stale.name} (outside the selected period)")
            stale.unlink()
    for month in months:
        download_month(month, args.dest, force=args.force)

    manifest = {"source": BUCKET_URL, "months": months}
    (args.dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Done. Files in {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
