"""Executive-style dashboard over the Chinook invoice-line mart."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Registers Plotly template name "streamlit" (placeholder colors, Streamlit-themed layout).
import streamlit.elements.plotly_chart  # noqa: F401

ROOT = Path(__file__).resolve().parent
MART_PATH = ROOT / "data" / "mart" / "fact_invoice_line.parquet"

# Streamlit replaces these sentinel hexes in Plotly when theme="streamlit" (see streamlit_plotly_theme.py).
STREAMLIT_CAT = "#000001"


def _rerun_when_theme_changes_on_server() -> None:
    """Settings → Theme does not always rerun the script; poll context and sync."""
    try:
        cur = st.context.theme.type
    except Exception:
        return
    if cur is None:
        return
    key = "_portfolio_theme_type_seen"
    prev = st.session_state.get(key)
    st.session_state[key] = cur
    if prev is not None and prev != cur:
        st.rerun()


@st.fragment(run_every=0.5)
def _theme_poll() -> None:
    _rerun_when_theme_changes_on_server()


def _plot_layout(
    *,
    title: str | None = None,
    height: int | None = None,
    margin: dict | None = None,
) -> dict:
    m = margin if margin is not None else dict(l=8, r=8, t=48 if title else 32, b=8)
    h = 400 if height is None else height
    base: dict = dict(
        template="streamlit",
        margin=m,
        height=h,
        showlegend=False,
    )
    if title:
        base["title"] = dict(text=title, x=0, xanchor="left")
    return base


@st.cache_data
def load_mart() -> pd.DataFrame:
    if not MART_PATH.exists():
        st.error(
            f"Mart not found at `{MART_PATH}`. "
            "Run `python scripts/download_data.py` then `python scripts/build_mart.py`."
        )
        st.stop()
    return pd.read_parquet(MART_PATH)


def main() -> None:
    st.set_page_config(
        page_title="Music store revenue — portfolio",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _theme_poll()

    st.subheader("Music retail revenue (sample Chinook database)")
    st.caption(
        "SQLite → analytic mart (Parquet) → Streamlit. "
        "Revenue = sum of (unit price × quantity) per invoice line. "
        "Chinook is a public practice dataset, not a real brand."
    )

    df = load_mart()
    dmin = df["invoice_date"].min().date()
    dmax = df["invoice_date"].max().date()

    with st.sidebar:
        st.markdown("**Filters**")
        st.caption("Narrow the slice; empty charts usually mean no rows in range.")
        range_dates = st.date_input("Invoice date range", value=(dmin, dmax))
        if isinstance(range_dates, tuple) and len(range_dates) == 2:
            start, end = range_dates
        else:
            start, end = dmin, dmax
        countries = sorted(df["country"].unique())
        pick = st.multiselect("Countries", options=countries, default=countries)
        st.divider()
        with st.expander("About this build"):
            st.markdown(
                """
                **Stack:** Python · pandas · SQL (in `build_mart.py`) · Parquet · Streamlit · Plotly

                **Grain:** one row per invoice line (track sold).

                **Good for interviews:** explain joins, filters, and why slices go empty.

                **Theme:** native Streamlit text + Plotly `template="streamlit"` so light/dark can track the app theme.
                """
            )

    mask = (df["invoice_date"].dt.date >= start) & (df["invoice_date"].dt.date <= end)
    sub = df.loc[mask & df["country"].isin(pick)].copy()

    rev = float(sub["line_revenue"].sum())
    orders = int(sub["invoice_id"].nunique())
    cust = int(sub["customer_id"].nunique())
    aov = rev / orders if orders else 0.0

    st.divider()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue", f"${rev:,.2f}")
    c2.metric("Orders", f"{orders:,}")
    c3.metric("Customers", f"{cust:,}")
    c4.metric("Avg order value", f"${aov:,.2f}")

    if sub.empty:
        st.warning("No rows match these filters — widen the date range or include more countries.")
        return

    left, right = st.columns(2, gap="large")
    by_country = (
        sub.groupby("country", as_index=False)["line_revenue"]
        .sum()
        .sort_values("line_revenue", ascending=False)
    )
    with left:
        fig_c = px.bar(
            by_country,
            x="country",
            y="line_revenue",
            text_auto=".2s",
            color_discrete_sequence=[STREAMLIT_CAT],
        )
        fig_c.update_traces(textposition="outside", cliponaxis=False)
        fig_c.update_layout(**_plot_layout(title="Revenue by country"))
        fig_c.update_yaxes(title="")
        st.plotly_chart(
            fig_c,
            use_container_width=True,
            config={"displayModeBar": False},
        )

    sub["_month"] = sub["invoice_date"].dt.to_period("M").dt.to_timestamp()
    by_month = sub.groupby("_month", as_index=False)["line_revenue"].sum()
    with right:
        fig_t = go.Figure()
        fig_t.add_trace(
            go.Scatter(
                x=by_month["_month"],
                y=by_month["line_revenue"],
                mode="lines+markers",
                line=dict(color=STREAMLIT_CAT, width=2.5),
                marker=dict(size=8, color=STREAMLIT_CAT, line=dict(width=0)),
            )
        )
        fig_t.update_layout(**_plot_layout(title="Revenue over time (monthly)"))
        fig_t.update_yaxes(title="")
        st.plotly_chart(
            fig_t,
            use_container_width=True,
            config={"displayModeBar": False},
        )

    st.markdown("##### Top artists by revenue")
    top_art = (
        sub.groupby("artist_name", as_index=False)["line_revenue"]
        .sum()
        .sort_values("line_revenue", ascending=False)
        .head(15)
    )
    fig_a = px.bar(
        top_art,
        x="line_revenue",
        y="artist_name",
        orientation="h",
        color_discrete_sequence=[STREAMLIT_CAT],
    )
    fig_a.update_layout(
        **_plot_layout(
            height=460,
            margin=dict(l=8, r=8, t=16, b=8),
        )
    )
    fig_a.update_yaxes(title="", categoryorder="total ascending")
    fig_a.update_xaxes(title="Revenue")
    st.plotly_chart(
        fig_a,
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.caption(
        f"Data: Chinook sample · Rows in view: {len(sub):,} invoice lines · "
        f"Built for portfolio / interview discussion, not production forecasting."
    )


if __name__ == "__main__":
    main()
