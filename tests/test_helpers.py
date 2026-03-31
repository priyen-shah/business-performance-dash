"""
Tests for utils/helpers.py

Covers: data loading, filter logic, currency formatting,
delta formatting, KPI delta computation.
"""

import pandas as pd
import pytest

from utils.helpers import (
    apply_filters,
    compute_kpi_deltas,
    format_currency,
    format_delta,
    kpi_delta,
    load_data,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def raw_df():
    """Load the real dataset once for all tests in this module."""
    return load_data()


@pytest.fixture
def sample_df():
    """Small synthetic dataframe for fast, isolated filter tests."""
    return pd.DataFrame({
        "Order ID":    ["A1", "A2", "A3", "A4", "A5", "A6"],
        "Order Date":  pd.to_datetime([
            "2015-01-10", "2015-07-20", "2016-03-15",
            "2016-09-01", "2017-02-28", "2017-11-05",
        ]),
        "Year":        [2015, 2015, 2016, 2016, 2017, 2017],
        "Region":      ["East", "West", "East", "Central", "West", "South"],
        "Category":    ["Furniture", "Technology", "Office Supplies",
                        "Technology", "Furniture", "Office Supplies"],
        "Segment":     ["Consumer", "Corporate", "Consumer",
                        "Home Office", "Corporate", "Consumer"],
        "Sales":       [100.0, 200.0, 150.0, 300.0, 250.0, 80.0],
        "Profit":      [20.0, -10.0, 30.0, 60.0, -5.0, 15.0],
        "Quantity":    [2, 1, 3, 4, 2, 1],
        "Discount":    [0.0, 0.2, 0.1, 0.0, 0.3, 0.0],
        "Month Label": ["Jan 2015", "Jul 2015", "Mar 2016",
                        "Sep 2016", "Feb 2017", "Nov 2017"],
        "Month Sort":  pd.to_datetime([
            "2015-01-01", "2015-07-01", "2016-03-01",
            "2016-09-01", "2017-02-01", "2017-11-01",
        ]),
    })


# ── load_data ─────────────────────────────────────────────────────────────────

class TestLoadData:
    def test_returns_dataframe(self, raw_df):
        assert isinstance(raw_df, pd.DataFrame)

    def test_row_count(self, raw_df):
        assert len(raw_df) == 9994

    def test_required_columns_present(self, raw_df):
        required = [
            "Order ID", "Order Date", "Year", "Month Label", "Month Sort",
            "Sales", "Profit", "Quantity", "Discount",
            "Category", "Sub-Category", "Region", "Segment",
            "Product Name", "State",
        ]
        for col in required:
            assert col in raw_df.columns, f"Missing column: {col}"

    def test_order_date_is_datetime(self, raw_df):
        assert pd.api.types.is_datetime64_any_dtype(raw_df["Order Date"])

    def test_year_column_derived_correctly(self, raw_df):
        assert set(raw_df["Year"].unique()) == {2014, 2015, 2016, 2017}

    def test_no_null_sales(self, raw_df):
        assert raw_df["Sales"].isna().sum() == 0

    def test_no_null_profit(self, raw_df):
        assert raw_df["Profit"].isna().sum() == 0

    def test_categories(self, raw_df):
        assert set(raw_df["Category"].unique()) == {
            "Furniture", "Office Supplies", "Technology"
        }

    def test_regions(self, raw_df):
        assert set(raw_df["Region"].unique()) == {
            "Central", "East", "South", "West"
        }

    def test_segments(self, raw_df):
        assert set(raw_df["Segment"].unique()) == {
            "Consumer", "Corporate", "Home Office"
        }


# ── apply_filters ─────────────────────────────────────────────────────────────

class TestApplyFilters:
    def test_filter_by_single_year(self, sample_df):
        result = apply_filters(sample_df, [2015], [], [], [])
        assert set(result["Year"].unique()) == {2015}
        assert len(result) == 2

    def test_filter_by_multiple_years(self, sample_df):
        result = apply_filters(sample_df, [2015, 2016], [], [], [])
        assert set(result["Year"].unique()) == {2015, 2016}
        assert len(result) == 4

    def test_filter_by_region(self, sample_df):
        result = apply_filters(sample_df, [], ["East"], [], [])
        assert all(result["Region"] == "East")

    def test_filter_by_category(self, sample_df):
        result = apply_filters(sample_df, [], [], ["Furniture"], [])
        assert all(result["Category"] == "Furniture")

    def test_filter_by_segment(self, sample_df):
        result = apply_filters(sample_df, [], [], [], ["Consumer"])
        assert all(result["Segment"] == "Consumer")

    def test_combined_filters(self, sample_df):
        result = apply_filters(sample_df, [2016], ["East"], ["Office Supplies"], ["Consumer"])
        assert len(result) == 1
        assert result.iloc[0]["Order ID"] == "A3"

    def test_empty_filters_return_all_rows(self, sample_df):
        result = apply_filters(sample_df, [], [], [], [])
        assert len(result) == len(sample_df)

    def test_filter_produces_no_rows_when_no_match(self, sample_df):
        result = apply_filters(sample_df, [2020], [], [], [])
        assert len(result) == 0

    def test_original_dataframe_not_mutated(self, sample_df):
        original_len = len(sample_df)
        apply_filters(sample_df, [2015], ["East"], [], [])
        assert len(sample_df) == original_len


# ── format_currency ────────────────────────────────────────────────────────────

class TestFormatCurrency:
    def test_millions(self):
        assert format_currency(2_345_678) == "$2.35M"

    def test_millions_exact(self):
        assert format_currency(1_000_000) == "$1.00M"

    def test_thousands(self):
        assert format_currency(45_000) == "$45.0K"

    def test_thousands_boundary(self):
        assert format_currency(1_000) == "$1.0K"

    def test_below_thousand(self):
        assert format_currency(999) == "$999.00"

    def test_zero(self):
        assert format_currency(0) == "$0.00"

    def test_negative_millions(self):
        assert format_currency(-2_000_000) == "$-2.00M"

    def test_negative_thousands(self):
        result = format_currency(-50_000)
        assert "K" in result
        assert "-" in result


# ── format_delta ──────────────────────────────────────────────────────────────

class TestFormatDelta:
    def test_positive_delta_arrow(self):
        text, style = format_delta(12.5)
        assert "12.5" in text
        assert "color:#2ECC71" in style

    def test_negative_delta_arrow(self):
        text, style = format_delta(-3.2)
        assert "3.2" in text
        assert "color:#E74C3C" in style

    def test_none_delta_returns_empty(self):
        text, style = format_delta(None)
        assert text == ""

    def test_zero_delta_is_positive(self):
        text, style = format_delta(0.0)
        assert "color:#2ECC71" in style

    def test_delta_one_decimal_place(self):
        text, _ = format_delta(7.555)
        assert "7.6" in text


# ── kpi_delta ─────────────────────────────────────────────────────────────────

class TestKpiDelta:
    def test_positive_growth(self):
        result = kpi_delta(120, 100)
        assert result == pytest.approx(20.0)

    def test_negative_growth(self):
        result = kpi_delta(80, 100)
        assert result == pytest.approx(-20.0)

    def test_zero_prior_returns_none(self):
        assert kpi_delta(100, 0) is None

    def test_zero_current(self):
        result = kpi_delta(0, 100)
        assert result == pytest.approx(-100.0)

    def test_identical_values(self):
        result = kpi_delta(100, 100)
        assert result == pytest.approx(0.0)

    def test_negative_current_and_prior(self):
        # Both negative: current less negative = improvement
        result = kpi_delta(-50, -100)
        assert result == pytest.approx(50.0)


# ── compute_kpi_deltas ────────────────────────────────────────────────────────

class TestComputeKpiDeltas:
    def test_multiple_years_splits_correctly(self, sample_df):
        current, prior = compute_kpi_deltas(sample_df, [2015, 2016, 2017])
        assert set(current["Year"].unique()) == {2017}
        assert set(prior["Year"].unique()) == {2016}

    def test_two_years_current_is_most_recent(self, sample_df):
        current, prior = compute_kpi_deltas(sample_df, [2015, 2016])
        assert set(current["Year"].unique()) == {2016}
        assert set(prior["Year"].unique()) == {2015}

    def test_single_year_splits_into_h1_h2(self, sample_df):
        current, prior = compute_kpi_deltas(sample_df, [2015])
        # H2: July onwards — only "Jul 2015" row
        assert len(current) == 1
        assert current.iloc[0]["Month Label"] == "Jul 2015"
        # H1: before July — only "Jan 2015" row
        assert len(prior) == 1
        assert prior.iloc[0]["Month Label"] == "Jan 2015"

    def test_empty_years_returns_full_df(self, sample_df):
        current, prior = compute_kpi_deltas(sample_df, [])
        assert len(current) == len(sample_df)
        assert len(prior) == len(sample_df)

    def test_current_and_prior_are_disjoint_for_two_years(self, sample_df):
        current, prior = compute_kpi_deltas(sample_df, [2015, 2016])
        shared_ids = set(current["Order ID"]) & set(prior["Order ID"])
        assert len(shared_ids) == 0
