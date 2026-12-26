"""Run data quality checks and save the findings to dq.issues.

Usage: python -m src.quality [DOMAIN ...]   (no arguments checks every domain)
"""

import sys
from pathlib import Path

import duckdb

from src.load import DB_PATH, DOMAINS

# Missing values: "required" is an error, "expected" is a warning
REQUIRED = {
    "dm": ("USUBJID", "AGE", "SEX", "ARM"),
    "ae": ("USUBJID", "AESEQ", "AETERM", "AEDECOD", "AESTDTC", "AESEV", "AESER"),
    "lb": ("USUBJID", "LBSEQ", "LBTESTCD", "LBDTC"),
    "vs": ("USUBJID", "VSSEQ", "VSTESTCD", "VSDTC"),
    "ex": ("USUBJID", "EXSEQ", "EXTRT", "EXDOSE", "EXSTDTC"),
    "ds": ("USUBJID", "DSSEQ", "DSDECOD", "DSSTDTC"),
}
EXPECTED = {"dm": ("RFICDTC",), "ex": ("EXENDTC",)}
DATE_PAIRS = {"ae": ("AESTDTC", "AEENDTC"), "ex": ("EXSTDTC", "EXENDTC")}
START_DATES = {"ae": "AESTDTC", "ex": "EXSTDTC", "ds": "DSSTDTC"}


def record_key(domain: str) -> str:
    """SQL text that identifies a record inside its subject."""
    if domain == "dm":
        return "NULL"
    return f"CAST(CAST(r.{domain.upper()}SEQ AS BIGINT) AS VARCHAR)"


def full_date(column: str) -> str:
    """SQL date for a complete --DTC value. Partial dates give NULL, never a guess."""
    text = f"CAST({column} AS VARCHAR)"
    return f"CASE WHEN LENGTH({text}) >= 10 THEN TRY_CAST(LEFT({text}, 10) AS DATE) END"


def checks(domain: str) -> list[tuple[str, str, str, str]]:
    """Return (check_id, severity, message SQL, FROM and WHERE SQL) for a domain."""
    table = f"raw.{domain} AS r"
    found: list[tuple[str, str, str, str]] = []

    for severity, check_id, columns in (
        ("error", "missing_required", REQUIRED[domain]),
        ("warning", "missing_expected", EXPECTED.get(domain, ())),
    ):
        for column in columns:
            found.append(
                (
                    check_id,
                    severity,
                    f"'{column} is missing'",
                    f"FROM {table} WHERE r.{column} IS NULL",
                )
            )

    key = "r.USUBJID" if domain == "dm" else f"r.USUBJID, r.{domain.upper()}SEQ"
    found.append(
        (
            "duplicate_key",
            "error",
            "'Key appears more than once'",
            f"FROM {table} QUALIFY COUNT(*) OVER (PARTITION BY {key}) > 1",
        )
    )

    if domain != "dm":
        found.append(
            (
                "not_in_dm",
                "error",
                "'Subject is not in DM'",
                (
                    f"FROM {table} WHERE r.USUBJID IS NOT NULL AND NOT EXISTS "
                    "(SELECT 1 FROM raw.dm AS d WHERE d.USUBJID = r.USUBJID)"
                ),
            )
        )

    if domain in START_DATES:
        start = START_DATES[domain]
        text = f"CAST(r.{start} AS VARCHAR)"
        found.append(
            (
                "partial_date",
                "warning",
                f"'{start} is partial: ' || {text}",
                f"FROM {table} WHERE LENGTH({text}) < 10",
            )
        )

    if domain in DATE_PAIRS:
        start, end = DATE_PAIRS[domain]
        found.append(
            (
                "end_before_start",
                "error",
                f"'{end} ' || r.{end} || ' is before {start} ' || r.{start}",
                (
                    f"FROM {table} "
                    f"WHERE {full_date('r.' + end)} < {full_date('r.' + start)}"
                ),
            )
        )

    if domain == "ae":
        # Events before the first dose are legitimate history, so only "info"
        found.append(
            (
                "before_first_dose",
                "info",
                "'Started ' || r.AESTDTC || ', before first dose ' || f.first_dose",
                (
                    f"FROM {table} JOIN (SELECT USUBJID, "
                    f"MIN({full_date('EXSTDTC')}) AS first_dose FROM raw.ex "
                    "GROUP BY USUBJID) AS f ON f.USUBJID = r.USUBJID "
                    f"WHERE {full_date('r.AESTDTC')} < f.first_dose"
                ),
            )
        )

    if domain == "ae":
        found.append(
            (
                "fatal_not_serious",
                "error",
                "'AESDTH is Y but AESER is N'",
                f"FROM {table} WHERE r.AESDTH = 'Y' AND r.AESER = 'N'",
            )
        )

    if domain == "lb":
        found.append(
            (
                "out_of_range",
                "info",
                (
                    "r.LBTESTCD || ' ' || r.LBSTRESN || ' is outside ' || "
                    "COALESCE(CAST(r.LBSTNRLO AS VARCHAR), '') || ' to ' || "
                    "COALESCE(CAST(r.LBSTNRHI AS VARCHAR), '')"
                ),
                (
                    f"FROM {table} "
                    "WHERE r.LBSTRESN < r.LBSTNRLO OR r.LBSTRESN > r.LBSTNRHI"
                ),
            )
        )

    return found


def run_checks(db_path: Path = DB_PATH, domains: tuple[str, ...] = DOMAINS) -> None:
    """Replace the findings for the given domains in one transaction."""
    unknown = sorted(set(domains) - set(DOMAINS))
    if unknown:
        raise ValueError(f"Unknown domain: {', '.join(unknown)}")

    with duckdb.connect(str(db_path)) as con:
        con.begin()
        con.execute("CREATE SCHEMA IF NOT EXISTS dq")
        con.execute(
            "CREATE TABLE IF NOT EXISTS dq.issues (domain VARCHAR, check_id VARCHAR, "
            "severity VARCHAR, usubjid VARCHAR, record_key VARCHAR, message VARCHAR)"
        )
        for domain in domains:
            con.execute("DELETE FROM dq.issues WHERE domain = ?", [domain.upper()])
            for check_id, severity, message, source in checks(domain):
                con.execute(
                    f"INSERT INTO dq.issues SELECT '{domain.upper()}', '{check_id}', "
                    f"'{severity}', r.USUBJID, {record_key(domain)}, {message} "
                    f"{source}"
                )
        con.commit()


def main(args: list[str]) -> int:
    domains = tuple(a.lower() for a in args) or DOMAINS
    try:
        run_checks(domains=domains)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1

    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        names = [d.upper() for d in domains]
        rows = con.execute(
            "SELECT domain, check_id, severity, COUNT(*) FROM dq.issues "
            "WHERE list_contains(?, domain) GROUP BY ALL ORDER BY ALL",
            [names],
        ).fetchall()
    print(f"Checked: {', '.join(names)}")
    for domain, check_id, severity, count in rows:
        print(f"{domain:3} {check_id:18} {severity:8} {count:>6,}")
    if not rows:
        print("No issues found")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
