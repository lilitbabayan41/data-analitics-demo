"""Create the analytics views from sql/analytics/*.sql. Safe to run again."""

import sys
from pathlib import Path

import duckdb

from src.load import DB_PATH, ROOT, require_loaded

SQL_DIR = ROOT / "sql" / "analytics"


def build(db_path: Path = DB_PATH) -> list[str]:
    require_loaded(db_path)
    with duckdb.connect(str(db_path)) as con:
        con.begin()
        con.execute("CREATE SCHEMA IF NOT EXISTS analytics")
        for script in sorted(SQL_DIR.glob("*.sql")):
            con.execute(script.read_text(encoding="utf-8"))
        con.commit()
        rows = con.execute(
            "SELECT view_name FROM duckdb_views() "
            "WHERE schema_name = 'analytics' ORDER BY view_name"
        ).fetchall()
    return [name for (name,) in rows]


def main() -> int:
    try:
        names = build()
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1
    for name in names:
        print(f"analytics.{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
