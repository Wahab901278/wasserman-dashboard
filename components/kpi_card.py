"""
kpi_card.py — Renders a styled KPI metric card using Streamlit HTML.
No emojis. Uses CSS triangles for directional indicators.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS


def render_kpi_card(
    title: str,
    value: str,
    prev_value: str | None = None,
    delta: float | None = None,
    invert: bool = False,
    width: str = "100%",
) -> None:
    """
    Render a KPI card in the current Streamlit column.

    Args:
        title:       card heading
        value:       primary formatted value string
        prev_value:  previous month formatted value (optional)
        delta:       percentage change (float, e.g. 5.3 means +5.3%)
        invert:      if True, negative delta is good (e.g. Opportunity Cost)
        width:       CSS width (unused — card fills the column)
    """
    delta_html = ""
    if delta is not None:
        is_positive = delta >= 0
        good = is_positive if not invert else not is_positive
        color = COLORS["teal"] if good else COLORS["coral"]
        arrow = _up_arrow(color) if is_positive else _down_arrow(color)
        sign  = "+" if is_positive else ""
        delta_html = f"""
        <div style="display:flex;align-items:center;gap:6px;margin-top:4px;">
          {arrow}
          <span style="color:{color};font-size:13px;font-weight:600;">{sign}{delta:.1f}%</span>
        </div>"""

    prev_html = ""
    if prev_value is not None:
        prev_html = f"""
        <div style="color:{COLORS['text_muted']};font-size:12px;margin-top:2px;">
          Prev: {prev_value}
        </div>"""

    card_html = f"""
    <div style="
        background:{COLORS['white']};
        border-radius:10px;
        padding:20px 22px 18px;
        box-shadow:0 2px 8px rgba(27,42,74,0.10);
        border-left:4px solid {COLORS['slate']};
        min-height:120px;
    ">
      <div style="color:{COLORS['text_muted']};font-size:12px;font-weight:600;
                  letter-spacing:0.08em;text-transform:uppercase;margin-bottom:8px;">
        {title}
      </div>
      <div style="color:{COLORS['navy']};font-size:24px;font-weight:700;line-height:1.2;">
        {value}
      </div>
      {prev_html}
      {delta_html}
    </div>"""

    st.markdown(card_html, unsafe_allow_html=True)


def _up_arrow(color: str) -> str:
    return f"""<span style="
        display:inline-block;
        width:0;height:0;
        border-left:5px solid transparent;
        border-right:5px solid transparent;
        border-bottom:8px solid {color};
        vertical-align:middle;">
    </span>"""


def _down_arrow(color: str) -> str:
    return f"""<span style="
        display:inline-block;
        width:0;height:0;
        border-left:5px solid transparent;
        border-right:5px solid transparent;
        border-top:8px solid {color};
        vertical-align:middle;">
    </span>"""
