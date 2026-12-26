"""Load the SDTM .xpt files into the DuckDB schema `raw`. Safe to run again."""

import sys
from collections.abc import Callable
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "clinical.duckdb"
DOMAINS = ("dm", "ae", "lb", "vs", "ex", "ds")


def fix_zeros(frame: pd.DataFrame) -> pd.DataFrame:
    """pandas reads an XPT zero as about 5.4e-79. Turn it back into 0."""
    numbers = frame.select_dtypes("number").columns
    frame[numbers] = frame[numbers].mask(frame[numbers].abs() < 1e-70, 0)
    return frame


def read_xpt(path: Path) -> pd.DataFrame:
    return fix_zeros(pd.read_sas(path, format="xport", encoding="cp1252"))


def load(
    raw_dir: Path = RAW_DIR,
    db_path: Path = DB_PATH,
    reader: Callable[[Path], pd.DataFrame] = read_xpt,
) -> dict[str, int]:
    """Replace every raw table in one transaction and return the row counts."""
    missing = [d for d in DOMAINS if not (raw_dir / f"{d}.xpt").exists()]
    if missing:
        raise FileNotFoundError(f"Missing files for: {', '.join(missing)}")

    counts: dict[str, int] = {}
    with duckdb.connect(str(db_path)) as con:
        con.begin()
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        for domain in DOMAINS:
            frame = reader(raw_dir / f"{domain}.xpt")
            # SAS stores a missing text value as an empty string
            frame = frame.replace("", None)
            con.register("frame", frame)
            con.execute(f"CREATE OR REPLACE TABLE raw.{domain} AS SELECT * FROM frame")
            con.unregister("frame")
            rows = con.execute(f"SELECT COUNT(*) FROM raw.{domain}").fetchone()[0]
            if rows != len(frame):
                raise RuntimeError(f"{domain}: {len(frame)} rows read, {rows} loaded")
            counts[domain] = rows
        con.commit()
    return counts


def main() -> int:
    for domain, rows in load().items():
        print(f"raw.{domain}: {rows:,} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
