# Copyright (c) 2026 Stratiq. All rights reserved.
# This software is proprietary and confidential.
# Unauthorised copying, distribution, or modification is strictly prohibited.

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from utils.helpers import (
    load_data,
    apply_filters,
    format_currency,
    format_delta,
    compute_kpi_deltas,
    kpi_delta,
)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Stratiq Business Performance Dashboard", layout="wide")

# ── Colour palette ────────────────────────────────────────────────────────────
C_BG = "#F7F8FA"
C_SIDEBAR = "#4E7A5F"
C_ACCENT = "#2ECC71"
C_ACCENT2 = "#1A7F4B"
C_CARD_BG = "#FFFFFF"
C_CARD_BORDER = "#E0E4EA"
C_TEXT = "#1C2B3A"
C_TEXT2 = "#6B7280"
C_POS = "#2ECC71"
C_NEG = "#E74C3C"
C_NEU = "#3498DB"
C_NAVY = "#2E5B8A"
C_GREY = "#95A5A6"

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <style>
      /* App background */
      .stApp {{
          background-color: {C_BG};
      }}

      /* Sidebar background and text */
      [data-testid="stSidebar"] {{
          background-color: {C_SIDEBAR} !important;
      }}
      [data-testid="stSidebar"] * {{
          color: {C_CARD_BG} !important;
      }}
      [data-testid="stSidebar"] .stMarkdown h1,
      [data-testid="stSidebar"] .stMarkdown h2,
      [data-testid="stSidebar"] .stMarkdown h3 {{
          color: {C_CARD_BG} !important;
      }}

      /* Radio button label colour override */
      [data-testid="stSidebar"] label {{
          color: {C_CARD_BG} !important;
      }}


      /* Multiselect tags */
      [data-testid="stSidebar"] [data-baseweb="tag"] {{
          background-color: #E4EEF0 !important;
          border: 1px solid #16232A !important;
          border-radius: 4px !important;
      }}
      [data-testid="stSidebar"] [data-baseweb="tag"] span {{
          color: {C_TEXT} !important;
      }}
      [data-testid="stSidebar"] [data-baseweb="tag"] [role="presentation"] svg {{
          fill: {C_TEXT} !important;
      }}

      /* Remove default padding/margins on main block */
      .block-container {{
          padding-top: 2rem;
          padding-bottom: 2rem;
      }}

      /* KPI card */
      .kpi-card {{
          background-color: {C_CARD_BG};
          border: 1px solid {C_CARD_BORDER};
          border-radius: 10px;
          padding: 20px 24px;
          margin-bottom: 8px;
      }}
      .kpi-label {{
          font-size: 13px;
          font-weight: 600;
          color: {C_TEXT2};
          text-transform: uppercase;
          letter-spacing: 0.06em;
          margin-bottom: 6px;
      }}
      .kpi-value {{
          font-size: 28px;
          font-weight: 700;
          color: {C_TEXT};
          margin-bottom: 4px;
      }}
      .kpi-delta {{
          font-size: 13px;
          font-weight: 500;
      }}

      /* Region card */
      .region-card {{
          background-color: {C_CARD_BG};
          border: 1px solid {C_CARD_BORDER};
          border-radius: 10px;
          border-left-width: 5px;
          padding: 18px 20px;
          margin-bottom: 8px;
      }}
      .region-label {{
          font-size: 13px;
          font-weight: 700;
          color: {C_TEXT2};
          text-transform: uppercase;
          letter-spacing: 0.06em;
      }}
      .region-value {{
          font-size: 22px;
          font-weight: 700;
          color: {C_TEXT};
          margin-top: 4px;
      }}
      .region-margin {{
          font-size: 13px;
          color: {C_TEXT2};
          margin-top: 2px;
      }}

      /* Chart card wrapper */
      .chart-card {{
          background-color: {C_CARD_BG};
          border: 1px solid {C_CARD_BORDER};
          border-radius: 10px;
          padding: 16px;
          margin-bottom: 16px;
      }}

      /* Page header */
      .page-header {{
          font-size: 26px;
          font-weight: 700;
          color: {C_TEXT};
          margin-bottom: 4px;
      }}
      .page-subheader {{
          font-size: 15px;
          color: {C_TEXT2};
          margin-bottom: 24px;
      }}

      /* Sidebar section headers */
      .sidebar-section {{
          font-size: 11px;
          font-weight: 700;
          letter-spacing: 0.12em;
          color: rgba(255,255,255,0.5) !important;
          text-transform: uppercase;
          margin-top: 20px;
          margin-bottom: 8px;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)

CHART_LAYOUT = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family="sans-serif", color=C_TEXT),
    margin=dict(l=16, r=16, t=40, b=16),
)


