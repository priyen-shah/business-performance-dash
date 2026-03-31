# Stratiq Business Performance Dashboard


A professional, client-facing business intelligence dashboard built with Streamlit. Designed as a portfolio piece demonstrating Stratiq's data consulting capability to SMB clients — entirely framed in business language with no technical jargon visible to the end user.

---

## Features

**Three analytical pages:**

- **Overview** — Revenue, profit, margin and order KPIs with period-over-period delta indicators, monthly revenue and profit trend, revenue by category, segment breakdown, and order volume over time
- **Product Analysis** — Profit margin by category, revenue vs profit scatter by sub-category, top/bottom product performer table with colour-scaled margins, and discount impact analysis
- **Regional Analysis** — Per-region KPI cards, top 15 states by revenue, profit margin by region, and a region × category profit heatmap

**Key behaviours:**
- All four sidebar filters (Year, Region, Category, Segment) update every chart and KPI on every page simultaneously
- KPI cards show period-over-period delta with green/red tinted backgrounds and sparklines — multiple years selected compares the two most recent; single year selected compares H1 vs H2
- Regional cards apply the same tinted treatment, benchmarked against the overall average margin

---

## Project Structure

```
business-performance-dash/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .streamlit/
│   └── config.toml         # Theme configuration
├── data/
│   └── superstore.csv      # Source dataset (Superstore sales data)
├── utils/
│   ├── __init__.py
│   └── helpers.py          # Data loading, filtering, and formatting logic
├── tests/
│   ├── __init__.py
│   └── test_helpers.py     # Unit tests for helpers.py
└── venv/                   # Virtual environment (not committed)
```

---

## Setup

**Prerequisites:** Python 3.9 or later

**1. Clone or navigate to the project folder:**
```bash
cd business-performance-dash
```

**2. Create and activate the virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

**3. Install dependencies:**
```bash
pip install -r requirements.txt
```

---

## Running the Dashboard

```bash
source venv/bin/activate
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## Running the Tests

```bash
source venv/bin/activate
pytest tests/ -v
```

All 43 tests should pass in under 2 seconds. The test suite covers:

| Module | Tests |
|---|---|
| `load_data` | Row count, required columns, dtypes, data integrity |
| `apply_filters` | Single and combined filters, empty filters, no mutation of source data |
| `format_currency` | Millions, thousands, sub-thousand, zero, negative values |
| `format_delta` | Positive, negative, zero, None, decimal rounding |
| `kpi_delta` | Growth, decline, zero prior, identical values, both negative |
| `compute_kpi_deltas` | Multi-year split, single-year H1/H2 split, empty selection, disjoint sets |

---

## Dataset

**Source:** Superstore Sales dataset
**Location:** `data/superstore.csv`
**Encoding:** `latin1`
**Records:** 9,994 orders across 2014–2017

Key columns used: `Order Date`, `Category`, `Sub-Category`, `Region`, `Segment`, `Sales`, `Profit`, `Quantity`, `Discount`, `Product Name`, `State`

---

## Tech Stack

| Library | Purpose |
|---|---|
| [Streamlit](https://streamlit.io) | Dashboard framework and UI |
| [Pandas](https://pandas.pydata.org) | Data loading, filtering, and aggregation |
| [Plotly](https://plotly.com/python/) | All charts (Express and Graph Objects) |
| [Matplotlib](https://matplotlib.org) | Required by Pandas `background_gradient` for table styling |
| [NumPy](https://numpy.org) | Trendline computation (OLS without statsmodels) |
| [pytest](https://pytest.org) | Unit testing |

---

## Colour Palette

| Role | Hex |
|---|---|
| Background | `#F7F8FA` |
| Sidebar | `#4E7A5F` |
| Primary accent | `#2ECC71` |
| Navy (bars) | `#2E5B8A` |
| Ochre (trend) | `#C9882A` |
| Positive indicator | `#2ECC71` |
| Negative indicator | `#E74C3C` |
| Neutral (charts) | `#3498DB` |
