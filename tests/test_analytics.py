"""Check the analysis rules on a few made-up subjects."""

from pathlib import Path

import duckdb
import pytest

from src.build import build

TABLES = {
    "dm": "USUBJID, ARM, ACTARM, AGE, SEX, RACE, ETHNIC",
    "ex": "USUBJID, EXSTDTC",
    "ds": "USUBJID, DSCAT, DSDECOD",
    "ae": "USUBJID, AESEQ, AEBODSYS, AEDECOD, AESEV, AESER, AEREL, AESTDTC, AESDTH",
    "lb": "USUBJID, LBTESTCD, LBBLFL, LBSTRESN, LBSTNRLO, LBSTNRHI, VISITNUM, LBTEST, LBSTRESU, VISIT",
    "vs": "USUBJID, VSTESTCD, VSSTRESU, VSSTRESN, VISITNUM, VISIT, VSPOS, VSBLFL",
}
NUMBERS = {"AGE", "AESEQ", "LBSTRESN", "LBSTNRLO", "LBSTNRHI", "VSSTRESN", "VISITNUM"}


def person(subject: str, arm: str) -> tuple:
    return (subject, arm, arm, 70, "F", "WHITE", "NOT HISPANIC OR LATINO")


def event(seq: int, subject: str, start: str, severity: str = "MILD") -> tuple:
    return (subject, seq, "NERVOUS", "HEADACHE", severity, "N", "NONE", start, "N")


ROWS = {
    "dm": [person("S1", "A"), person("S2", "A"), person("S3", "Screen Failure")],
    "ex": [("S1", "2013-03-10"), ("S2", "2013-03-10")],
    "ds": [("S1", "DISPOSITION EVENT", "COMPLETED")],
    "ae": [
        event(1, "S1", "2013-03-10"),
        event(2, "S1", "2013-04-01", "SEVERE"),
        event(3, "S2", "2013-03-09"),  # the day before the first dose
        event(4, "S2", "2013-02"),  # partial, clearly before
    ],
    "lb": [
        ("S1", "ALT", "Y", 20, 6, 34, 1, "Alanine", "U/L", "WEEK"),
        ("S1", "ALT", None, 99, 6, 34, 2, "Alanine", "U/L", "WEEK"),
        (
            "S2",
            "ALT",
            "Y",
            50,
            6,
            34,
            1,
            "Alanine",
            "U/L",
            "WEEK",
        ),  # already high at baseline
        ("S2", "ALT", None, 60, 6, 34, 2, "Alanine", "U/L", "WEEK"),
    ],
    "vs": [
        ("S1", "PULSE", "BEATS/MIN", 60, 3, "BASELINE", "SUPINE", "Y"),
        ("S1", "PULSE", "BEATS/MIN", 80, 3, "BASELINE", "SUPINE", "Y"),
    ],
}


@pytest.fixture
def db(tmp_path: Path) -> Path:
    path = tmp_path / "test.duckdb"
    with duckdb.connect(str(path)) as con:
        con.execute("CREATE SCHEMA raw")
        for table, columns in TABLES.items():
            names = columns.split(", ")
            typed = ", ".join(
                f"{n} {'DOUBLE' if n in NUMBERS else 'VARCHAR'}" for n in names
            )
            con.execute(f"CREATE TABLE raw.{table} ({typed})")
            marks = ", ".join("?" for _ in names)
            con.executemany(f"INSERT INTO raw.{table} VALUES ({marks})", ROWS[table])
    build(path)
    build(path)
    return path


def query(db: Path, sql: str) -> list[tuple]:
    with duckdb.connect(str(db), read_only=True) as con:
        return con.execute(sql).fetchall()


def test_screen_failures_are_excluded(db: Path) -> None:
    assert query(db, "SELECT arm, big_n FROM analytics.arms") == [("A", 2)]


def test_incidence_counts_subjects_after_first_dose(db: Path) -> None:
    sql = "SELECT subjects, big_n, pct FROM analytics.ae_incidence"
    assert query(db, sql) == [(1, 2, 50.0)]


def test_partial_date_in_the_dose_month_is_kept_and_flagged(db: Path) -> None:
    with duckdb.connect(str(db)) as con:
        con.execute(
            "INSERT INTO raw.ae VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            event(5, "S2", "2013-03"),
        )
    sql = "SELECT date_partial, onset_day FROM analytics.teae WHERE AESEQ = 5"
    assert query(db, sql) == [(True, None)]


def test_subject_is_counted_at_worst_severity(db: Path) -> None:
    sql = "SELECT severity, subjects FROM analytics.ae_severity"
    assert query(db, sql) == [("SEVERE", 1)]


def test_lab_shift_skips_subjects_outside_at_baseline(db: Path) -> None:
    sql = "SELECT at_risk, shifted FROM analytics.lab_shift WHERE direction = 'HIGH'"
    assert query(db, sql) == [(1, 1)]


def test_vital_signs_average_within_subject(db: Path) -> None:
    assert query(db, "SELECT n, mean_value FROM analytics.vital_trends") == [(1, 70.0)]


def test_lab_trend_averages_by_arm_and_visit(db: Path) -> None:
    sql = "SELECT VISITNUM, n, mean_value FROM analytics.lab_trends ORDER BY VISITNUM"
    assert query(db, sql) == [(1.0, 2, 35.0), (2.0, 2, 79.5)]


def test_missing_severity_is_not_counted_as_mild(db: Path) -> None:
    with duckdb.connect(str(db)) as con:
        con.execute("UPDATE raw.ae SET AESEV = NULL")
    sql = "SELECT severity, subjects FROM analytics.ae_severity"
    assert query(db, sql) == [("NOT RECORDED", 1)]
