"""Write reports/data_dictionary.md from the column labels in the .xpt files."""

import sys

import pandas as pd

from src.load import DOMAINS, RAW_DIR, ROOT

OUTPUT = ROOT / "reports" / "data_dictionary.md"


def describe(domain: str) -> list[str]:
    with pd.read_sas(
        RAW_DIR / f"{domain}.xpt", format="xport", encoding="cp1252", iterator=True
    ) as reader:
        lines = [
            f"## raw.{domain} ({reader.nobs:,} rows)",
            "",
            "| Column | Type | Label |",
            "|---|---|---|",
        ]
        for field in reader.fields:
            name, kind, label = (
                v.decode("cp1252").strip() if isinstance(v, bytes) else v
                for v in (field["name"], field["ntype"], field["label"])
            )
            kind = "text" if kind in ("char", 2) else "number"
            lines.append(f"| {name} | {kind} | {label} |")
    return [*lines, ""]


def main() -> int:
    lines = ["# Data dictionary", ""]
    for domain in DOMAINS:
        lines += describe(domain)
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
