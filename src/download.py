"""Download the CDISC pilot files into data/raw/. Safe to run again.

Usage: python src/download.py [--adam]   (--adam: the two files used for checking)
"""

import shutil
import sys
import urllib.request
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
BASE_URL = (
    "https://raw.githubusercontent.com/cdisc-org/sdtm-adam-pilot-project/master/"
    "updated-pilot-submission-package/900172/m5/datasets/cdiscpilot01/"
)
SDTM = "tabulations/sdtm/"
ADAM = "analysis/adam/datasets/"
# Expected sizes in bytes, to catch a broken or changed file
FILES = {
    "dm.xpt": 110_800,
    "ae.xpt": 1_495_680,
    "lb.xpt": 34_262_560,
    "vs.xpt": 24_014_960,
    "ex.xpt": 87_120,
    "ds.xpt": 146_800,
}
ADAM_FILES = {"adsl.xpt": 114_640, "adae.xpt": 713_600}


def download(folder: str, name: str, size: int) -> None:
    target = RAW_DIR / name
    if target.exists() and target.stat().st_size == size:
        print(f"{name}: already downloaded")
        return

    partial = target.with_suffix(".part")
    with (
        urllib.request.urlopen(BASE_URL + folder + name, timeout=120) as response,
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
    adam = "--adam" in sys.argv[1:]
    folder, files = (ADAM, ADAM_FILES) if adam else (SDTM, FILES)
    for name, size in files.items():
        download(folder, name, size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
