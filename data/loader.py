"""
loader.py — Parse the Phoenix tracker Excel file and return structured data.

Key rules (verified against Ops Report):
- Valid employees = 75 people from Working Tab col B (sorted ascending by annual utilisation)
- "Annual Billed %" for capacity = Working Tab col E (C+P only, decimal)
- Monthly % = Working Tab cols J-U (C+P only, already in percentage format e.g. 33.33)
- "Billed out %" for People x Commercial = sum(project Annual%) for matching status / 75
- Annual Cost / Annual Billable = Master Report Main rows
- Billed per project = Master Report project rows filtered by status
"""

from __future__ import annotations
import io
import warnings
from collections import defaultdict
from typing import Optional

import openpyxl
import pandas as pd

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import (
    SHEET_FTE, SHEET_WORKING_TAB, SHEET_MASTER,
    FTE_COL, FTE_HEADER_ROW, FTE_DATA_START,
    WT_COL, WT_HEADER_ROW, WT_DATA_START,
    MR_COL, MR_SUMMARY_ROW, MR_HEADER_ROW, MR_DATA_START,
    STATUS_MAIN, STATUS_DAYS, STATUS_CONTRACTED, STATUS_PROJECTED,
    STATUS_PIPELINE, STATUS_UNBILLED, MONTHS,
)

MONTH_KEYS = ["jan", "feb", "mar", "apr", "may", "jun",
              "jul", "aug", "sep", "oct", "nov", "dec"]

PROJECT_STATUSES = {STATUS_CONTRACTED, STATUS_PROJECTED, STATUS_PIPELINE, STATUS_UNBILLED}


def load_phoenix(file_source) -> dict:
    """
    Load a Phoenix tracker Excel file.

    Args:
        file_source: file path (str) or BytesIO object from Streamlit uploader.

    Returns:
        {
            'employees':          pd.DataFrame  — 75 rows, one per employee
            'fte_project_rows':   pd.DataFrame  — project-level rows from FTE sheet
            'master_project_rows':pd.DataFrame  — project-level rows from Master Report
            'summary':            dict          — totals, headcount, file metadata
        }
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        wb = openpyxl.load_workbook(file_source, read_only=True, data_only=True)

    employees         = _parse_working_tab(wb)
    fte_proj, fte_main = _parse_fte_sheet(wb, set(employees["name"]))
    mr_main, mr_proj, mr_summary = _parse_master_report(wb, set(employees["name"]))

    # Merge Master Report Main data into employees
    employees = employees.merge(
        mr_main[["name", "annual_cost", "annual_billable", "annual_unbilled_cost"]],
        on="name", how="left"
    )
    employees["annual_cost"]         = employees["annual_cost"].fillna(0)
    employees["annual_billable"]     = employees["annual_billable"].fillna(0)
    employees["annual_unbilled_cost"]= employees["annual_unbilled_cost"].fillna(0)

    # Merge FTE Main Q1-Q4 and role into employees (Working Tab has role too, prefer FTE)
    employees = employees.merge(
        fte_main[["name", "q1", "q2", "q3", "q4"]],
        on="name", how="left"
    )

    summary = {
        "total_fte":           int(mr_summary.get("headcount", len(employees))),
        "total_annual_cost":   float(mr_summary.get("total_annual_cost", 0)),
        "total_annual_billable": float(mr_summary.get("total_annual_billable", 0)),
        "total_annual_unbilled": float(mr_summary.get("annual_unbilled_cost", 0)),
    }

    return {
        "employees":           employees,
        "fte_project_rows":    fte_proj,
        "master_project_rows": mr_proj,
        "summary":             summary,
    }


# ── Working Tab ───────────────────────────────────────────────────────────────

def _parse_working_tab(wb: openpyxl.Workbook) -> pd.DataFrame:
    """
    Return a DataFrame with one row per valid employee (75 total).

    Columns: name, role, annual_billed_pct (decimal),
             jan_pct…dec_pct (already in percentage format, e.g. 33.33),
             wt_order (0-based, ascending by annual utilisation)
    """
    ws = wb[SHEET_WORKING_TAB]
    rows = []
    for i, row in enumerate(ws.iter_rows(min_row=WT_DATA_START, max_col=22, values_only=True)):
        name = row[WT_COL["name"]]
        if not name:
            continue
        name = name.strip()
        role = (row[WT_COL["role"]] or "").strip()
        annual = _safe_float(row[WT_COL["annual"]])
        monthly = {f"{m}_pct": _safe_float(row[WT_COL[m]]) for m in MONTH_KEYS}
        q1 = _safe_float(row[WT_COL["q1"]])
        q2 = _safe_float(row[WT_COL["q2"]])
        q3 = _safe_float(row[WT_COL["q3"]])
        q4 = _safe_float(row[WT_COL["q4"]])
        rows.append({"name": name, "role": role,
                     "annual_billed_pct": annual,
                     "wt_q1": q1, "wt_q2": q2, "wt_q3": q3, "wt_q4": q4,
                     "wt_order": i, **monthly})

    return pd.DataFrame(rows)


# ── FTE Sheet ─────────────────────────────────────────────────────────────────

def _parse_fte_sheet(wb: openpyxl.Workbook, valid_names: set) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Return (project_rows, main_rows) DataFrames for the 75 valid employees.

    project_rows columns: name, status, project, fte_annual_pct (project's contribution),
                          jan_days…dec_days (scoped days per month)
    main_rows columns: name, q1, q2, q3, q4 (from FTE Main row, decimal)
    """
    ws = wb[SHEET_FTE]
    proj_rows = []
    main_rows = []

    current_name = None
    for row in ws.iter_rows(min_row=FTE_DATA_START, max_col=35, values_only=True):
        name = row[FTE_COL["name"]]
        if name:
            current_name = name.strip()

        if not current_name or current_name not in valid_names:
            continue

        status = row[FTE_COL["status"]]
        if status in PROJECT_STATUSES:
            annual = _safe_float(row[FTE_COL["annual"]])
            project = (row[FTE_COL["project"]] or "").strip()
            month_days = {f"{m}_days": _safe_float(row[FTE_COL[m]]) for m in MONTH_KEYS}
            proj_rows.append({
                "name": current_name,
                "status": status,
                "project": project,
                "fte_annual_pct": annual,
                **month_days,
            })
        elif status == STATUS_MAIN:
            main_rows.append({
                "name": current_name,
                "q1": _safe_float(row[FTE_COL["q1"]]),
                "q2": _safe_float(row[FTE_COL["q2"]]),
                "q3": _safe_float(row[FTE_COL["q3"]]),
                "q4": _safe_float(row[FTE_COL["q4"]]),
            })

    return pd.DataFrame(proj_rows), pd.DataFrame(main_rows)