def chart_card(fig, title=None):
    """Wrap a plotly figure in a styled card."""
    inner = ""
    if title:
        inner += f'<div style="font-size:15px;font-weight:700;color:{C_TEXT};margin-bottom:8px;">{title}</div>'
    st.markdown(f'<div class="chart-card">{inner}</div>', unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True)


# ── Load data ─────────────────────────────────────────────────────────────────
df_raw = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        f'<div style="font-size:22px;font-weight:800;color:#FFFFFF;'
        f'letter-spacing:0.04em;padding:8px 0 4px 0;">STRATIQ</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-section">NAVIGATION</div>', unsafe_allow_html=True)
    page = st.radio(
        label="",
        options=["Overview", "Product Analysis", "Regional Analysis"],
        label_visibility="collapsed",
    )

    st.markdown('<div class="sidebar-section">FILTERS</div>', unsafe_allow_html=True)

    all_years = sorted(df_raw["Year"].unique().tolist())
    all_regions = sorted(df_raw["Region"].unique().tolist())
    all_categories = sorted(df_raw["Category"].unique().tolist())
    all_segments = sorted(df_raw["Segment"].unique().tolist())

    sel_years = st.multiselect("Year", options=all_years, default=all_years)
    sel_regions = st.multiselect("Region", options=all_regions, default=all_regions)
    sel_categories = st.multiselect("Category", options=all_categories, default=all_categories)
    sel_segments = st.multiselect("Segment", options=all_segments, default=all_segments)

# ── Apply global filters ──────────────────────────────────────────────────────
df = apply_filters(df_raw, sel_years, sel_regions, sel_categories, sel_segments)

# ── Helper: delta vs prior period (uses region/category/segment filters but
#    separates year-based current vs prior) ────────────────────────────────────
df_current, df_prior = compute_kpi_deltas(df, sel_years)

