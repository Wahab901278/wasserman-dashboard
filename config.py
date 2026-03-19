# config.py — Central constants for Wasserman ME Ops Dashboard

# ── Colour Palette ────────────────────────────────────────────────────────────
COLORS = {
    "navy":       "#1B2A4A",
    "slate":      "#3D5A80",
    "teal":       "#4ECDC4",
    "coral":      "#FF6B6B",
    "amber":      "#E6A817",
    "bg":         "#F7F9FC",
    "white":      "#FFFFFF",
    "text_dark":  "#1B2A4A",
    "text_muted": "#6B7C93",
    "border":     "#DDE3EE",
    "row_alt":    "#EEF2F8",
}

# ── Utilisation Band Thresholds & Colours ─────────────────────────────────────
UTIL_BANDS = [
    {"label": "Critical",      "min": 0.0,    "max": 0.50,  "color": COLORS["coral"],  "text": "#FFFFFF"},
    {"label": "Watch",         "min": 0.501,  "max": 0.75,  "color": COLORS["amber"],  "text": "#FFFFFF"},
    {"label": "On Track",      "min": 0.751,  "max": 1.00,  "color": COLORS["teal"],   "text": "#FFFFFF"},
    {"label": "Over-Utilised", "min": 1.001,  "max": 999.0, "color": COLORS["navy"],   "text": "#FFFFFF"},
]

def get_band(pct: float) -> dict:
    """Return the utilisation band dict for a given decimal fraction."""
    for band in UTIL_BANDS:
        if band["min"] <= pct <= band["max"]:
            return band
    return UTIL_BANDS[-1]


# ── Phoenix Sheet Names ───────────────────────────────────────────────────────
SHEET_FTE          = "FTE x Billed - Phoenix - V72026"
SHEET_WORKING_TAB  = "Working Tab"
SHEET_MASTER       = "Master Report "
SHEET_DATA         = "Data"

# ── FTE Sheet Column Indices (0-based) ────────────────────────────────────────
FTE_COL = {
    "name":          0,   # A
    "role":          1,   # B
    "joined":        2,   # C
    "project":       3,   # D
    "status":        4,   # E
    "start":         5,   # F
    "end":           6,   # G
    "months":        7,   # H
    "this_month":    8,   # I
    "cur_billed":    9,   # J  Current Billed %
    "cur_avail":    10,   # K  Current Availability %
    "days":         11,   # L
    "annual":       12,   # M  Annual Billed %
    "q1":           13,   # N
    "q2":           14,   # O
    "q3":           15,   # P
    "q4":           16,   # Q
    # Monthly scope cols (1-indexed 22-33 → 0-indexed 21-32)
    "jan":          21,
    "feb":          22,
    "mar":          23,
    "apr":          24,
    "may":          25,
    "jun":          26,
    "jul":          27,
    "aug":          28,
    "sep":          29,
    "oct":          30,
    "nov":          31,
    "dec":          32,
}

FTE_HEADER_ROW = 30   # 1-based
FTE_DATA_START = 31   # 1-based

# ── Working Tab Column Indices (0-based) ──────────────────────────────────────
WT_COL = {
    "sort_name":  0,   # A — alphabetical sort helper
    "name":       1,   # B — actual employee name
    "role":       2,   # C
    "status":     3,   # D
    "annual":     4,   # E  Annual Billed % (decimal)
    "q1":         5,   # F
    "q2":         6,   # G
    "q3":         7,   # H
    "q4":         8,   # I
    # Monthly Jan-Dec (already in PERCENTAGE, e.g. 33.33 not 0.3333)
    "jan":        9,
    "feb":       10,
    "mar":       11,
    "apr":       12,
    "may":       13,
    "jun":       14,
    "jul":       15,
    "aug":       16,
    "sep":       17,
    "oct":       18,
    "nov":       19,
    "dec":       20,
}

WT_HEADER_ROW = 6   # 1-based
WT_DATA_START = 7   # 1-based

# ── Master Report Column Indices (0-based) ────────────────────────────────────
MR_COL = {
    "name":            0,   # A
    "role":            1,   # B
    "joined":          2,   # C
    "project":         3,   # D
    "status":          4,   # E
    "annual_capacity": 5,   # F
    "break_even_pct":  6,   # G
    "balance_pct":     7,   # H
    "cost":            8,   # I
    "emp_cost":        9,   # J
    "billable":       10,   # K
    "emp_bill_rate":  11,   # L
    "annual_cost":    12,   # M  Annual Cost  ← key field
    "annual_billable":13,   # N  Annual Billable Value
    "billed_proj":    14,   # O  Billed per project
    "billed_minus_cost":15, # P
    "unbilled_emp_cost":16, # Q
    "annual_unbilled":17,   # R  Annual Unbilled Cost
    "role2":          18,   # S
    "client_rate":    19,   # T
}

MR_SUMMARY_ROW = 9    # 1-based — headcount, totals
MR_HEADER_ROW  = 10   # 1-based
MR_DATA_START  = 11   # 1-based

# ── Working Days per Month (2026, UAE) ────────────────────────────────────────
WORKING_DAYS = {
    "Jan": 18, "Feb": 18, "Mar": 21, "Apr": 22,
    "May": 19, "Jun": 22, "Jul": 23, "Aug": 18,
    "Sep": 21, "Oct": 22, "Nov": 21, "Dec": 23,
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# ── Project Status Categories ─────────────────────────────────────────────────
STATUS_CONTRACTED  = "Contracted"
STATUS_PROJECTED   = "Projected"
STATUS_PIPELINE    = "Pipeline"
STATUS_UNBILLED    = "Unbilled"
STATUS_MAIN        = "Main"
STATUS_DAYS        = "Days"

SECTION_FILTERS = {
    "Contracted + Projected": [STATUS_CONTRACTED, STATUS_PROJECTED],
    "Contracted":             [STATUS_CONTRACTED],
    "Overall":                [STATUS_CONTRACTED, STATUS_PROJECTED, STATUS_PIPELINE],
    "Projected":              [STATUS_PROJECTED],
    "Pipeline":               [STATUS_PIPELINE],
    "Unbilled":               [STATUS_UNBILLED],
}

# ── Role Level Labels (for headcount breakdown) ───────────────────────────────
ROLE_ORDER = [
    "(VP) VP",
    "(SAD) Director",
    "(AD) Associate Director",
    "(SAM) Senior Manager",
    "(AM) Manager",
    "(SAE) Associate Manager",
    "(AE) Executive",
    "(ASSD) Associate VP",
]

# ── Currency ──────────────────────────────────────────────────────────────────
CURRENCY = "AED"
