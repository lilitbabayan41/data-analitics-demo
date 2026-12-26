import plotly.express as px
import streamlit as st

from common import ARM_COLORS, ARM_ORDER, chart, header, query


def trend(frame, value: str, label: str) -> None:
    frame = frame.sort_values(["VISITNUM", "arm"])
    figure = px.line(
        frame,
        x="VISIT",
        y=value,
        color="arm",
        markers=True,
        category_orders=ARM_ORDER | {"VISIT": list(frame["VISIT"].unique())},
        color_discrete_map=ARM_COLORS,
        hover_data={"n": True, value: ":.2f"},
        labels={value: label, "VISIT": ""},
    )
    chart(figure)
    st.caption("n falls as subjects leave the study. Hover for n at each visit.")
    with st.expander("Table"):
        columns = ["arm", "VISIT", "n", value]
        st.dataframe(frame[columns], hide_index=True, width="stretch")


header("Labs and vital signs")
labs, vitals = st.tabs(["Labs", "Vital signs"])

with labs:
    tests = query(
        "SELECT DISTINCT LBTESTCD, LBTEST FROM analytics.lab_trends ORDER BY LBTEST"
    )
    names = dict(zip(tests["LBTESTCD"], tests["LBTEST"], strict=True))
    codes = list(names)
    code = st.selectbox(
        "Lab test",
        codes,
        index=codes.index("ALT") if "ALT" in codes else 0,
        format_func=lambda c: f"{names[c]} ({c})",
    )
    data = query("SELECT * FROM analytics.lab_trends WHERE LBTESTCD = ?", code)
    unit = data["unit"].dropna()
    st.subheader("Mean by visit")
    trend(data, "mean_value", f"Mean ({unit.iloc[0]})" if len(unit) else "Mean")

    st.subheader("Shifts after baseline")
    shift = query(
        "SELECT arm, direction, shifted, at_risk, pct FROM analytics.lab_shift "
        "WHERE LBTESTCD = ? ORDER BY direction, arm",
        code,
    )
    if shift.empty:
        st.info("This test has no reference range, so shifts cannot be counted.")
    else:
        st.dataframe(shift.round(1), hide_index=True, width="stretch")

    st.subheader("Out-of-range values")
    outside = query(
        "SELECT s.arm, l.USUBJID, l.VISIT, l.LBDTC, l.LBSTRESN, l.LBSTNRLO, "
        "l.LBSTNRHI FROM analytics.subjects AS s "
        "JOIN raw.lb AS l ON l.USUBJID = s.USUBJID "
        "WHERE s.in_safety AND l.LBTESTCD = ? "
        "AND (l.LBSTRESN < l.LBSTNRLO OR l.LBSTRESN > l.LBSTNRHI) "
        "ORDER BY l.USUBJID, l.LBDTC",
        code,
    )
    st.caption(f"{len(outside):,} values, all visits")
    st.dataframe(outside, hide_index=True, width="stretch")

with vitals:
    all_vitals = query("SELECT * FROM analytics.vital_trends")
    left, middle, right = st.columns(3)
    test = left.selectbox("Vital sign", sorted(all_vitals["VSTESTCD"].unique()))
    data = all_vitals[all_vitals["VSTESTCD"] == test]
    positions = data["position"].fillna("Not recorded")
    position = middle.selectbox("Position", positions.value_counts().index.tolist())
    data = data[positions == position]
    change = right.toggle("Change from baseline")
    unit = data["unit"].dropna()
    suffix = f" ({unit.iloc[0]})" if len(unit) else ""
    value = "mean_change" if change else "mean_value"
    label = ("Mean change" if change else "Mean") + suffix
    rows = data.dropna(subset=[value])
    if rows.empty:
        st.info("No baseline recorded for this vital sign.")
    else:
        trend(rows, value, label)
    st.caption("Vital signs have no reference ranges in this study.")
