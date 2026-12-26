"""Dashboard entry point: `streamlit run app/Home.py`."""

import streamlit as st

from common import DB_PATH

st.set_page_config(page_title="Clinical safety dashboard", layout="wide")

if not DB_PATH.exists():
    st.error(
        "No database. Run src/download.py, then `python -m src.load`, "
        "`python -m src.quality` and `python -m src.build`."
    )
    st.stop()

st.navigation(
    [
        st.Page("pages/overview.py", title="Overview", default=True),
        st.Page("pages/adverse_events.py", title="Adverse events"),
        st.Page("pages/labs_vitals.py", title="Labs and vitals"),
        st.Page("pages/data_quality.py", title="Data quality"),
        st.Page("pages/patient.py", title="Patient profile"),
    ]
).run()
