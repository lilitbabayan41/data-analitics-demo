import streamlit as st

from common import header, query

header("Data quality")

issues = query("SELECT * FROM dq.issues ORDER BY domain, check_id, usubjid")

tiles = st.columns(3)
for tile, severity in zip(tiles, ["error", "warning", "info"], strict=True):
    tile.metric(severity.capitalize(), f"{(issues['severity'] == severity).sum():,}")

left, right = st.columns(2)
domains = left.multiselect("Domain", sorted(issues["domain"].unique()))
levels = right.multiselect("Severity", ["error", "warning", "info"])
if domains:
    issues = issues[issues["domain"].isin(domains)]
if levels:
    issues = issues[issues["severity"].isin(levels)]

st.subheader("By domain and check")
summary = (
    issues.groupby(["severity", "domain", "check_id"]).size().rename("records")
).reset_index()
st.dataframe(summary, hide_index=True, width="stretch")

st.subheader("Records")
st.dataframe(issues, hide_index=True, width="stretch")
st.download_button(
    "Download CSV", issues.to_csv(index=False), "dq_issues.csv", "text/csv"
)
st.caption(
    "info is not an error: an out-of-range lab is a clinical observation, and an "
    "event before the first dose can be valid history."
)
