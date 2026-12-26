"""Shared helpers for the dashboard pages."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "clinical.duckdb"

# The same order and color for each arm on every page
ARMS = ["Placebo", "Xanomeline Low Dose", "Xanomeline High Dose"]
ARM_COLORS = dict(zip(ARMS, ["#257de0", "#f47230", "#00b894"], strict=True))
ARM_ORDER = {"arm": ARMS}


@st.cache_data
def _query(sql: str, params: tuple, modified: float) -> pd.DataFrame:
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute(sql, list(params)).df()


def query(sql: str, *params: object) -> pd.DataFrame:
    """Read-only query. The file time is part of the cache key, so reloads show."""
    return _query(sql, params, DB_PATH.stat().st_mtime)


def arm_sizes() -> dict[str, int]:
    frame = query("SELECT arm, big_n FROM analytics.arms")
    return dict(zip(frame["arm"], frame["big_n"], strict=True))


def header(title: str) -> None:
    st.title(title)
    st.caption(
        "Training demo on the public CDISC pilot study. Not a source of clinical "
        "findings. Arms are planned treatment, as in ADaM. DM.ACTARM records low "
        "dose as the actual treatment of 12 high dose subjects."
    )
    sizes = arm_sizes()
    st.markdown(
        "Safety population: "
        + " · ".join(f"**{arm}** N={sizes.get(arm, 0)}" for arm in ARMS)
    )


def count_of(n: int, big_n: int) -> str:
    return f"{n}/{big_n} ({100 * n / big_n:.0f}%)" if big_n else "0/0"


def chart(figure, height: int = 400) -> None:
    figure.update_layout(
        height=height,
        legend_title_text="",
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom"},
        margin={"l": 0, "r": 0, "t": 40, "b": 0},
    )
    st.plotly_chart(figure, width="stretch")
