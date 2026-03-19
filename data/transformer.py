"""
transformer.py — Compute all Ops Report metrics from loaded Phoenix data.

Validated formulas:
  Billed out % = sum(fte_project_rows.fte_annual_pct for matching status) / total_fte
  Total Annual Cost = sum(employees.annual_cost)  [always ALL 75 people, except Unbilled section]
  Value Billed = sum(master_project_rows.billed_value for matching status)
  Break Even = Value Billed - Total Annual Cost
  Annual Billable Value = sum(employees.annual_billable)
  Opportunity Cost = Value Billed - Annual Billable Value
"""

from __future__ import annotations
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import SECTION_FILTERS, STATUS_UNBILLED, MONTHS

MONTH_KEYS = ["jan", "feb", "mar", "apr", "may", "jun",
              "jul", "aug", "sep", "oct", "nov", "dec"]


def transform(data: dict, prev_data: dict | None = None) -> dict:
    """
    Compute all dashboard metrics.

    Args:
        data:       output of loader.load_phoenix() for the current month
        prev_data:  output of loader.load_phoenix() for the previous month (optional)

    Returns dict with keys:
        'people_commercial'  — dict of section_name -> metric dict
        'capacity'           — pd.DataFrame, sorted ascending by annual_billed_pct
        'monthly'            — pd.DataFrame, monthly utilisation per person
        'headcount'          — dict with total and by-role breakdown
        'kpis'               — dict of 4 KPI values (current + optional prev)
    """
    employees  = data["employees"]
    fte_proj   = data["fte_project_rows"]
    mr_proj    = data["master_project_rows"]
    summary    = data["summary"]
    total_fte  = summary["total_fte"]

    total_cost     = employees["annual_cost"].sum()
    total_billable = employees["annual_billable"].sum()

    people_commercial = _compute_people_commercial(
        employees, fte_proj, mr_proj, total_fte, total_cost, total_billable, summary
    )
    capacity  = _compute_capacity(employees, prev_data)
    monthly   = _compute_monthly(employees)
    headcount = _compute_headcount(employees, total_fte)
    kpis      = _compute_kpis(people_commercial, total_fte, prev_data)

    return {
        "people_commercial": people_commercial,
        "capacity":          capacity,
        "monthly":           monthly,
        "headcount":         headcount,
        "kpis":              kpis,
    }


# ── People x Commercial ───────────────────────────────────────────────────────

def _compute_people_commercial(
    employees, fte_proj, mr_proj,
    total_fte, total_cost, total_billable, summary
) -> dict:
    results = {}
    for section, statuses in SECTION_FILTERS.items():
        if section == "Unbilled":
            results[section] = _unbilled_section(
                employees, fte_proj, mr_proj, total_fte, summary
            )
        else:
            results[section] = _standard_section(
                employees, fte_proj, mr_proj,
                statuses, total_fte, total_cost, total_billable
            )
    return results


def _standard_section(employees, fte_proj, mr_proj,
                       statuses, total_fte, total_cost, total_billable) -> dict:
    # Billed out % = sum of project-row Annual Billed % for matching statuses / total FTE
    mask_fte = fte_proj["status"].isin(statuses)
    billed_out = fte_proj.loc[mask_fte, "fte_annual_pct"].sum() / total_fte

    # Value Billed = sum of billed_value from Master Report project rows
    mask_mr = mr_proj["status"].isin(statuses)
    value_billed = mr_proj.loc[mask_mr, "billed_value"].sum()

    break_even       = value_billed - total_cost
    opportunity_cost = value_billed - total_billable

    return {
        "total_fte":         total_fte,
        "billed_out":        billed_out,
        "total_annual_cost": total_cost,
        "value_billed":      value_billed,
        "break_even":        break_even,
        "annual_billable":   total_billable,
        "opportunity_cost":  opportunity_cost,
    }


def _unbilled_section(employees, fte_proj, mr_proj, total_fte, summary) -> dict:
    mask_fte = fte_proj["status"] == STATUS_UNBILLED
    billed_out = fte_proj.loc[mask_fte, "fte_annual_pct"].sum() / total_fte

    mask_mr = mr_proj["status"] == STATUS_UNBILLED
    value_billed = mr_proj.loc[mask_mr, "billed_value"].sum()

    # For Unbilled section, Annual Cost = Annual Unbilled Cost from Master Report summary
    unbilled_cost = summary.get("total_annual_unbilled", 0.0)

    return {
        "total_fte":         total_fte,
        "billed_out":        billed_out,       # labelled "Capacity used" in Ops Report
        "total_annual_cost": unbilled_cost,     # Annual Unbilled Cost
        "value_billed":      value_billed,
        "break_even":        None,
        "annual_billable":   None,
        "opportunity_cost":  None,
    }


# ── Capacity Utilisation ──────────────────────────────────────────────────────

