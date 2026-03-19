"""
exporter.py — Generate an Ops Report Excel file from transformed data.
"""

from __future__ import annotations
import io
from typing import Optional

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS, UTIL_BANDS, get_band, SECTION_FILTERS

MONTH_KEYS = ["jan", "feb", "mar", "apr", "may", "jun",
              "jul", "aug", "sep", "oct", "nov", "dec"]
MONTHS_LABEL = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def generate_ops_report(transformed: dict) -> bytes:
    """
    Build an Ops Report Excel workbook from transformed data and return as bytes.
    """
    wb = openpyxl.Workbook()

    _write_people_commercial(wb, transformed["people_commercial"])
    _write_capacity(wb, transformed["capacity"])
    _write_monthly(wb, transformed["monthly"])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ── People x Commercial ───────────────────────────────────────────────────────

SECTION_ROWS = {
    "Contracted + Projected": 4,
    "Contracted":             13,
    "Overall":                22,
    "Projected":              31,
    "Pipeline":               37,
    "Unbilled":               43,
}

METRIC_LABELS = {
    "Contracted + Projected": [
        "Total FTE",
        "Billed out for 2026:",
        "Total Annual Cost of FTE:",
        "Value Billed out at:",
        "Break Even Status",
        "Annual Billable Value",
        "Oppurtunity Cost",
    ],
    "Contracted": [
        "Total FTE",
        "Billed out for 2026:",
        "Total Annual Cost of FTE:",
        "Value Billed out at:",
        "Break Even Status",
        "Annual Billable Value",
        "Oppurtunity Cost",
    ],
    "Overall": [
        "Total FTE",
        "Billed out for 2026:",
        "Total Annual Cost of FTE:",
        "Value Billed out at:",
        "Break Even Status (Over)",
        "Annual Billable Value",
        "Oppurtunity Cost",
    ],
    "Projected": [
        "Total FTE",
        "Billed out for 2026:",
        "Total Annual Cost of FTE:",
        "Value Billed out at:",
    ],
    "Pipeline": [
        "Total FTE",
        "Billed out for 2026:",
        "Total Annual Cost of FTE:",
        "Value Billed out at:",
    ],
    "Unbilled": [
        "Total FTE",
        "Capacity used for 2026:",
        "Total Annual Cost of FTE:",
        "Value Billed out at:",
    ],
}


def _write_people_commercial(wb, people_commercial: dict) -> None:
    ws = wb.active
    ws.title = "People x Commercial"

    # Header row
    ws["B2"] = "CAPACITY UTILIZATION"
    ws["G2"] = "Current Month"
    _style_header(ws["B2"])

    for section, start_row in SECTION_ROWS.items():
        metrics = people_commercial.get(section, {})
        labels  = METRIC_LABELS.get(section, [])

        # Section title
        cell = ws.cell(row=start_row, column=2, value=section.upper())
        cell.font = Font(bold=True, color=COLORS["navy"].lstrip("#"), size=11)

        metric_row = start_row + 1
        keys = ["total_fte", "billed_out", "total_annual_cost",
                "value_billed", "break_even", "annual_billable", "opportunity_cost"]

        for i, (label, key) in enumerate(zip(labels, keys)):
            row = metric_row + i
            ws.cell(row=row, column=2, value=label)
            val = metrics.get(key)
            if val is None:
                ws.cell(row=row, column=7, value="N/A")
            elif key == "billed_out":
                ws.cell(row=row, column=7, value=val).number_format = "0.0%"
            elif key == "total_fte":
                ws.cell(row=row, column=7, value=int(val) if val else 0)
            else:
                c = ws.cell(row=row, column=7, value=val)
                c.number_format = '#,##0'

    # Column widths
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["G"].width = 18


# ── Capacity Utilisation ──────────────────────────────────────────────────────

def _write_capacity(wb, capacity_df) -> None:
    ws = wb.create_sheet("Capacity Utilization")

    headers = ["#", "Name", "Role", "Annual Billed %", "Previous Month %", "Change"]
    for col, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=col, value=h)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=COLORS["navy"].lstrip("#"))
        c.alignment = Alignment(horizontal="center")

    for i, row in capacity_df.iterrows():
        r = i + 2
        ws.cell(row=r, column=1, value=row.get("rank", i + 1))
        ws.cell(row=r, column=2, value=row["name"])
        ws.cell(row=r, column=3, value=row["role"])

        pct = row["annual_billed_pct"]
        band = get_band(pct)
        c = ws.cell(row=r, column=4, value=pct)
        c.number_format = "0.0%"
        c.fill = PatternFill("solid", fgColor=band["color"].lstrip("#"))
        c.font = Font(color=band["text"].lstrip("#"))

        prev = row.get("prev_annual_billed_pct")
        if prev is not None:
            ws.cell(row=r, column=5, value=prev).number_format = "0.0%"

        change = row.get("change_pct")
        if change is not None:
            ws.cell(row=r, column=6, value=change / 100).number_format = "0.0%"

        # Alternate row shading
        if i % 2 == 1:
            for col in range(1, 7):
                existing = ws.cell(row=r, column=col)
                if not existing.fill or existing.fill.fgColor.rgb in ("00000000", "FFFFFFFF"):
                    existing.fill = PatternFill("solid", fgColor=COLORS["row_alt"].lstrip("#"))

    for col_idx, width in enumerate([6, 24, 24, 14, 14, 12], 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width


# ── Monthly / Quarterly ───────────────────────────────────────────────────────

def _write_monthly(wb, monthly_df) -> None:
    ws = wb.create_sheet("Monthly & Quarterly Utilization")

    headers = ["#", "Name", "Role"] + MONTHS_LABEL + ["Q1", "Q2", "Q3", "Q4"]
    for col, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=col, value=h)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=COLORS["navy"].lstrip("#"))
        c.alignment = Alignment(horizontal="center")

    for i, row in monthly_df.iterrows():
        r = i + 2
        ws.cell(row=r, column=1, value=i + 1)
        ws.cell(row=r, column=2, value=row["name"])
        ws.cell(row=r, column=3, value=row["role"])

        for m_idx, m in enumerate(MONTH_KEYS):
            val_pct = row.get(f"{m}_pct", 0) or 0
            col_idx = 4 + m_idx
            band = get_band(val_pct / 100)
            c = ws.cell(row=r, column=col_idx, value=val_pct)
            c.number_format = "0.0"
            c.fill = PatternFill("solid", fgColor=band["color"].lstrip("#"))
            c.font = Font(color=band["text"].lstrip("#"))
            c.alignment = Alignment(horizontal="center")

        for q_idx, q_key in enumerate(["q1_util", "q2_util", "q3_util", "q4_util"]):
            col_idx = 16 + q_idx
            val = row.get(q_key, 0) or 0
            band = get_band(val)
            c = ws.cell(row=r, column=col_idx, value=val)
            c.number_format = "0.0%"
            c.fill = PatternFill("solid", fgColor=band["color"].lstrip("#"))
            c.font = Font(color=band["text"].lstrip("#"))
            c.alignment = Alignment(horizontal="center")

        if i % 2 == 1:
            for col in [1, 2, 3]:
                ws.cell(row=r, column=col).fill = PatternFill(
                    "solid", fgColor=COLORS["row_alt"].lstrip("#")
                )

    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 24
    for col_idx in range(4, 21):
        ws.column_dimensions[get_column_letter(col_idx)].width = 8


# ── Styling helpers ────────────────────────────────────────────────────────────

def _style_header(cell):
    cell.font = Font(bold=True, size=13, color=COLORS["navy"].lstrip("#"))
