import pandas as pd
import plotly.express as px
import streamlit as st

from common import (
    ARM_COLORS,
    ARM_ORDER,
    ARMS,
    arm_sizes,
    chart,
    count_of,
    header,
    query,
)

header("Adverse events")

events = query("SELECT * FROM analytics.teae")
sizes = arm_sizes()

overview = query("SELECT * FROM analytics.ae_overview").set_index("arm")
overview = overview.reindex(ARMS)
st.dataframe(
    pd.DataFrame(
        {
            label: [count_of(int(overview.at[a, col]), sizes[a]) for a in ARMS]
            for label, col in (
                ("Any event", "with_any"),
                ("Serious or fatal", "with_serious"),
                ("Fatal", "with_fatal"),
                ("Severe", "with_severe"),
            )
        },
        index=ARMS,
    ),
    width="stretch",
)

first, second, third = st.columns([3, 2, 1])
systems = first.multiselect("Body system", sorted(events["AEBODSYS"].dropna().unique()))
severities = second.multiselect("Severity", ["MILD", "MODERATE", "SEVERE"])
top = third.number_input("Top terms", 5, 30, 10)
serious_only = st.checkbox("Serious or fatal only")

filtered = events
if systems:
    filtered = filtered[filtered["AEBODSYS"].isin(systems)]
if severities:
    filtered = filtered[filtered["AESEV"].isin(severities)]
if serious_only:
    filtered = filtered[(filtered["AESER"] == "Y") | (filtered["AESDTH"] == "Y")]

st.subheader("Incidence by preferred term")
if filtered.empty:
    st.info("No events match these filters.")
else:
    terms = filtered.groupby("AEDECOD")["USUBJID"].nunique().nlargest(int(top)).index
    # every arm for every term, so a zero is shown as zero
    full = pd.MultiIndex.from_product([terms, ARMS], names=["AEDECOD", "arm"])
    counts = (
        filtered[filtered["AEDECOD"].isin(terms)]
        .groupby(["AEDECOD", "arm"])["USUBJID"]
        .nunique()
        .reindex(full, fill_value=0)
        .rename("subjects")
        .reset_index()
    )
    counts["N"] = counts["arm"].map(sizes)
    counts["pct"] = 100 * counts["subjects"] / counts["N"]
    figure = px.bar(
        counts,
        x="pct",
        y="AEDECOD",
        color="arm",
        barmode="group",
        orientation="h",
        category_orders=ARM_ORDER | {"AEDECOD": list(terms)},
        color_discrete_map=ARM_COLORS,
        hover_data={"subjects": True, "N": True, "pct": ":.1f"},
        labels={"pct": "% of subjects", "AEDECOD": ""},
    )
    chart(figure, 120 + 55 * len(terms))
    with st.expander("Table"):
        st.dataframe(counts, hide_index=True, width="stretch")

st.subheader("Worst severity per subject")
severity = query("SELECT * FROM analytics.ae_severity")
figure = px.bar(
    severity,
    x="arm",
    y="pct",
    color="severity",
    category_orders=ARM_ORDER
    | {"severity": ["MILD", "MODERATE", "SEVERE", "NOT RECORDED"]},
    # ordered values: one hue, light to dark
    color_discrete_map={
        "MILD": "#a9cdf5",
        "MODERATE": "#4b93e3",
        "SEVERE": "#14518f",
        "NOT RECORDED": "#9a9a9a",
    },
    hover_data={"subjects": True, "big_n": True, "pct": ":.1f"},
    labels={"pct": "% of subjects", "arm": "", "big_n": "N"},
)
figure.update_traces(marker_line_color="white", marker_line_width=2)
chart(figure)

st.subheader("Day of first event")
onset = query("SELECT * FROM analytics.ae_onset").set_index("arm")
st.dataframe(onset.reindex(ARMS), width="stretch")

st.caption(
    "Treatment-emergent events. Rates are not adjusted for exposure, and "
    "discontinuation differs a lot between arms. Onset covers only subjects with "
    "a dated event. The severity chart and onset table ignore the filters."
)
