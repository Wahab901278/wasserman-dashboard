"""
app.py — Wasserman ME Ops Dashboard
Main Streamlit entry point.

Run with:  streamlit run app.py
"""

import streamlit as st
import io
import sys, os

sys.path.insert(0, os.path.dirname(__file__))

from config import COLORS
from data.loader      import load_phoenix
from data.transformer import transform
from views import overview, people_commercial, capacity, monthly_quarterly, export

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Wasserman ME Ops Dashboard",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  /* ── Fonts ── */
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
  @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0&display=block');

  /* Restore Material Icons so the sidebar toggle renders as an icon, not text */
  .material-symbols-rounded {{
    font-family: 'Material Symbols Rounded' !important;
    font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
    font-size: 18px;
    line-height: 1;
    display: inline-block;
    font-style: normal;
    font-weight: normal;
    text-transform: none;
    letter-spacing: normal;
    white-space: nowrap;
    -webkit-font-smoothing: antialiased;
  }}

  html, body, [class*="css"], .stApp, .stMarkdown, .stDataFrame,
  button:not(.material-symbols-rounded), input, select, textarea,
  label, p, span:not(.material-symbols-rounded), div, h1, h2, h3, h4 {{
    font-family: 'Poppins', sans-serif !important;
  }}

  /* ── Background ── */
  .stApp {{
    background-color: {COLORS['bg']};
  }}

  /* ── Main content text — always dark ── */
  .block-container {{
    padding-top: 1.5rem;
  }}
  .block-container p,
  .block-container span,
  .block-container label,
  .block-container h1,
  .block-container h2,
  .block-container h3,
  .block-container h4 {{
    color: {COLORS['text_dark']};
  }}

  /* ── Sidebar ── */
  section[data-testid="stSidebar"] {{
    background-color: {COLORS['navy']};
  }}
  section[data-testid="stSidebar"] p,
  section[data-testid="stSidebar"] span,
  section[data-testid="stSidebar"] label,
  section[data-testid="stSidebar"] div,
  section[data-testid="stSidebar"] .stRadio label {{
    color: #FFFFFF !important;
    font-family: 'Poppins', sans-serif !important;
  }}
  section[data-testid="stSidebar"] hr {{
    border-color: rgba(255,255,255,0.2);
  }}

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab"] {{
    font-weight: 600;
    font-family: 'Poppins', sans-serif !important;
    color: {COLORS['text_muted']};
  }}
  .stTabs [aria-selected="true"] {{
    color: {COLORS['navy']} !important;
  }}

  /* ── Multiselect / Selectbox labels in main area ── */
  .stMultiSelect label,
  .stSelectbox label {{
    color: {COLORS['text_dark']} !important;
    font-weight: 600;
  }}

  /* ── Dataframe ── */
  .stDataFrame th {{
    background-color: {COLORS['navy']} !important;
    color: #FFFFFF !important;
    font-family: 'Poppins', sans-serif !important;
  }}

  /* ── Download button ── */
  .stDownloadButton > button {{
    background-color: {COLORS['slate']};
    color: white;
    border-radius: 6px;
    font-weight: 600;
    font-family: 'Poppins', sans-serif !important;
    border: none;
    padding: 10px 24px;
  }}
  .stDownloadButton > button:hover {{
    background-color: {COLORS['navy']};
    color: white;
  }}

  /* ── Spinner text ── */
  .stSpinner > div > span {{
    color: {COLORS['slate']} !important;
  }}

  /* ── Hide sidebar collapse/expand toggle button ── */
  /* Cover all known Streamlit 1.x selector patterns */
  [data-testid="collapsedControl"],
  button[data-testid="collapsedControl"],
  [data-testid="stSidebarCollapseButton"],
  button[data-testid="stSidebarCollapseButton"],
  section[data-testid="stSidebar"] > div > div > button,
  section[data-testid="stSidebar"] > div > button {{
    display: none !important;
    visibility: hidden !important;
  }}
</style>
""", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        f"""<div style="padding:12px 0 20px;color:#FFFFFF;">
          <div style="font-size:18px;font-weight:700;letter-spacing:0.02em;color:#FFFFFF;">
            Wasserman ME
          </div>
          <div style="font-size:12px;opacity:0.7;margin-top:2px;color:#FFFFFF;">
            Ops Dashboard
          </div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown(
        "<p style='color:#FFFFFF;font-weight:600;margin-bottom:4px;'>Current Month File</p>",
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Upload Phoenix Tracker",
        type=["xlsx"],
        key="phoenix_current",
        label_visibility="collapsed",
    )

    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#FFFFFF;font-weight:600;margin-bottom:4px;'>Previous Month File <span style='font-weight:400;opacity:0.7;'>(optional)</span></p>",
        unsafe_allow_html=True,
    )
    prev_file = st.file_uploader(
        "Upload Previous Phoenix Tracker",
        type=["xlsx"],
        key="phoenix_prev",
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        "<p style='color:rgba(255,255,255,0.6);font-size:11px;line-height:1.5;'>"
        "Upload the Phoenix tracker to populate the dashboard. "
        "Add last month's file to enable month-over-month comparisons."
        "</p>",
        unsafe_allow_html=True,
    )

