import pytest

from src.load import DB_PATH
from src.report import SECTIONS, facts, unknown_numbers


def test_unknown_numbers_are_listed() -> None:
    tables = "| Placebo | 65 | 86 | 9.3 |"
    assert unknown_numbers("65 of 86 (9.3%)", tables) == []
    assert unknown_numbers("76% of 86", tables) == ["76"]


@pytest.mark.skipif(not DB_PATH.exists(), reason="database not loaded")
def test_facts_have_every_section_and_no_subject_ids() -> None:
    text = facts()
    assert all(f"## {title}" in text for title in SECTIONS)
    assert "01-7" not in text
