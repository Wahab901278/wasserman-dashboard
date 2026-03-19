"""
charts.py — Plotly chart builders for the dashboard.
All charts use the Wasserman colour palette. No emojis.
"""

from __future__ import annotations
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import COLORS, get_band, UTIL_BANDS

MONTH_KEYS   = ["jan", "feb", "mar", "apr", "may", "jun",
                "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Global font — applied to every chart
_FONT       = dict(family="Poppins, sans-serif", color=COLORS["text_dark"], size=12)
_TICK_FONT  = dict(family="Poppins, sans-serif", color=COLORS["text_dark"], size=11)
_TITLE_FONT = dict(family="Poppins, sans-serif", color=COLORS["navy"],      size=12)


# ── Capacity Utilisation — Horizontal Bar ─────────────────────────────────────

def capacity_bar_chart(capacity_df: pd.DataFrame) -> go.Figure:
    df     = capacity_df.sort_values("annual_billed_pct", ascending=True)
    colors = [get_band(v)["color"] for v in df["annual_billed_pct"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["annual_billed_pct"] * 100,
        y=df["name"],
        orientation="h",
        marker_color=colors,
        text=[f"{v*100:.1f}%" for v in df["annual_billed_pct"]],
        textposition="outside",
        textfont=dict(family="Poppins, sans-serif", size=10, color=COLORS["text_dark"]),
        hovertemplate="<b>%{y}</b><br>Annual Billed: %{x:.1f}%<extra></extra>",
    ))

    for threshold, label in [(50, "50%"), (75, "75%"), (100, "100%")]:
        fig.add_vline(
            x=threshold, line_dash="dash",
            line_color=COLORS["border"], line_width=1,
        )
        fig.add_annotation(
            x=threshold, y=1.01, yref="paper",
            text=label, showarrow=False,
            font=dict(family="Poppins, sans-serif", size=10, color=COLORS["text_muted"]),
            xanchor="center",
        )

    height = max(420, len(df) * 24 + 80)
    fig.update_layout(
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        margin=dict(l=200, r=80, t=40, b=40),
        xaxis=dict(
            title=dict(text="Annual Billed % (Contracted + Projected)", font=_TITLE_FONT),
            range=[0, max(df["annual_billed_pct"].max() * 115, 125)],
            ticksuffix="%",
            gridcolor=COLORS["border"],
            showgrid=True,
            tickfont=_TICK_FONT,
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(family="Poppins, sans-serif", color=COLORS["navy"], size=11),
        ),
        height=height,
        showlegend=False,
        font=_FONT,
    )
    return fig


# ── Utilisation Band Donut ────────────────────────────────────────────────────

def band_summary_donut(headcount_bands: list) -> go.Figure:
    labels = [b["label"] for b in headcount_bands]
    values = [b["count"]  for b in headcount_bands]

    band_color_map = {
        "Under 26%": COLORS["coral"],
        "26–50%":    COLORS["coral"],
        "50–75%":    COLORS["amber"],
        "75–100%":   COLORS["teal"],
        "Over 100%": COLORS["navy"],
    }
    colours = [band_color_map.get(l, COLORS["slate"]) for l in labels]

    fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.55,
        marker_colors=colours,
        textinfo="label+percent",
        textfont=dict(family="Poppins, sans-serif", size=11, color=COLORS["text_dark"]),
        hovertemplate="<b>%{label}</b><br>%{value} people (%{percent})<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor=COLORS["bg"],
        margin=dict(l=10, r=10, t=30, b=10),
        font=_FONT,
        showlegend=False,
        height=300,
    )
    return fig


# ── Monthly Heatmap ───────────────────────────────────────────────────────────

def monthly_heatmap(monthly_df: pd.DataFrame, max_rows: int = 75) -> go.Figure:
    df         = monthly_df.head(max_rows)
    month_cols = [f"{m}_pct" for m in MONTH_KEYS]
    z          = df[month_cols].values
    names      = df["name"].tolist()

    fig = go.Figure(go.Heatmap(
        z=z,
        x=MONTH_LABELS,
        y=names,
        colorscale=[
            [0.00, COLORS["coral"]],
            [0.50, COLORS["coral"]],
            [0.50, COLORS["amber"]],
            [0.75, COLORS["amber"]],
            [0.75, COLORS["teal"]],
            [1.00, COLORS["teal"]],
        ],
        zmin=0, zmax=100,
        text=[[f"{v:.0f}%" for v in row] for row in z],
        texttemplate="%{text}",
        textfont=dict(family="Poppins, sans-serif", size=9, color="#FFFFFF"),
        hovertemplate="<b>%{y}</b><br>%{x}: %{z:.1f}%<extra></extra>",
        colorbar=dict(
            title=dict(text="Util %", font=_TITLE_FONT),
            ticksuffix="%",
            tickfont=_TICK_FONT,
            thickness=12,
            len=0.6,
        ),
    ))

    height = max(420, len(df) * 24 + 100)
    fig.update_layout(
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        margin=dict(l=200, r=80, t=40, b=40),
        xaxis=dict(
            side="top",
            showgrid=False,
            tickfont=dict(family="Poppins, sans-serif", color=COLORS["navy"], size=11),
        ),
        yaxis=dict(
            showgrid=False,
            autorange="reversed",
            tickfont=dict(family="Poppins, sans-serif", color=COLORS["navy"], size=10),
        ),
        height=height,
        font=_FONT,
    )
    return fig


