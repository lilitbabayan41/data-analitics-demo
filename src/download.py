"""Download the CDISC pilot SDTM files into data/raw/. Safe to run again."""

import shutil
import sys
import urllib.request
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
BASE_URL = (
    "https://raw.githubusercontent.com/cdisc-org/sdtm-adam-pilot-project/master/"
    "updated-pilot-submission-package/900172/m5/datasets/cdiscpilot01/tabulations/sdtm/"
)
# Expected sizes in bytes, to catch a broken or changed file
FILES = {
    "dm.xpt": 110_800,
    "ae.xpt": 1_495_680,
    "lb.xpt": 34_262_560,
    "vs.xpt": 24_014_960,
    "ex.xpt": 87_120,
    "ds.xpt": 146_800,
}


def download(name: str, size: int) -> None:
    target = RAW_DIR / name
    if target.exists() and target.stat().st_size == size:
        print(f"{name}: already downloaded")
        return

    partial = target.with_suffix(".part")
    with (
        urllib.request.urlopen(BASE_URL + name, timeout=120) as response,
        partial.open("wb") as out,
    ):
        shutil.copyfileobj(response, out)

    got = partial.stat().st_size
    if got != size:
        partial.unlink()
        raise RuntimeError(f"{name}: expected {size} bytes, got {got}")
    partial.replace(target)
    print(f"{name}: {got:,} bytes")


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name, size in FILES.items():
        download(name, size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