# ── Navigation ─────────────────────────────────────────────────────────────────
PAGE_LABELS = [
    "Overview",
    "People x Commercial",
    "Capacity Utilisation",
    "Monthly & Quarterly",
    "Export",
]

with st.sidebar:
    st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#FFFFFF;font-weight:600;margin-bottom:4px;'>Navigation</p>",
        unsafe_allow_html=True,
    )
    page = st.radio(
        "page",
        PAGE_LABELS,
        label_visibility="collapsed",
    )


# ── Store file bytes in session_state so they survive reruns ──────────────────
# Streamlit's UploadedFile pointer is exhausted after the first .read() call.
# Store bytes once and reuse across navigation clicks.

if uploaded_file is not None:
    file_id = (uploaded_file.name, uploaded_file.size)
    if st.session_state.get("_cur_file_id") != file_id:
        st.session_state["_cur_file_bytes"] = uploaded_file.read()
        st.session_state["_cur_file_id"]    = file_id

if prev_file is not None:
    prev_id = (prev_file.name, prev_file.size)
    if st.session_state.get("_prev_file_id") != prev_id:
        st.session_state["_prev_file_bytes"] = prev_file.read()
        st.session_state["_prev_file_id"]    = prev_id
elif "_prev_file_bytes" in st.session_state and prev_file is None:
    # User removed the previous file
    del st.session_state["_prev_file_bytes"]
    st.session_state.pop("_prev_file_id", None)


# ── Data loading & caching ─────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def _build(cur_bytes: bytes, prev_bytes: bytes) -> dict:
    cur_data  = load_phoenix(io.BytesIO(cur_bytes))
    prev_data = load_phoenix(io.BytesIO(prev_bytes)) if (prev_bytes and len(prev_bytes) > 0) else None
    result = transform(cur_data, prev_data)
    result["summary"] = cur_data["summary"]
    return result


# ── Main content ───────────────────────────────────────────────────────────────

def _render_landing():
    st.markdown(
        f"""<div style="
          display:flex;flex-direction:column;align-items:center;
          justify-content:center;padding:80px 40px;text-align:center;
        ">
          <div style="color:{COLORS['navy']};font-size:32px;font-weight:700;margin-bottom:12px;">
            Wasserman ME Ops Dashboard
          </div>
          <div style="color:{COLORS['text_muted']};font-size:16px;max-width:520px;
                      line-height:1.6;margin-bottom:32px;">
            Upload the Phoenix tracker Excel file using the sidebar to populate
            the dashboard with headcount, utilisation, and financial metrics.
          </div>
          <div style="background:{COLORS['white']};border-radius:10px;
                      padding:24px 32px;max-width:420px;width:100%;
                      box-shadow:0 4px 16px rgba(27,42,74,0.12);">
            <div style="color:{COLORS['slate']};font-size:14px;font-weight:600;margin-bottom:8px;">
              What this dashboard provides:
            </div>
            <ul style="text-align:left;color:{COLORS['text_muted']};font-size:13px;
                       line-height:1.8;padding-left:20px;margin:0;">
              <li>Total headcount and breakdown by level</li>
              <li>Billed % by status: Contracted / Projected / Pipeline</li>
              <li>Staff below 26%, 50%, and 75% utilisation thresholds</li>
              <li>AED financials: cost, billed value, break-even, opportunity cost</li>
              <li>Monthly and quarterly utilisation per person</li>
              <li>Auto-generated Ops Report Excel for download</li>
            </ul>
          </div>
        </div>""",
        unsafe_allow_html=True,
    )


cur_bytes  = st.session_state.get("_cur_file_bytes")
prev_bytes = st.session_state.get("_prev_file_bytes", b"")

if not cur_bytes:
    _render_landing()
else:
    try:
        with st.spinner("Processing..."):
            transformed = _build(cur_bytes, prev_bytes or b"")

        if page == "Overview":
            overview.render(transformed)
        elif page == "People x Commercial":
            people_commercial.render(transformed)
        elif page == "Capacity Utilisation":
            capacity.render(transformed)
        elif page == "Monthly & Quarterly":
            monthly_quarterly.render(transformed)
        elif page == "Export":
            export.render(transformed)

    except Exception as e:
        st.error(f"Error: {e}")
        st.exception(e)