# ── Line Chart — Monthly Trajectories ────────────────────────────────────────

def monthly_line_chart(monthly_df: pd.DataFrame, selected_names: list) -> go.Figure:
    month_cols = [f"{m}_pct" for m in MONTH_KEYS]
    fig = go.Figure()

    avg = monthly_df[month_cols].mean()
    fig.add_trace(go.Scatter(
        x=MONTH_LABELS, y=avg.values,
        mode="lines+markers",
        name="Team Average",
        line=dict(color=COLORS["slate"], width=2, dash="dash"),
        marker=dict(size=5),
    ))

    palette = [COLORS["teal"], COLORS["coral"], COLORS["amber"],
               COLORS["navy"], "#9B59B6", "#2ECC71", "#E67E22"]

    for i, name in enumerate(selected_names):
        row = monthly_df[monthly_df["name"] == name]
        if row.empty:
            continue
        fig.add_trace(go.Scatter(
            x=MONTH_LABELS, y=row[month_cols].values[0],
            mode="lines+markers",
            name=name,
            line=dict(color=palette[i % len(palette)], width=2),
            marker=dict(size=6),
        ))

    for threshold, label in [(50, "50%"), (75, "75%"), (100, "100%")]:
        fig.add_hline(
            y=threshold, line_dash="dot",
            line_color=COLORS["border"], line_width=1,
        )
        fig.add_annotation(
            x=1.01, xref="paper", y=threshold,
            text=label, showarrow=False,
            font=dict(family="Poppins, sans-serif", size=9, color=COLORS["text_muted"]),
            xanchor="left",
        )

    fig.update_layout(
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        margin=dict(l=40, r=140, t=30, b=40),
        xaxis=dict(
            showgrid=False,
            tickfont=_TICK_FONT,
        ),
        yaxis=dict(
            title=dict(text="Utilisation %", font=_TITLE_FONT),
            range=[0, max(120, monthly_df[month_cols].max().max() * 1.1)],
            ticksuffix="%",
            gridcolor=COLORS["border"],
            tickfont=_TICK_FONT,
        ),
        legend=dict(
            orientation="v", x=1.02, y=1.0,
            font=dict(family="Poppins, sans-serif", size=11, color=COLORS["text_dark"]),
        ),
        font=_FONT,
        height=420,
    )
    return fig


# ── People x Commercial Bar Chart ─────────────────────────────────────────────

def commercial_bar_chart(people_commercial: dict) -> go.Figure:
    sections = list(people_commercial.keys())
    values   = [people_commercial[s].get("value_billed", 0) or 0 for s in sections]
    colors   = [COLORS["teal"], COLORS["slate"], COLORS["navy"],
                COLORS["amber"], COLORS["coral"], COLORS["text_muted"]]

    fig = go.Figure(go.Bar(
        x=sections,
        y=values,
        marker_color=colors[:len(sections)],
        text=[f"AED {v:,.0f}" for v in values],
        textposition="outside",
        textfont=dict(family="Poppins, sans-serif", size=10, color=COLORS["text_dark"]),
        hovertemplate="<b>%{x}</b><br>Value Billed: AED %{y:,.0f}<extra></extra>",
    ))

    fig.update_layout(
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        margin=dict(l=40, r=40, t=40, b=80),
        xaxis=dict(
            showgrid=False,
            tickangle=-20,
            tickfont=dict(family="Poppins, sans-serif", color=COLORS["navy"], size=11),
        ),
        yaxis=dict(
            title=dict(text="AED", font=_TITLE_FONT),
            gridcolor=COLORS["border"],
            tickformat=",",
            tickfont=_TICK_FONT,
        ),
        font=_FONT,
        height=400,
        showlegend=False,
    )
    return fig


# ── Headcount by Role — Horizontal Bar ───────────────────────────────────────

def headcount_bar(by_role_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure(go.Bar(
        x=by_role_df["count"],
        y=by_role_df["role"],
        orientation="h",
        marker_color=COLORS["slate"],
        text=by_role_df["count"],
        textposition="outside",
        textfont=dict(family="Poppins, sans-serif", size=11, color=COLORS["text_dark"]),
        hovertemplate="<b>%{y}</b><br>%{x} people<extra></extra>",
    ))
    fig.update_layout(
        plot_bgcolor=COLORS["bg"],
        paper_bgcolor=COLORS["bg"],
        margin=dict(l=200, r=60, t=20, b=30),
        xaxis=dict(
            showgrid=False,
            tickfont=_TICK_FONT,
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(family="Poppins, sans-serif", color=COLORS["navy"], size=12),
        ),
        font=_FONT,
        height=320,
        showlegend=False,
    )
    return fig
