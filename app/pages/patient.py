import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from common import chart, header, query


def full(values: pd.Series) -> pd.Series:
    """Complete dates only. A partial date is left empty, never guessed."""
    text = values.where(values.str.len() >= 10).str[:10]
    return pd.to_datetime(text, errors="coerce")


header("Patient profile")

subjects = query("SELECT * FROM analytics.subjects ORDER BY USUBJID")
subject = st.selectbox("Subject", subjects["USUBJID"])
person = subjects[subjects["USUBJID"] == subject].iloc[0]

first_dose = person["first_dose"]
# a table, not large tiles: arm names are too long for them
st.dataframe(
    pd.DataFrame(
        [
            {
                "Age": int(person["AGE"]),
                "Sex": person["SEX"],
                "Arm (planned)": person["arm"],
                "Actual arm": person["actual_arm"],
                "First dose": "none"
                if pd.isna(first_dose)
                else f"{first_dose:%Y-%m-%d}",
            }
        ]
    ),
    hide_index=True,
    width="stretch",
)

exposure = query(
    "SELECT EXTRT, EXDOSE, EXDOSU, EXSTDTC, EXENDTC FROM raw.ex "
    "WHERE USUBJID = ? ORDER BY EXSTDTC",
    subject,
)
events = query(
    "SELECT AEDECOD, AESEV, AESER, AEOUT, AESTDTC, AEENDTC FROM raw.ae "
    "WHERE USUBJID = ? ORDER BY AESTDTC",
    subject,
)
outside = query(
    "SELECT LBTEST, LBSTRESN, LBSTNRLO, LBSTNRHI, LBDTC, VISIT FROM raw.lb "
    "WHERE USUBJID = ? AND (LBSTRESN < LBSTNRLO OR LBSTRESN > LBSTNRHI) "
    "ORDER BY LBDTC",
    subject,
)

st.subheader("Timeline")
figure = go.Figure()


def add(rows: pd.DataFrame, name: str, label: str, start: str, end: str, color):
    """One line per record. Without an end date only the start is marked."""
    starts, ends = full(rows[start].astype("string")), full(rows[end].astype("string"))
    for text, begin, finish in zip(rows[label], starts, ends, strict=True):
        if pd.isna(begin):
            continue
        known = not pd.isna(finish)
        figure.add_scatter(
            x=[begin, finish] if known else [begin],
            y=[text, text] if known else [text],
            mode="lines+markers",
            line={"width": 6, "color": color},
            marker={"size": 9, "symbol": "circle" if known else "circle-open"},
            name=name,
            showlegend=False,
            hovertemplate=f"{name}: {text}<br>%{{x|%Y-%m-%d}}"
            + ("" if known else "<br>end date not recorded")
            + "<extra></extra>",
        )


if not exposure.empty:
    exposure["dose"] = [
        f"Dose {d:g} {u}"
        for d, u in zip(exposure["EXDOSE"], exposure["EXDOSU"], strict=True)
    ]
    add(exposure, "Exposure", "dose", "EXSTDTC", "EXENDTC", "#4a4a4a")
if not events.empty:
    add(events, "Adverse event", "AEDECOD", "AESTDTC", "AEENDTC", "#c2410c")
dates = full(outside["LBDTC"].astype("string"))
if len(outside):
    figure.add_scatter(
        x=dates,
        y=["Out-of-range lab"] * len(outside),
        mode="markers",
        marker={"size": 10, "symbol": "diamond", "color": "#6a4ce2"},
        text=outside["LBTEST"] + " " + outside["LBSTRESN"].astype(str),
        hovertemplate="%{text}<br>%{x|%Y-%m-%d}<extra></extra>",
        showlegend=False,
    )
figure.update_yaxes(autorange="reversed", type="category")
chart(figure, max(250, 120 + 30 * (events["AEDECOD"].nunique() + 3)))
st.caption(
    "Grey: exposure. Orange: adverse events. Purple diamonds: out-of-range labs. "
    "An open circle means no end date. Events with a partial start date are not "
    "drawn and appear only in the table."
)

for title, frame in (
    ("Adverse events", events),
    ("Exposure", exposure),
    ("Out-of-range labs", outside),
):
    st.subheader(f"{title} ({len(frame)})")
    st.dataframe(frame, hide_index=True, width="stretch")
