"""
overview.py — Page 1: Executive Overview
KPI cards + headcount breakdown + utilisation band summary
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS
from components.kpi_card import render_kpi_card
from components.charts   import band_summary_donut, headcount_bar
from components.tables   import band_summary_cards


def _fmt_aed(val) -> str:
    if val is None:
        return "—"
    sign = "-" if val < 0 else ""
    return f"{sign}AED {abs(val):,.0f}"


def _fmt_pct(val) -> str:
    if val is None:
        return "—"
    return f"{val * 100:.1f}%"


def render(transformed: dict) -> None:
    st.markdown(
        f"<h2 style='color:{COLORS['navy']};margin-bottom:4px;'>Executive Overview</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='color:{COLORS['text_muted']};margin-top:0;'>Key metrics for the current reporting period.</p>",
        unsafe_allow_html=True,
    )

    kpis     = transformed["kpis"]
    cur      = kpis["current"]
    prev     = kpis["previous"]
    headcount = transformed["headcount"]

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    st.markdown("---")
    c1, c2, c3, c4 = st.columns(4)

    def _delta(cur_val, prev_val):
        if prev is None or prev_val is None or prev_val == 0:
            return None
        return (cur_val - prev_val) / abs(prev_val) * 100

    with c1:
        render_kpi_card(
            title="Total FTE",
            value=str(cur["total_fte"]),
            prev_value=str(prev["total_fte"]) if prev else None,
            delta=_delta(cur["total_fte"], prev["total_fte"] if prev else None),
        )

    with c2:
        render_kpi_card(
            title="Overall Utilisation",
            value=_fmt_pct(cur["avg_utilisation"]),
            prev_value=_fmt_pct(prev["avg_utilisation"]) if prev else None,
            delta=_delta(cur["avg_utilisation"], prev["avg_utilisation"] if prev else None),
        )

    with c3:
        render_kpi_card(
            title="Break Even Status",
            value=_fmt_aed(cur["break_even"]),
            prev_value=_fmt_aed(prev["break_even"]) if prev else None,
            delta=_delta(cur["break_even"], prev["break_even"] if prev else None),
            invert=False,
        )

    with c4:
        render_kpi_card(
            title="Opportunity Cost",
            value=_fmt_aed(cur["opportunity_cost"]),
            prev_value=_fmt_aed(prev["opportunity_cost"]) if prev else None,
            delta=_delta(cur["opportunity_cost"], prev["opportunity_cost"] if prev else None),
            invert=True,   # negative = gap is smaller = good
        )

    st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)

    # ── Headcount ─────────────────────────────────────────────────────────────
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};'>Headcount</h3>",
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.2, 1])

    with left:
        st.markdown(
            f"<h4 style='color:{COLORS['slate']};'>Staff by Level</h4>",
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            headcount_bar(headcount["by_role"]),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with right:
        st.markdown(
            f"<h4 style='color:{COLORS['slate']};'>Utilisation Distribution</h4>",
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            band_summary_donut(headcount["util_bands"]),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    # ── Band Counts ───────────────────────────────────────────────────────────
    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
    band_summary_cards(headcount["util_bands"])

    # ── Contracted vs Projected vs Pipeline Split ─────────────────────────────
    st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};'>Billed Status Breakdown</h3>",
        unsafe_allow_html=True,
    )

    pc = transformed["people_commercial"]
    sections = ["Contracted", "Projected", "Pipeline", "Unbilled"]
    section_cols = st.columns(len(sections))

    for col, section in zip(section_cols, sections):
        data = pc.get(section, {})
        billed_out = data.get("billed_out", 0) or 0
        value_billed = data.get("value_billed", 0) or 0
        with col:
            st.markdown(
                f"""<div style="
                  background:{COLORS['white']};border-radius:8px;
                  padding:14px 16px;
                  box-shadow:0 2px 6px rgba(27,42,74,0.08);
                  border-top:3px solid {COLORS['slate']};
                ">
                  <div style="color:{COLORS['text_muted']};font-size:11px;
                              font-weight:600;text-transform:uppercase;letter-spacing:0.06em;">
                    {section}
                  </div>
                  <div style="color:{COLORS['navy']};font-size:20px;font-weight:700;margin-top:6px;">
                    {billed_out*100:.1f}%
                  </div>
                  <div style="color:{COLORS['text_muted']};font-size:12px;margin-top:2px;">
                    AED {value_billed:,.0f}
                  </div>
                </div>""",
                unsafe_allow_html=True,
            )
