"""
tables.py — Styled table renderers for the dashboard.
Uses Streamlit's st.dataframe / st.markdown for display.
"""

from __future__ import annotations
import pandas as pd
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS, get_band, SECTION_FILTERS

MONTH_KEYS   = ["jan", "feb", "mar", "apr", "may", "jun",
                "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _fmt_aed(val) -> str:
    if val is None or val != val:
        return "—"
    return f"AED {val:,.0f}"


def _fmt_pct(val) -> str:
    if val is None or val != val:
        return "—"
    return f"{val * 100:.1f}%"


def _fmt_pct_monthly(val) -> str:
    """Monthly values are already in percentage format (e.g., 33.33)."""
    if val is None or val != val:
        return "—"
    return f"{val:.1f}%"


# ── People x Commercial Summary Table ────────────────────────────────────────

def people_commercial_table(section_data: dict) -> None:
    """Render a clean summary table for one People x Commercial section."""
    rows = []
    key_map = [
        ("Total FTE",            "total_fte",         "number"),
        ("Billed Out %",         "billed_out",        "pct"),
        ("Total Annual Cost",    "total_annual_cost", "aed"),
        ("Value Billed",         "value_billed",      "aed"),
        ("Break Even",           "break_even",        "aed"),
        ("Annual Billable Value","annual_billable",    "aed"),
        ("Opportunity Cost",     "opportunity_cost",  "aed"),
    ]
    for label, key, fmt in key_map:
        val = section_data.get(key)
        if val is None:
            formatted = "—"
        elif fmt == "number":
            formatted = str(int(val)) if val else "0"
        elif fmt == "pct":
            formatted = _fmt_pct(val)
        else:
            formatted = _fmt_aed(val)
        rows.append({"Metric": label, "Value": formatted})

    df = pd.DataFrame(rows)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Metric": st.column_config.TextColumn(width="medium"),
            "Value":  st.column_config.TextColumn(width="medium"),
        },
    )


# ── Capacity Utilisation Table ────────────────────────────────────────────────

def capacity_table(capacity_df: pd.DataFrame) -> None:
    """Sortable, styled capacity utilisation table."""
    df = capacity_df[["rank", "name", "role", "annual_billed_pct"]].copy()
    df.columns = ["#", "Name", "Role", "Annual Billed %"]
    df["Annual Billed %"] = df["Annual Billed %"].apply(lambda v: f"{v*100:.1f}%")

    if "prev_annual_billed_pct" in capacity_df.columns and capacity_df["prev_annual_billed_pct"].notna().any():
        df["Prev Month %"] = capacity_df["prev_annual_billed_pct"].apply(
            lambda v: _fmt_pct(v) if pd.notna(v) else "—"
        )
        df["Change"] = capacity_df["change_pct"].apply(
            lambda v: f"{v:+.1f}%" if pd.notna(v) and v is not None else "—"
        )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )


# ── Monthly Utilisation Table ─────────────────────────────────────────────────

def monthly_table(monthly_df: pd.DataFrame) -> None:
    """Styled monthly utilisation table with conditional formatting."""
    month_cols = [f"{m}_pct" for m in MONTH_KEYS]
    display_cols = {
        "name": "Name",
        "role": "Role",
        **{f"{m}_pct": MONTH_LABELS[i] for i, m in enumerate(MONTH_KEYS)},
        "q1_util": "Q1",
        "q2_util": "Q2",
        "q3_util": "Q3",
        "q4_util": "Q4",
    }
    df = monthly_df[[c for c in display_cols if c in monthly_df.columns]].copy()
    df = df.rename(columns=display_cols)

    # Format values
    for label in MONTH_LABELS:
        if label in df.columns:
            df[label] = df[label].apply(lambda v: f"{v:.1f}%" if pd.notna(v) else "0.0%")

    for q in ["Q1", "Q2", "Q3", "Q4"]:
        if q in df.columns:
            df[q] = df[q].apply(lambda v: f"{v*100:.1f}%" if pd.notna(v) else "0.0%")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )


# ── Band Summary Cards (inline HTML) ─────────────────────────────────────────

def band_summary_cards(headcount_bands: list) -> None:
    """Render small band-count cards in a horizontal row."""
    band_colors_map = {
        "Under 26%": COLORS["coral"],
        "26–50%":    COLORS["coral"],
        "50–75%":    COLORS["amber"],
        "75–100%":   COLORS["teal"],
        "Over 100%": COLORS["navy"],
    }

    cols = st.columns(len(headcount_bands))
    for col, band in zip(cols, headcount_bands):
        bg = band_colors_map.get(band["label"], COLORS["slate"])
        col.markdown(f"""
        <div style="
          background:{bg};color:#fff;
          border-radius:8px;padding:12px 10px;
          text-align:center;
        ">
          <div style="font-size:22px;font-weight:700;">{band['count']}</div>
          <div style="font-size:11px;margin-top:2px;">{band['label']}</div>
          <div style="font-size:11px;">{band['pct']:.0f}% of team</div>
        </div>""", unsafe_allow_html=True)
