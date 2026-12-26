from pathlib import Path

import duckdb
import pandas as pd
import pytest

from src.load import DOMAINS, fix_zeros, load


def fake_reader(path: Path) -> pd.DataFrame:
    return pd.DataFrame({"USUBJID": ["S1", "S2"], "NOTE": ["ok", ""]})


def test_load_is_repeatable_and_nulls_empty_text(tmp_path: Path) -> None:
    for domain in DOMAINS:
        (tmp_path / f"{domain}.xpt").touch()
    db_path = tmp_path / "test.duckdb"

    load(tmp_path, db_path, fake_reader)
    counts = load(tmp_path, db_path, fake_reader)

    assert counts == dict.fromkeys(DOMAINS, 2)
    with duckdb.connect(str(db_path), read_only=True) as con:
        nulls = con.execute("SELECT COUNT(*) FROM raw.dm WHERE NOTE IS NULL")
        assert nulls.fetchone()[0] == 1


def test_load_reports_missing_files(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="dm"):
        load(tmp_path, tmp_path / "test.duckdb", fake_reader)


def test_xpt_zero_is_restored() -> None:
    frame = fix_zeros(pd.DataFrame({"X": [5.4e-79, 1.5, None]}))
    assert frame["X"].tolist()[:2] == [0, 1.5]
    assert pd.isna(frame["X"][2])
