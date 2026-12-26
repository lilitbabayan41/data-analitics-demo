import plotly.express as px
import streamlit as st

from common import ARM_COLORS, ARM_ORDER, ARMS, chart, count_of, header, query

header("Study overview")

totals = query(
    "SELECT (SELECT COUNT(*) FROM raw.dm) AS screened, "
    "COUNT(*) AS enrolled, COUNT(*) FILTER (WHERE in_safety) AS safety "
    "FROM analytics.subjects"
).iloc[0]
disposition = query("SELECT arm, reason, n, big_n, pct FROM analytics.disposition")
completed = disposition[disposition["reason"] == "COMPLETED"]["n"].sum()

tiles = st.columns(4)
tiles[0].metric("Screened", int(totals["screened"]))
tiles[1].metric("Screen failures", int(totals["screened"] - totals["enrolled"]))
tiles[2].metric("Safety population", int(totals["safety"]))
share = 100 * completed / totals["safety"]
tiles[3].metric(f"Completed (n={int(completed)})", f"{share:.0f}%")

st.subheader("Demographics")
age = query("SELECT * FROM analytics.demographics_age").set_index("arm")
st.dataframe(age.reindex(ARMS).round(1), width="stretch")

categories = query("SELECT * FROM analytics.demographics_categories")
categories["value_n"] = [
    count_of(n, big_n)
    for n, big_n in zip(categories["n"], categories["big_n"], strict=True)
]
table = categories.pivot(index=["variable", "value"], columns="arm", values="value_n")
st.dataframe(table.reindex(columns=ARMS).fillna("0"), width="stretch")

st.subheader("Disposition")
figure = px.bar(
    disposition,
    x="pct",
    y="reason",
    color="arm",
    barmode="group",
    orientation="h",
    category_orders=ARM_ORDER,
    color_discrete_map=ARM_COLORS,
    hover_data={"n": True, "big_n": True, "pct": ":.1f"},
    labels={"pct": "% of arm", "reason": "", "big_n": "N"},
)
figure.update_yaxes(categoryorder="total ascending")
chart(figure, 500)

with st.expander("Table"):
    st.dataframe(disposition, hide_index=True, width="stretch")
