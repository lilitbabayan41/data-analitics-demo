"""Plant known errors and check that each one is found."""

import shutil
from pathlib import Path

import duckdb
import pytest

from src.build import build
from src.load import DB_PATH
from src.quality import run_checks

CLEAN = {
    "dm": {
        "USUBJID": "S1",
        "AGE": 70,
        "SEX": "F",
        "ARM": "Placebo",
        "RFICDTC": "2013-01-01",
    },
    "ae": {
        "USUBJID": "S1",
        "AESEQ": 1,
        "AETERM": "HEADACHE",
        "AEDECOD": "HEADACHE",
        "AESTDTC": "2013-02-01",
        "AEENDTC": "2013-02-03",
        "AESEV": "MILD",
        "AESER": "N",
        "AESDTH": "N",
    },
    "lb": {
        "USUBJID": "S1",
        "LBSEQ": 1,
        "LBTESTCD": "ALT",
        "LBDTC": "2013-02-01",
        "LBSTRESN": 20.0,
        "LBSTNRLO": 6.0,
        "LBSTNRHI": 34.0,
    },
    "vs": {"USUBJID": "S1", "VSSEQ": 1, "VSTESTCD": "PULSE", "VSDTC": "2013-02-01"},
    "ex": {
        "USUBJID": "S1",
        "EXSEQ": 1,
        "EXTRT": "PLACEBO",
        "EXDOSE": 0,
        "EXSTDTC": "2013-01-10",
        "EXENDTC": "2013-03-01",
    },
    "ds": {
        "USUBJID": "S1",
        "DSSEQ": 1,
        "DSDECOD": "COMPLETED",
        "DSSTDTC": "2013-03-01",
    },
}

# (domain, changes to a copy of the clean record, expected check)
PLANTED = [
    ("ae", {"AESEQ": 2, "AETERM": None}, "missing_required"),
    ("ex", {"EXSEQ": 2, "EXENDTC": None}, "missing_expected"),
    ("vs", {}, "duplicate_key"),
    ("lb", {"USUBJID": "GHOST"}, "not_in_dm"),
    ("ds", {"DSSEQ": 2, "DSSTDTC": "2013-03"}, "partial_date"),
    ("ae", {"AESEQ": 3, "AEENDTC": "2013-01-15"}, "end_before_start"),
    ("ae", {"AESEQ": 4, "AESTDTC": "2013-01-02"}, "before_first_dose"),
    ("lb", {"LBSEQ": 2, "LBSTRESN": 99.0}, "out_of_range"),
    ("ae", {"AESEQ": 5, "AESDTH": "Y"}, "fatal_not_serious"),
    ("ae", {"AESEQ": 6, "AEENDTC": "2013-02-30"}, "invalid_date"),
]


def insert(con: duckdb.DuckDBPyConnection, domain: str, record: dict) -> None:
    columns = ", ".join(record)
    marks = ", ".join("?" for _ in record)
    con.execute(
        f"INSERT INTO raw.{domain} ({columns}) VALUES ({marks})", list(record.values())
    )


def issues(db_path: Path) -> list[tuple]:
    with duckdb.connect(str(db_path), read_only=True) as con:
        return con.execute(
            "SELECT domain, check_id, usubjid, record_key FROM dq.issues"
        ).fetchall()


@pytest.fixture
def clean_db(tmp_path: Path) -> Path:
    db_path = tmp_path / "clean.duckdb"
    types = {str: "VARCHAR", int: "DOUBLE", float: "DOUBLE"}
    with duckdb.connect(str(db_path)) as con:
        con.execute("CREATE SCHEMA raw")
        for domain, record in CLEAN.items():
            columns = ", ".join(f"{k} {types[type(v)]}" for k, v in record.items())
            con.execute(f"CREATE TABLE raw.{domain} ({columns})")
            insert(con, domain, record)
    return db_path


def test_clean_data_has_no_issues(clean_db: Path) -> None:
    run_checks(clean_db)
    assert issues(clean_db) == []


@pytest.mark.parametrize(("domain", "changes", "check_id"), PLANTED)
def test_planted_error_is_found(
    clean_db: Path, domain: str, changes: dict, check_id: str
) -> None:
    with duckdb.connect(str(clean_db)) as con:
        insert(con, domain, CLEAN[domain] | changes)

    run_checks(clean_db)
    run_checks(clean_db)  # running again must not add duplicates

    found = [row for row in issues(clean_db) if row[1] == check_id]
    assert {row[0] for row in found} == {domain.upper()}
    # a duplicate is reported once for each of the two records
    assert len(found) == (2 if check_id == "duplicate_key" else 1)


def test_unknown_domain_is_rejected(clean_db: Path) -> None:
    with pytest.raises(ValueError, match="xx"):
        run_checks(clean_db, ("xx",))


@pytest.mark.skipif(not DB_PATH.exists(), reason="study database not loaded")
def test_planted_errors_in_a_copy_of_the_study(tmp_path: Path) -> None:
    copy = tmp_path / "copy.duckdb"
    shutil.copy(DB_PATH, copy)
    run_checks(copy)
    before = set(issues(copy))

    with duckdb.connect(str(copy)) as con:
        # One made-up subject per planted error, so each finding is new
        for number, (domain, changes, _) in enumerate(PLANTED):
            subject = f"TEST-{number}"
            if changes.get("USUBJID") != "GHOST":
                insert(con, "dm", CLEAN["dm"] | {"USUBJID": subject})
                insert(con, "ex", CLEAN["ex"] | {"USUBJID": subject})
                changes = changes | {"USUBJID": subject}
            record = CLEAN[domain] | changes
            if domain == "vs":
                insert(con, domain, record)  # first of the duplicate pair
            if domain == "ex":
                record = record | {"EXSEQ": 2}
            insert(con, domain, record)

    run_checks(copy)
    new = {(row[0], row[1]) for row in set(issues(copy)) - before}
    assert {(d.upper(), check) for d, _, check in PLANTED} <= new


def test_partial_end_date_is_flagged(clean_db: Path) -> None:
    with duckdb.connect(str(clean_db)) as con:
        insert(con, "ae", CLEAN["ae"] | {"AESEQ": 2, "AEENDTC": "2013-02"})
    run_checks(clean_db)
    assert ("AE", "partial_date", "S1", "2") in issues(clean_db)


def test_subject_without_a_complete_first_dose_is_flagged(clean_db: Path) -> None:
    with duckdb.connect(str(clean_db)) as con:
        con.execute("UPDATE raw.ex SET EXSTDTC = '2013-01'")
    run_checks(clean_db)
    found = [row for row in issues(clean_db) if row[1] == "no_first_dose"]
    assert found == [("EX", "no_first_dose", "S1", "1")]


def test_checks_before_load_create_no_database(tmp_path: Path) -> None:
    missing = tmp_path / "none.duckdb"
    with pytest.raises(FileNotFoundError, match="src.load"):
        run_checks(missing)
    with pytest.raises(FileNotFoundError, match="src.load"):
        build(missing)
    assert not missing.exists()
