"""
people_commercial.py — Page 2: People x Commercial
Financial summary per status category with bar chart.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS, SECTION_FILTERS
from components.charts import commercial_bar_chart
from components.tables import people_commercial_table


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
        f"<h2 style='color:{COLORS['navy']};margin-bottom:4px;'>People x Commercial</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='color:{COLORS['text_muted']};margin-top:0;'>Financial breakdown by project status category.</p>",
        unsafe_allow_html=True,
    )

    pc = transformed["people_commercial"]

    # ── Overview bar chart ────────────────────────────────────────────────────
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};margin-top:16px;'>Value Billed by Category</h3>",
        unsafe_allow_html=True,
    )
    st.plotly_chart(
        commercial_bar_chart(pc),
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.markdown("---")

    # ── Section tabs ──────────────────────────────────────────────────────────
    section_names = list(SECTION_FILTERS.keys())
    tabs = st.tabs(section_names)

    for tab, section in zip(tabs, section_names):
        with tab:
            data = pc.get(section, {})
            _render_section(section, data)


def _render_section(section: str, data: dict) -> None:
    total_fte    = data.get("total_fte", 0)
    billed_out   = data.get("billed_out", 0) or 0
    annual_cost  = data.get("total_annual_cost", 0) or 0
    value_billed = data.get("value_billed", 0) or 0
    break_even   = data.get("break_even")
    annual_bill  = data.get("annual_billable")
    opp_cost     = data.get("opportunity_cost")

    # Metric cards row
    c1, c2, c3 = st.columns(3)
    with c1:
        _metric_card("Total FTE", str(int(total_fte)))
        st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
        _metric_card("Billed Out", _fmt_pct(billed_out))
    with c2:
        _metric_card("Total Annual Cost", _fmt_aed(annual_cost))
        st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
        _metric_card("Value Billed", _fmt_aed(value_billed))
    with c3:
        if break_even is not None:
            color = COLORS["teal"] if break_even >= 0 else COLORS["coral"]
            _metric_card("Break Even", _fmt_aed(break_even), accent_color=color)
        if opp_cost is not None:
            st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
            color = COLORS["teal"] if (opp_cost or 0) >= 0 else COLORS["coral"]
            _metric_card("Opportunity Cost", _fmt_aed(opp_cost), accent_color=color)
        if annual_bill is not None:
            st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
            _metric_card("Annual Billable Value", _fmt_aed(annual_bill))

    # Summary table
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    st.markdown(
        f"<h4 style='color:{COLORS['slate']};'>Summary</h4>",
        unsafe_allow_html=True,
    )
    people_commercial_table(data)


def _fmt_pct(val) -> str:
    if val is None:
        return "—"
    return f"{val * 100:.1f}%"


def _fmt_aed(val) -> str:
    if val is None:
        return "—"
    sign = "-" if val < 0 else ""
    return f"{sign}AED {abs(val):,.0f}"


def _metric_card(title: str, value: str, accent_color: str = None) -> None:
    accent = accent_color or COLORS["slate"]
    st.markdown(f"""
    <div style="
      background:{COLORS['white']};border-radius:8px;
      padding:14px 16px;
      box-shadow:0 2px 6px rgba(27,42,74,0.08);
      border-left:3px solid {accent};
    ">
      <div style="color:{COLORS['text_muted']};font-size:11px;font-weight:600;
                  text-transform:uppercase;letter-spacing:0.06em;">
        {title}
      </div>
      <div style="color:{COLORS['navy']};font-size:18px;font-weight:700;margin-top:4px;">
        {value}
      </div>
    </div>""", unsafe_allow_html=True)