# ── Master Report ─────────────────────────────────────────────────────────────

def _parse_master_report(
    wb: openpyxl.Workbook, valid_names: set
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Return (main_rows, project_rows, summary) for the 75 valid employees.

    main_rows columns: name, annual_cost, annual_billable, annual_unbilled_cost
    project_rows columns: name, status, project, billed_value
    summary: headcount, total_annual_cost, total_annual_billable, annual_unbilled_cost
    """
    ws = wb[SHEET_MASTER]
    rows_list = list(ws.iter_rows(min_row=MR_SUMMARY_ROW, max_col=22, values_only=True))

    # Row 0 = summary (MR_SUMMARY_ROW = 9)
    summary_row = rows_list[0]
    summary = {
        "headcount":           _safe_int(summary_row[1]),   # col B
        "total_annual_cost":   _safe_float(summary_row[12]),  # col M
        "total_annual_billable": _safe_float(summary_row[13]),# col N
        "annual_unbilled_cost":  _safe_float(summary_row[17]),# col R
    }

    main_rows = []
    proj_rows = []
    current_name = None

    for row in rows_list[2:]:  # skip summary + header row
        name = row[MR_COL["name"]]
        if name:
            current_name = name.strip()

        if not current_name or current_name not in valid_names:
            continue

        status = row[MR_COL["status"]]
        if status == STATUS_MAIN:
            main_rows.append({
                "name":                current_name,
                "annual_cost":         _safe_float(row[MR_COL["annual_cost"]]),
                "annual_billable":     _safe_float(row[MR_COL["annual_billable"]]),
                "annual_unbilled_cost":_safe_float(row[MR_COL["annual_unbilled"]]),
            })
        elif status in PROJECT_STATUSES:
            proj_rows.append({
                "name":        current_name,
                "status":      status,
                "project":     (row[MR_COL["project"]] or "").strip(),
                "billed_value":_safe_float(row[MR_COL["billed_proj"]]),
            })

    return pd.DataFrame(main_rows), pd.DataFrame(proj_rows), summary


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe_float(val) -> float:
    try:
        return float(val) if val is not None else 0.0
    except (TypeError, ValueError):
        return 0.0


def _safe_int(val) -> int:
    try:
        return int(val) if val is not None else 0
    except (TypeError, ValueError):
        return 0
