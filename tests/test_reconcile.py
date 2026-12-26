import pytest

from src.load import DB_PATH, RAW_DIR
from src.reconcile import main

NEEDED = [DB_PATH, RAW_DIR / "adsl.xpt", RAW_DIR / "adae.xpt"]


@pytest.mark.skipif(not all(p.exists() for p in NEEDED), reason="data not loaded")
def test_totals_match_adam_and_name_the_variable(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main() == 0
    output = capsys.readouterr().out
    assert "N vs TRT01A" in output
    assert "actual arm" not in output
