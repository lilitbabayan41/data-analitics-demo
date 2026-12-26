"""Compare key totals of the analytics views with the ADaM ADSL and ADAE files."""

import sys

import duckdb
import pandas as pd

from src.load import DB_PATH, RAW_DIR, read_xpt


def compare(label: str, ours: dict, theirs: dict) -> bool:
    ok = True
    for key in sorted(set(ours) | set(theirs)):
        a, b = ours.get(key, 0), theirs.get(key, 0)
        ok = ok and a == b
        print(f"{'ok  ' if a == b else 'DIFF'} {label:22} {key:22} {a:>6} {b:>6}")
    return ok


def by_arm(frame: pd.DataFrame, column: str) -> dict:
    return frame.groupby(column)["USUBJID"].nunique().to_dict()


def main() -> int:
    paths = [RAW_DIR / "adsl.xpt", RAW_DIR / "adae.xpt"]
    if not all(p.exists() for p in paths):
        print("Run: python src/download.py --adam", file=sys.stderr)
        return 1
    adsl, adae = (read_xpt(p) for p in paths)
    safety = adsl[adsl["SAFFL"] == "Y"]
    teae = adae[adae["TRTEMFL"] == "Y"]

    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        subjects = con.execute(
            "SELECT USUBJID, arm, planned_arm FROM analytics.subjects WHERE in_safety"
        ).df()
        events = con.execute("SELECT arm, USUBJID FROM analytics.teae").df()

    print(f"     {'check':22} {'arm':22} {'ours':>6} {'ADaM':>6}")
    results = [
        compare("N, actual arm", by_arm(subjects, "arm"), by_arm(safety, "TRT01A")),
        compare(
            "N, planned arm",
            by_arm(subjects, "planned_arm"),
            by_arm(safety, "TRT01P"),
        ),
        compare("subjects with TEAE", by_arm(events, "arm"), by_arm(teae, "TRTA")),
        compare(
            "TEAE records",
            events.groupby("arm").size().to_dict(),
            teae.groupby("TRTA").size().to_dict(),
        ),
    ]
    return 0 if all(results) else 2


if __name__ == "__main__":
    sys.exit(main())
