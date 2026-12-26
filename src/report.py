"""Weekly safety report: tables from the database plus a summary by `claude -p`.

Usage: python -m src.report [--facts-only]
Only totals are sent to Claude, never subject records.
"""

import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

from src.load import DB_PATH, ROOT

REPORTS = ROOT / "reports"

SECTIONS = {
    "Safety population": "SELECT arm, big_n FROM analytics.arms ORDER BY arm",
    "Disposition": "SELECT arm, reason, n, big_n, ROUND(pct, 1) AS pct "
    "FROM analytics.disposition WHERE reason IN ('COMPLETED', 'ADVERSE EVENT', "
    "'DEATH') ORDER BY reason, arm",
    "Subjects with treatment-emergent adverse events": "SELECT * "
    "FROM analytics.ae_overview ORDER BY arm",
    "Five most frequent terms per arm": "SELECT arm, AEDECOD, subjects, big_n, "
    "ROUND(pct, 1) AS pct FROM analytics.ae_incidence QUALIFY ROW_NUMBER() OVER "
    "(PARTITION BY arm ORDER BY subjects DESC, AEDECOD) <= 5 "
    "ORDER BY arm, subjects DESC, AEDECOD",
    "Data quality findings": "SELECT severity, domain, check_id, COUNT(*) AS records "
    "FROM dq.issues GROUP BY ALL ORDER BY ALL",
}

PROMPT = (
    "The input is safety tables from a training demo on the public CDISC pilot "
    "study. Write a weekly safety summary of at most 200 words: key differences "
    "between arms, then data quality points to follow up. Use only numbers that "
    "appear in the tables. Do not calculate new ones, do not claim statistical "
    "significance or causality. Plain markdown, no title."
)


def facts(db_path: Path = DB_PATH) -> str:
    lines: list[str] = []
    with duckdb.connect(str(db_path), read_only=True) as con:
        for title, sql in SECTIONS.items():
            cursor = con.execute(sql)
            columns = [c[0] for c in cursor.description]
            lines += [f"## {title}", "", f"| {' | '.join(columns)} |"]
            lines.append("|" + "---|" * len(columns))
            lines += [f"| {' | '.join(map(str, row))} |" for row in cursor.fetchall()]
            lines.append("")
    return "\n".join(lines)


def unknown_numbers(summary: str, tables: str) -> list[str]:
    """Numbers in the summary that are not in the tables."""

    def numbers(text: str) -> set[str]:
        return set(re.findall(r"\d+(?:\.\d+)?", text.replace(",", "")))

    return sorted(numbers(summary) - numbers(tables), key=float)


def find_claude() -> str:
    """The CLI from PATH, or the copy that ships with the desktop app."""
    found = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    if not found:
        app = Path.home() / "Library/Application Support/Claude/claude-code"
        copies = sorted(
            app.glob("*/**/claude.app/Contents/MacOS/claude"),
            key=lambda p: p.stat().st_mtime,
        )
        found = str(copies[-1]) if copies else None
    if not found:
        raise FileNotFoundError("claude CLI not found. Set CLAUDE_BIN to its path.")
    return found


def summarize(tables: str) -> str:
    command = [
        find_claude(),
        "-p",
        PROMPT,
        # text in, text out: no tools, MCP servers, settings or saved session
        "--tools",
        "",
        "--strict-mcp-config",
        "--setting-sources",
        "",
        "--no-session-persistence",
    ]
    with tempfile.TemporaryDirectory() as empty:
        result = subprocess.run(
            command,
            input=tables,
            cwd=empty,
            check=False,
            capture_output=True,
            text=True,
            timeout=300,
        )
    if result.returncode != 0:
        raise RuntimeError(f"claude failed: {(result.stderr or result.stdout)[-500:]}")
    return result.stdout.strip()


def main(args: list[str]) -> int:
    tables = facts()
    if "--facts-only" in args:
        print(tables)
        return 0

    try:
        summary = summarize(tables)
    except (FileNotFoundError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return 1

    unknown = unknown_numbers(summary, tables)
    check = (
        f"**Check:** these numbers are not in the tables: {', '.join(unknown)}."
        if unknown
        else "Every number in the summary also appears in the tables. "
        "This does not check that it is used correctly."
    )
    today = dt.date.today().isoformat()
    REPORTS.mkdir(exist_ok=True)
    output = REPORTS / f"weekly_{today}.md"
    output.write_text(
        f"# Weekly safety report, {today}\n\n"
        "Training demo. Not a source of clinical findings.\n\n"
        f"## Summary (written by Claude, review before use)\n\n{summary}\n\n"
        f"{check}\n\n{tables}",
        encoding="utf-8",
    )
    print(f"Wrote {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
