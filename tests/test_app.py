"""Every page loads against the study database, and the filters work."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from common import DB_PATH

HOME = str(Path(__file__).resolve().parents[1] / "app" / "Home.py")
PAGES = ["overview", "adverse_events", "labs_vitals", "data_quality", "patient"]

pytestmark = pytest.mark.skipif(not DB_PATH.exists(), reason="database not loaded")


def open_page(name: str) -> AppTest:
    app = AppTest.from_file(HOME, default_timeout=60).run()
    return app.switch_page(f"pages/{name}.py").run()


@pytest.mark.parametrize("name", PAGES)
def test_page_loads(name: str) -> None:
    app = open_page(name)
    assert not app.exception
    assert not app.error
    assert "Training demo" in app.caption[0].value


def test_adverse_event_filters() -> None:
    app = open_page("adverse_events")
    app.multiselect[1].select("SEVERE")
    app.checkbox[0].check().run()
    assert not app.exception


def test_every_lab_test_and_vital_sign_renders() -> None:
    app = open_page("labs_vitals")
    for index in range(len(app.selectbox[0].options)):
        app.selectbox[0].select_index(index).run()
        assert not app.exception, app.selectbox[0].value
    for index in range(len(app.selectbox[1].options)):
        app.selectbox[1].select_index(index).run()
        app.toggle[0].set_value(True).run()
        assert not app.exception, app.selectbox[1].value


def test_data_quality_filter() -> None:
    app = open_page("data_quality")
    app.multiselect[1].select("error").run()
    assert list(app.dataframe[0].value["records"]) == [3]


@pytest.mark.parametrize("index", [0, 50, 150, 253])
def test_patient_profiles(index: int) -> None:
    app = open_page("patient")
    app.selectbox[0].select_index(index).run()
    assert not app.exception


def test_header_footnotes_the_actual_arm() -> None:
    assert "DM.ACTARM" in open_page("overview").caption[0].value


def test_height_change_explains_the_missing_chart() -> None:
    app = open_page("labs_vitals")
    app.selectbox[1].select("HEIGHT").run()
    app.toggle[0].set_value(True).run()
    assert "No baseline" in app.info[-1].value
