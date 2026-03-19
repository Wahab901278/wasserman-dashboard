"""
monthly_quarterly.py — Page 4: Monthly & Quarterly Utilisation
Heatmap table + line chart for selected employees.
"""

import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS
from components.charts import monthly_heatmap, monthly_line_chart
from components.tables import monthly_table


def render(transformed: dict) -> None:
    st.markdown(
        f"<h2 style='color:{COLORS['navy']};margin-bottom:4px;'>Monthly & Quarterly Utilisation</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='color:{COLORS['text_muted']};margin-top:0;'>Monthly utilisation per person (Contracted + Projected only).</p>",
        unsafe_allow_html=True,
    )

    monthly_df = transformed["monthly"]

    # ── Colour band legend ────────────────────────────────────────────────────
    st.markdown(
        f"""<div style="display:flex;gap:24px;margin-bottom:16px;">
          <span style="font-size:12px;color:{COLORS['text_muted']};">
            <span style="color:{COLORS['coral']};font-weight:700;">Red</span> = 0-50% (Critical)
          </span>
          <span style="font-size:12px;color:{COLORS['text_muted']};">
            <span style="color:{COLORS['amber']};font-weight:700;">Amber</span> = 50-75% (Watch)
          </span>
          <span style="font-size:12px;color:{COLORS['text_muted']};">
            <span style="color:{COLORS['teal']};font-weight:700;">Teal</span> = 75-100% (On Track)
          </span>
          <span style="font-size:12px;color:{COLORS['text_muted']};">
            <span style="color:{COLORS['navy']};font-weight:700;">Navy</span> = 100%+ (Over-utilised)
          </span>
        </div>""",
        unsafe_allow_html=True,
    )

    # ── Tabs: Heatmap / Table / Line Chart ────────────────────────────────────
    tab1, tab2, tab3 = st.tabs(["Heatmap", "Table", "Line Chart"])

    with tab1:
        st.markdown(
            f"<h3 style='color:{COLORS['navy']};'>Monthly Utilisation Heatmap</h3>",
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            monthly_heatmap(monthly_df),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with tab2:
        st.markdown(
            f"<h3 style='color:{COLORS['navy']};'>Monthly Utilisation Table</h3>",
            unsafe_allow_html=True,
        )
        monthly_table(monthly_df)

    with tab3:
        st.markdown(
            f"<h3 style='color:{COLORS['navy']};'>Monthly Trajectory</h3>",
            unsafe_allow_html=True,
        )
        all_names = sorted(monthly_df["name"].tolist())
        selected = st.multiselect(
            "Select employees to compare",
            options=all_names,
            default=all_names[:3] if len(all_names) >= 3 else all_names,
            max_selections=10,
        )
        if selected:
            st.plotly_chart(
                monthly_line_chart(monthly_df, selected),
                use_container_width=True,
                config={"displayModeBar": False},
            )
        else:
            st.info("Select at least one employee to view their monthly trajectory.")

    # ── Quarterly Summary ─────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};'>Quarterly Summary</h3>",
        unsafe_allow_html=True,
    )
    _render_quarterly_summary(monthly_df)


def _render_quarterly_summary(monthly_df: pd.DataFrame) -> None:
    q_cols = ["q1_util", "q2_util", "q3_util", "q4_util"]
    q_labels = ["Q1 (Jan-Mar)", "Q2 (Apr-Jun)", "Q3 (Jul-Sep)", "Q4 (Oct-Dec)"]

    avgs = {q: monthly_df[q].mean() * 100 for q in q_cols if q in monthly_df.columns}

    cols = st.columns(4)
    for col, (q_key, q_label) in zip(cols, zip(q_cols, q_labels)):
        val = avgs.get(q_key, 0)
        if val <= 50:
            color = COLORS["coral"]
        elif val <= 75:
            color = COLORS["amber"]
        elif val <= 100:
            color = COLORS["teal"]
        else:
            color = COLORS["navy"]

        col.markdown(f"""
        <div style="
          background:{COLORS['white']};border-radius:8px;
          padding:14px 16px;
          box-shadow:0 2px 6px rgba(27,42,74,0.08);
          border-top:3px solid {color};
        ">
          <div style="color:{COLORS['text_muted']};font-size:11px;font-weight:600;
                      text-transform:uppercase;letter-spacing:0.06em;">
            {q_label}
          </div>
          <div style="color:{COLORS['navy']};font-size:22px;font-weight:700;margin-top:4px;">
            {val:.1f}%
          </div>
          <div style="color:{COLORS['text_muted']};font-size:12px;">Team Average</div>
        </div>""", unsafe_allow_html=True)
