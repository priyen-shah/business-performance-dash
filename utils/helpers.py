# Copyright (c) 2026 Stratiq. All rights reserved.
# This software is proprietary and confidential.
# Unauthorised copying, distribution, or modification is strictly prohibited.

import pandas as pd
import streamlit as st


@st.cache_data
def load_data():
    df = pd.read_csv("data/superstore.csv", encoding="latin1")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Year"] = df["Order Date"].dt.year
    df["Month Label"] = df["Order Date"].dt.strftime("%b %Y")
    df["Month Sort"] = df["Order Date"].dt.to_period("M").apply(lambda x: x.start_time)
    return df


def apply_filters(df, years, regions, categories, segments):
    if years:
        df = df[df["Year"].isin(years)]
    if regions:
        df = df[df["Region"].isin(regions)]
    if categories:
        df = df[df["Category"].isin(categories)]
    if segments:
        df = df[df["Segment"].isin(segments)]
    return df


def format_currency(value):
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    elif abs(value) >= 1_000:
        return f"${value / 1_000:.1f}K"
    else:
        return f"${value:.2f}"


def format_delta(delta_pct):
    if delta_pct is None:
        return "", "color:#6B7280"
    arrow = "&#9650;" if delta_pct >= 0 else "&#9660;"
    colour = "#2ECC71" if delta_pct >= 0 else "#E74C3C"
    return f"{arrow} {abs(delta_pct):.1f}%", f"color:{colour}"


def compute_kpi_deltas(df_full, selected_years):
    """
    Returns (current_df, prior_df) for delta comparison.
    Multiple years: current = most recent year, prior = one before it.
    Single year: current = H2, prior = H1.
    """
    if not selected_years or len(selected_years) == 0:
        return df_full, df_full

    sorted_years = sorted(selected_years)

    if len(sorted_years) >= 2:
        current_year = sorted_years[-1]
        prior_year = sorted_years[-2]
        current = df_full[df_full["Year"] == current_year]
        prior = df_full[df_full["Year"] == prior_year]
    else:
        year = sorted_years[0]
        year_df = df_full[df_full["Year"] == year]
        current = year_df[year_df["Order Date"].dt.month >= 7]
        prior = year_df[year_df["Order Date"].dt.month < 7]

    return current, prior


def kpi_delta(current_val, prior_val):
    if prior_val == 0:
        return None
    return ((current_val - prior_val) / abs(prior_val)) * 100