# For regional-filter-aware deltas we also need filtered prior
df_prior_filtered = apply_filters(
    df_raw,
    ([sorted(sel_years)[-2]] if sel_years and len(sel_years) >= 2 else None),
    sel_regions,
    sel_categories,
    sel_segments,
) if sel_years and len(sel_years) >= 2 else df_prior


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "Overview":
    st.markdown('<div class="page-header">Business Performance Overview</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subheader">A snapshot of your business performance across revenue, profit, and growth.</div>',
        unsafe_allow_html=True,
    )

    # ── KPI values ──────────────────────────────────────────────────────────
    total_revenue = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
    total_orders = df["Order ID"].nunique()

    cur_rev = df_current["Sales"].sum()
    pri_rev = df_prior["Sales"].sum()
    cur_prof = df_current["Profit"].sum()
    pri_prof = df_prior["Profit"].sum()
    cur_orders = df_current["Order ID"].nunique()
    pri_orders = df_prior["Order ID"].nunique()

    cur_margin = (cur_prof / cur_rev * 100) if cur_rev else 0
    pri_margin = (pri_prof / pri_rev * 100) if pri_rev else 0

    d_rev = kpi_delta(cur_rev, pri_rev)
    d_prof = kpi_delta(cur_prof, pri_prof)
    d_margin = kpi_delta(cur_margin, pri_margin)
    d_orders = kpi_delta(cur_orders, pri_orders)

    def sparkline_svg(positive):
        if positive:
            points = "0,22 10,17 20,19 30,12 40,8 50,5 60,1"
            colour = "#2ECC71"
        else:
            points = "0,1 10,5 20,4 30,10 40,15 50,19 60,22"
            colour = "#E74C3C"
        return (
            f'<svg width="64" height="28" viewBox="0 0 64 28" fill="none">'
            f'<polyline points="{points}" stroke="{colour}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'</svg>'
        )

    def kpi_card(label, value, delta_pct):
        _, delta_style = format_delta(delta_pct)
        if delta_pct is None:
            bg, border, spark = "#FFFFFF", C_CARD_BORDER, ""
            value_colour = C_TEXT
            delta_inline = ""
        elif delta_pct >= 0:
            bg, border = "#EAF5EE", "#C3E6CB"
            value_colour = "#2ECC71"
            spark = sparkline_svg(True)
            delta_inline = f'<span style="font-size:13px;font-weight:600;color:#2ECC71;margin-left:8px;">| +{abs(delta_pct):.1f}%</span>'
        else:
            bg, border = "#FEF0F0", "#F5C6CB"
            value_colour = "#E74C3C"
            spark = sparkline_svg(False)
            delta_inline = f'<span style="font-size:13px;font-weight:600;color:#E74C3C;margin-left:8px;">| -{abs(delta_pct):.1f}%</span>'
        return f"""
        <div style="background:{bg};border:1px solid {border};border-radius:12px;
                    padding:18px 20px 16px 20px;margin-bottom:8px;">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;">
                <span style="font-size:12px;font-weight:700;color:{C_TEXT2};
                             text-transform:uppercase;letter-spacing:0.07em;">{label}</span>
                {spark}
            </div>
            <div style="display:flex;align-items:baseline;flex-wrap:wrap;">
                <span style="font-size:26px;font-weight:700;color:{value_colour};">{value}</span>
                {delta_inline}
            </div>
        </div>
        """

    col1, col2, col3, col4 = st.columns(4)
    col1.markdown(kpi_card("Total Revenue", format_currency(total_revenue), d_rev), unsafe_allow_html=True)
    col2.markdown(kpi_card("Total Profit", format_currency(total_profit), d_prof), unsafe_allow_html=True)
    col3.markdown(kpi_card("Profit Margin", f"{profit_margin:.1f}%", d_margin), unsafe_allow_html=True)
    col4.markdown(kpi_card("Total Orders", f"{total_orders:,}", d_orders), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 2: Monthly Trend + Revenue by Category ────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        monthly = (
            df.groupby(["Month Sort", "Month Label"])[["Sales", "Profit"]]
            .sum()
            .reset_index()
            .sort_values("Month Sort")
        )
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=monthly["Month Label"], y=monthly["Sales"],
            mode="lines+markers", name="Revenue",
            line=dict(color="#C9882A", width=2),
            marker=dict(size=4),
        ))
        fig_trend.add_trace(go.Scatter(
            x=monthly["Month Label"], y=monthly["Profit"],
            mode="lines+markers", name="Profit",
            line=dict(color=C_NEU, width=2),
            marker=dict(size=4),
        ))
        six_monthly_ticks = monthly[monthly["Month Sort"].dt.month.isin([1, 7])]["Month Label"].tolist()
        fig_trend.update_layout(
            **CHART_LAYOUT,
            title="Revenue & Profit Trend",
            xaxis_title="Month",
            yaxis_title="Amount ($)",
            legend=dict(orientation="h", y=-0.2),
        )
        fig_trend.update_xaxes(
            tickmode="array",
            tickvals=six_monthly_ticks,
            ticktext=six_monthly_ticks,
            tickangle=-45,
            tickfont=dict(size=10),
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        cat_rev = (
            df.groupby("Category")["Sales"].sum().reset_index()
            .sort_values("Sales", ascending=True)
        )
        fig_cat = px.bar(
            cat_rev, x="Sales", y="Category", orientation="h",
            color_discrete_sequence=[C_NAVY],
            labels={"Sales": "Revenue ($)", "Category": "Category"},
        )
        fig_cat.update_layout(**CHART_LAYOUT, title="Revenue by Category")
        st.plotly_chart(fig_cat, use_container_width=True)

    # ── Row 3: Segment Donut + Monthly Order Volume ───────────────────────
    col_left2, col_right2 = st.columns(2)

    with col_left2:
        seg_rev = df.groupby("Segment")["Sales"].sum().reset_index()
        fig_donut = px.pie(
            seg_rev, names="Segment", values="Sales",
            hole=0.55,
            color_discrete_sequence=[C_NAVY, "#C9882A", "#C0534F"],
        )
        fig_donut.update_traces(textinfo="label+percent", hovertemplate="%{label}: $%{value:,.0f}")
        fig_donut.update_layout(**CHART_LAYOUT, title="Revenue by Segment", showlegend=True)
        st.plotly_chart(fig_donut, use_container_width=True)

    with col_right2:
        orders_monthly = (
            df.groupby(["Month Sort", "Month Label"])["Order ID"]
            .nunique()
            .reset_index()
            .rename(columns={"Order ID": "Orders"})
            .sort_values("Month Sort")
        )
        fig_orders = px.bar(
            orders_monthly, x="Month Label", y="Orders",
            color_discrete_sequence=[C_NAVY],
            labels={"Month Label": "Month", "Orders": "Number of Orders"},
        )
        six_monthly_ticks_orders = orders_monthly[orders_monthly["Month Sort"].dt.month.isin([1, 7])]["Month Label"].tolist()
        fig_orders.update_layout(**CHART_LAYOUT, title="Order Volume Over Time")
        fig_orders.update_xaxes(
            tickmode="array",
            tickvals=six_monthly_ticks_orders,
            ticktext=six_monthly_ticks_orders,
            tickangle=-45,
            tickfont=dict(size=10),
        )
        st.plotly_chart(fig_orders, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — PRODUCT ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Product Analysis":
    st.markdown('<div class="page-header">Product Performance Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subheader">Understand which products and categories are driving profit — and which are dragging it down.</div>',
        unsafe_allow_html=True,
    )

    # ── Row 1 ────────────────────────────────────────────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        cat_margin = (
            df.groupby("Category")
            .apply(lambda g: (g["Profit"].sum() / g["Sales"].sum() * 100) if g["Sales"].sum() else 0)
            .reset_index()
            .rename(columns={0: "Profit Margin %"})
            .sort_values("Profit Margin %", ascending=True)
        )
        fig_pm = go.Figure(go.Bar(
            x=cat_margin["Profit Margin %"],
            y=cat_margin["Category"],
            orientation="h",
            marker_color=C_NAVY,
        ))
        fig_pm.update_layout(
            **CHART_LAYOUT,
            title="Profit Margin by Category",
            xaxis_title="Profit Margin (%)",
            yaxis_title="Category",
        )
        st.plotly_chart(fig_pm, use_container_width=True)

    with col_right:
        sub_agg = (
            df.groupby(["Sub-Category", "Category"])
            .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
            .reset_index()
        )
        fig_scatter = px.scatter(
            sub_agg, x="Revenue", y="Profit",
            size="Quantity", color="Category",
            hover_name="Sub-Category",
            color_discrete_sequence=[C_POS, C_NEU, C_ACCENT2],
            labels={"Revenue": "Total Revenue ($)", "Profit": "Total Profit ($)"},
            size_max=40,
        )
        fig_scatter.update_layout(**CHART_LAYOUT, title="Revenue vs Profit by Sub-Category")
        st.plotly_chart(fig_scatter, use_container_width=True)

    # ── Row 2: Top/Bottom Products Table ──────────────────────────────────
    st.markdown(
        f'<div style="font-size:16px;font-weight:700;color:{C_TEXT};margin-top:8px;margin-bottom:8px;">'
        f"Product Performance Breakdown</div>",
        unsafe_allow_html=True,
    )

    product_agg = (
        df.groupby(["Product Name", "Category"])
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
        )
        .reset_index()
    )
    product_agg["Profit Margin %"] = (
        product_agg["Total_Profit"] / product_agg["Total_Sales"] * 100
    ).where(product_agg["Total_Sales"] != 0, 0)

    show_top = st.toggle("Show Top Performers", value=True)
    if show_top:
        table_df = product_agg.nlargest(10, "Profit Margin %")
    else:
        table_df = product_agg.nsmallest(10, "Profit Margin %")

    display_df = table_df[["Product Name", "Category", "Total_Sales", "Total_Profit", "Profit Margin %"]].copy()
    display_df = display_df.rename(columns={
        "Total_Sales": "Total Revenue ($)",
        "Total_Profit": "Total Profit ($)",
    })

    styler = display_df.style.format({
        "Total Revenue ($)": "${:,.2f}",
        "Total Profit ($)": "${:,.2f}",
        "Profit Margin %": "{:.1f}%",
    })
    if not show_top:
        styler = styler.background_gradient(cmap="Reds_r", subset=["Profit Margin %"])
    st.dataframe(styler, use_container_width=True, hide_index=True)

    # ── Row 3: Discount Impact ────────────────────────────────────────────
    st.markdown(
        f'<div style="font-size:16px;font-weight:700;color:{C_TEXT};margin-top:16px;margin-bottom:4px;">'
        f"How Discounting Affects Profit</div>"
        f'<div style="font-size:12px;color:{C_TEXT2};margin-bottom:8px;">'
        f"Each point represents a single transaction</div>",
        unsafe_allow_html=True,
    )

    disc_colours = {"Furniture": C_POS, "Office Supplies": C_NEU, "Technology": C_ACCENT2}
    fig_disc = go.Figure()

    for cat, grp in df.groupby("Category"):
        colour = disc_colours.get(cat, C_NEU)
        fig_disc.add_trace(go.Scatter(
            x=grp["Discount"], y=grp["Profit"],
            mode="markers",
            name=cat,
            marker=dict(color=colour, opacity=0.45, size=5),
            legendgroup=cat,
        ))
        # Manual OLS trendline using numpy — no statsmodels dependency
        x_vals = grp["Discount"].values
        y_vals = grp["Profit"].values
        if len(x_vals) >= 2 and x_vals.std() > 0:
            coeffs = np.polyfit(x_vals, y_vals, 1)
            x_line = np.linspace(x_vals.min(), x_vals.max(), 100)
            y_line = np.polyval(coeffs, x_line)
            fig_disc.add_trace(go.Scatter(
                x=x_line, y=y_line,
                mode="lines",
                name=f"{cat} trend",
                line=dict(color=colour, width=2, dash="dot"),
                legendgroup=cat,
                showlegend=False,
            ))

    fig_disc.update_layout(
        **CHART_LAYOUT,
        xaxis_title="Discount Rate",
        yaxis_title="Profit ($)",
    )
    st.plotly_chart(fig_disc, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — REGIONAL ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Regional Analysis":
    st.markdown('<div class="page-header">Regional Performance Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subheader">See where your business is growing and where it needs attention.</div>',
        unsafe_allow_html=True,
    )

    overall_margin = (df["Profit"].sum() / df["Sales"].sum() * 100) if df["Sales"].sum() else 0

    # ── Row 1: Four Regional KPI Cards ───────────────────────────────────
    regions_ordered = ["South", "West", "Central", "East"]
    region_cols = st.columns(4)

    def region_sparkline(positive):
        if positive:
            points = "0,22 10,17 20,19 30,12 40,8 50,5 60,1"
            colour = "#2ECC71"
        else:
            points = "0,1 10,5 20,4 30,10 40,15 50,19 60,22"
            colour = "#E74C3C"
        return (
            f'<svg width="64" height="28" viewBox="0 0 64 28" fill="none">'
            f'<polyline points="{points}" stroke="{colour}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'</svg>'
        )

    for i, region in enumerate(regions_ordered):
        r_df = df[df["Region"] == region]
        r_rev = r_df["Sales"].sum()
        r_margin = (r_df["Profit"].sum() / r_rev * 100) if r_rev else 0
        positive = r_margin >= overall_margin
        bg = "#EAF5EE" if positive else "#FEF0F0"
        border = "#C3E6CB" if positive else "#F5C6CB"
        margin_colour = "#2ECC71" if positive else "#E74C3C"
        spark = region_sparkline(positive)
        with region_cols[i]:
            st.markdown(
                f'<div style="background:{bg};border:1px solid {border};border-radius:12px;'
                f'padding:18px 20px 16px 20px;margin-bottom:8px;">'
                f'<div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;">'
                f'<span style="font-size:12px;font-weight:700;color:{C_TEXT2};'
                f'text-transform:uppercase;letter-spacing:0.07em;">{region}</span>'
                f'{spark}</div>'
                f'<div style="display:flex;align-items:baseline;flex-wrap:wrap;">'
                f'<span style="font-size:22px;font-weight:700;color:{margin_colour};">{format_currency(r_rev)}</span>'
                f'<span style="font-size:13px;font-weight:600;color:{margin_colour};margin-left:8px;">| {r_margin:.1f}% margin</span>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 2: Top States + Margin by Region ─────────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        state_rev = (
            df.groupby("State")["Sales"].sum().reset_index()
            .nlargest(15, "Sales")
            .sort_values("Sales", ascending=True)
        )
        fig_states = px.bar(
            state_rev, x="Sales", y="State", orientation="h",
            color_discrete_sequence=[C_NAVY],
            labels={"Sales": "Revenue ($)", "State": "State"},
        )
        fig_states.update_layout(**CHART_LAYOUT, title="Top 15 States by Revenue")
        st.plotly_chart(fig_states, use_container_width=True)

    with col_right:
        region_margin_df = (
            df.groupby("Region")
            .apply(lambda g: (g["Profit"].sum() / g["Sales"].sum() * 100) if g["Sales"].sum() else 0)
            .reset_index()
            .rename(columns={0: "Profit Margin %"})
        )
        bar_colours_r = [C_NAVY if i % 2 == 0 else C_GREY for i in range(len(region_margin_df))]
        fig_reg = go.Figure(go.Bar(
            x=region_margin_df["Region"],
            y=region_margin_df["Profit Margin %"],
            marker_color=bar_colours_r,
        ))
        fig_reg.update_layout(
            **CHART_LAYOUT,
            title="Profit Margin by Region",
            xaxis_title="Region",
            yaxis_title="Profit Margin (%)",
        )
        st.plotly_chart(fig_reg, use_container_width=True)

    # ── Row 3: Region × Category Heatmap ─────────────────────────────────
    st.markdown(
        f'<div style="font-size:16px;font-weight:700;color:{C_TEXT};margin-top:8px;margin-bottom:8px;">'
        f"Profit Heatmap — Region vs Category</div>",
        unsafe_allow_html=True,
    )

    heatmap_df = (
        df.groupby(["Region", "Category"])["Profit"]
        .sum()
        .reset_index()
        .pivot(index="Region", columns="Category", values="Profit")
    )
    fig_heat = go.Figure(go.Heatmap(
        z=heatmap_df.values,
        x=heatmap_df.columns.tolist(),
        y=heatmap_df.index.tolist(),
        colorscale="Greens",
        hovertemplate="Region: %{y}<br>Category: %{x}<br>Profit: $%{z:,.0f}<extra></extra>",
    ))
    fig_heat.update_layout(
        **CHART_LAYOUT,
        xaxis_title="Category",
        yaxis_title="Region",
        height=300,
    )
    st.plotly_chart(fig_heat, use_container_width=True)