def _compute_capacity(employees: pd.DataFrame, prev_data: dict | None) -> pd.DataFrame:
    """
    One row per employee sorted ascending by annual_billed_pct.
    annual_billed_pct = Working Tab Annual Billed % (decimal, C+P only).
    """
    df = employees[["name", "role", "annual_billed_pct"]].copy()
    df = df.sort_values("annual_billed_pct", ascending=True).reset_index(drop=True)
    df["rank"] = df.index + 1

    if prev_data is not None:
        prev_emp = prev_data["employees"][["name", "annual_billed_pct"]].rename(
            columns={"annual_billed_pct": "prev_annual_billed_pct"}
        )
        df = df.merge(prev_emp, on="name", how="left")
        df["prev_annual_billed_pct"] = df["prev_annual_billed_pct"].fillna(0.0)
        df["change_pct"] = df.apply(
            lambda r: _pct_change(r["prev_annual_billed_pct"], r["annual_billed_pct"]), axis=1
        )
    else:
        df["prev_annual_billed_pct"] = None
        df["change_pct"] = None

    return df


# ── Monthly / Quarterly Utilisation ─────────────────────────────────────────

def _compute_monthly(employees: pd.DataFrame) -> pd.DataFrame:
    """
    One row per employee.
    Monthly values in percentage format (e.g. 33.33, not 0.3333).
    Quarterly = average of 3 months (as decimal fraction, matching Ops Report).
    """
    month_cols = [f"{m}_pct" for m in MONTH_KEYS]
    df = employees[["name", "role", "wt_order"] + month_cols].copy()

    # Quarterly averages (as decimals, consistent with Ops Report)
    df["q1_util"] = df[["jan_pct", "feb_pct", "mar_pct"]].mean(axis=1) / 100
    df["q2_util"] = df[["apr_pct", "may_pct", "jun_pct"]].mean(axis=1) / 100
    df["q3_util"] = df[["jul_pct", "aug_pct", "sep_pct"]].mean(axis=1) / 100
    df["q4_util"] = df[["oct_pct", "nov_pct", "dec_pct"]].mean(axis=1) / 100

    df["annual_util"] = df[month_cols].mean(axis=1) / 100

    return df.sort_values("wt_order").reset_index(drop=True)


# ── Headcount ─────────────────────────────────────────────────────────────────

def _compute_headcount(employees: pd.DataFrame, total_fte: int) -> dict:
    by_role = (
        employees.groupby("role")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )

    # Utilisation band summary
    bands = []
    thresholds = [(0, 0.26), (0.26, 0.50), (0.50, 0.75), (0.75, 1.0), (1.0, 999)]
    labels      = ["Under 26%", "26–50%", "50–75%", "75–100%", "Over 100%"]
    for (lo, hi), label in zip(thresholds, labels):
        mask = (employees["annual_billed_pct"] >= lo) & (employees["annual_billed_pct"] < hi)
        n = int(mask.sum())
        bands.append({"label": label, "count": n, "pct": n / total_fte * 100 if total_fte else 0})

    return {
        "total": total_fte,
        "by_role": by_role,
        "util_bands": bands,
    }


# ── KPIs ──────────────────────────────────────────────────────────────────────

def _compute_kpis(people_commercial: dict, total_fte: int, prev_data: dict | None) -> dict:
    cp = people_commercial.get("Contracted + Projected", {})
    overall = people_commercial.get("Overall", {})

    cur = {
        "total_fte":        total_fte,
        "avg_utilisation":  overall.get("billed_out", 0),
        "break_even":       overall.get("break_even", 0),
        "opportunity_cost": overall.get("opportunity_cost", 0),
    }

    prev = None
    if prev_data is not None:
        prev_employees = prev_data["employees"]
        prev_fte_proj  = prev_data["fte_project_rows"]
        prev_mr_proj   = prev_data["master_project_rows"]
        prev_summary   = prev_data["summary"]
        p_total_fte    = prev_summary["total_fte"]
        p_cost         = prev_employees["annual_cost"].sum()
        p_billable     = prev_employees["annual_billable"].sum()

        prev_pc = {}
        for section, statuses in SECTION_FILTERS.items():
            if section != "Unbilled":
                prev_pc[section] = _standard_section(
                    prev_employees, prev_fte_proj, prev_mr_proj,
                    statuses, p_total_fte, p_cost, p_billable
                )

        p_overall = prev_pc.get("Overall", {})
        prev = {
            "total_fte":        p_total_fte,
            "avg_utilisation":  p_overall.get("billed_out", 0),
            "break_even":       p_overall.get("break_even", 0),
            "opportunity_cost": p_overall.get("opportunity_cost", 0),
        }

    return {"current": cur, "previous": prev}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _pct_change(prev: float, cur: float) -> float | None:
    if prev == 0:
        return None if cur == 0 else None
    return (cur - prev) / abs(prev) * 100
