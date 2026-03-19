"""
capacity.py — Page 3: Capacity Utilisation
Horizontal bar chart sorted ascending by annual utilisation, filterable by role.
"""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS, UTIL_BANDS, get_band
from components.charts import capacity_bar_chart
from components.tables import capacity_table, band_summary_cards


def render(transformed: dict) -> None:
    st.markdown(
        f"<h2 style='color:{COLORS['navy']};margin-bottom:4px;'>Capacity Utilisation</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='color:{COLORS['text_muted']};margin-top:0;'>Annual utilisation rate per person (Contracted + Projected only), sorted ascending.</p>",
        unsafe_allow_html=True,
    )

    capacity_df = transformed["capacity"]
    headcount   = transformed["headcount"]

    # ── Filter controls ───────────────────────────────────────────────────────
    roles = sorted(capacity_df["role"].dropna().unique().tolist())
    col_filter, col_band = st.columns([2, 2])

    with col_filter:
        selected_roles = st.multiselect(
            "Filter by Role",
            options=roles,
            default=[],
            placeholder="All roles",
        )

    with col_band:
        band_labels = ["All"] + [b["label"] for b in UTIL_BANDS]
        selected_band = st.selectbox("Filter by Utilisation Band", band_labels, index=0)

    df = capacity_df.copy()
    if selected_roles:
        df = df[df["role"].isin(selected_roles)]
    if selected_band != "All":
        band_def = next(b for b in UTIL_BANDS if b["label"] == selected_band)
        df = df[
            (df["annual_billed_pct"] >= band_def["min"]) &
            (df["annual_billed_pct"] <= band_def["max"])
        ]

    st.markdown(
        f"<p style='color:{COLORS['text_muted']};font-size:13px;'>"
        f"Showing <b>{len(df)}</b> of <b>{len(capacity_df)}</b> employees</p>",
        unsafe_allow_html=True,
    )

    # ── Band summary ──────────────────────────────────────────────────────────
    band_summary_cards(headcount["util_bands"])
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)

    # ── Chart ─────────────────────────────────────────────────────────────────
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};'>Annual Utilisation — All Staff</h3>",
        unsafe_allow_html=True,
    )
    if df.empty:
        st.info("No employees match the selected filters.")
    else:
        st.plotly_chart(
            capacity_bar_chart(df),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    # ── Colour legend ─────────────────────────────────────────────────────────
    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
    _render_legend()

    # ── Table ─────────────────────────────────────────────────────────────────
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};margin-top:24px;'>Detail Table</h3>",
        unsafe_allow_html=True,
    )
    capacity_table(df)


def _render_legend() -> None:
    items_html = "".join(
        f"""<span style="
          display:inline-flex;align-items:center;gap:6px;
          margin-right:20px;font-size:12px;color:{COLORS['text_dark']};
        ">
          <span style="
            display:inline-block;width:12px;height:12px;
            border-radius:2px;background:{b['color']};
          "></span>
          {b['label']} ({int(b['min']*100)}-{int(b['max']*100) if b['max'] < 999 else '100+'}%)
        </span>"""
        for b in UTIL_BANDS
    )
    st.markdown(
        f"<div style='display:flex;flex-wrap:wrap;gap:4px;'>{items_html}</div>",
        unsafe_allow_html=True,
    )
