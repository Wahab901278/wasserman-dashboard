"""
export.py — Page 5: Export & Validation
Preview key totals and download the generated Ops Report Excel.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS
from data.exporter import generate_ops_report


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
        f"<h2 style='color:{COLORS['navy']};margin-bottom:4px;'>Export Ops Report</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='color:{COLORS['text_muted']};margin-top:0;'>"
        f"Review computed totals, then download the auto-generated Excel file.</p>",
        unsafe_allow_html=True,
    )

    # ── Validation summary ────────────────────────────────────────────────────
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};margin-top:16px;'>Validation Checksum</h3>",
        unsafe_allow_html=True,
    )

    pc      = transformed["people_commercial"]
    summary = transformed.get("summary", {})

    checks = [
        ("Total FTE",
         str(transformed["kpis"]["current"]["total_fte"]),
         "75 (Feb validation)"),
        ("C+P Billed Out %",
         _fmt_pct(pc["Contracted + Projected"]["billed_out"]),
         "43.7% (Feb validation)"),
        ("C+P Total Annual Cost",
         _fmt_aed(pc["Contracted + Projected"]["total_annual_cost"]),
         "AED 53,039,627 (Feb validation)"),
        ("C+P Value Billed",
         _fmt_aed(pc["Contracted + Projected"]["value_billed"]),
         "AED 37,900,839 (Feb validation)"),
        ("C+P Break Even",
         _fmt_aed(pc["Contracted + Projected"]["break_even"]),
         "AED -15,138,788 (Feb validation)"),
        ("Overall Billed Out %",
         _fmt_pct(pc["Overall"]["billed_out"]),
         "65.1% (Feb validation)"),
        ("Capacity Utilisation Count",
         str(len(transformed["capacity"])),
         "75 employees (Feb validation)"),
    ]

    for metric, computed, target in checks:
        st.markdown(
            f"""<div style="
              display:flex;justify-content:space-between;align-items:center;
              padding:10px 16px;border-radius:6px;
              background:{COLORS['white']};margin-bottom:6px;
              box-shadow:0 1px 4px rgba(27,42,74,0.07);
            ">
              <span style="color:{COLORS['navy']};font-weight:600;min-width:260px;">{metric}</span>
              <span style="color:{COLORS['teal']};font-weight:700;min-width:220px;">{computed}</span>
              <span style="color:{COLORS['text_muted']};font-size:12px;">{target}</span>
            </div>""",
            unsafe_allow_html=True,
        )

    # ── Download button ───────────────────────────────────────────────────────
    st.markdown(
        f"<h3 style='color:{COLORS['navy']};margin-top:24px;'>Download</h3>",
        unsafe_allow_html=True,
    )

    try:
        excel_bytes = generate_ops_report(transformed)
        st.download_button(
            label="Download Ops Report (.xlsx)",
            data=excel_bytes,
            file_name="Ops_Report_Generated.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        st.error(f"Failed to generate export: {e}")
