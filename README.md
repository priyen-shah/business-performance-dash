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
├── app.py                        # Main Streamlit application
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Container build instructions
├── .dockerignore                 # Files excluded from Docker image
├── .streamlit/
│   └── config.toml               # Streamlit theme configuration
├── .github/
│   └── workflows/
│       └── deploy.yml            # GitHub Actions CI/CD pipeline
├── data/
│   └── superstore.csv            # Source dataset
├── utils/
│   ├── __init__.py
│   └── helpers.py                # Data loading, filtering, and formatting logic
├── tests/
│   ├── __init__.py
│   └── test_helpers.py           # Unit tests for helpers.py
└── venv/                         # Virtual environment (not committed)
```

---

## Local Setup

**Prerequisites:** Python 3.9 or later

**1. Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/business-performance-dash.git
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

**4. Run the dashboard:**
```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## Running with Docker

**Build the image:**
```bash
docker build -t business_performance_dash .
```

**Run the container:**
```bash
docker run -d -p 8502:8502 --name business-performance-dash business_performance_dash
```

Open **http://localhost:8502** in your browser.

**Stop the container:**
```bash
docker stop business-performance-dash
docker rm business-performance-dash
```

---

## CI/CD — GitHub Actions

Every push to the `main` branch triggers an automated deployment pipeline defined in `.github/workflows/deploy.yml`.

**What the pipeline does:**
1. SSHs into the EC2 instance using stored credentials
2. Pulls the latest code from `main`
3. Rebuilds the Docker image
4. Stops and removes the existing container
5. Starts a fresh container on port `8502` with `--restart always`

**Required GitHub Secrets:**

Go to your repository → **Settings → Secrets and variables → Actions** and add:

| Secret Name | Description |
|---|---|
| `EC2_HOST` | Public IP address of your EC2 instance |
| `EC2_USER` | SSH username for the EC2 instance |
| `EC2_KEY` | Full contents of your `.pem` private key file (OpenSSH format) |

**Note on the SSH key:** GitHub Actions requires the key in OpenSSH format. If your key starts with `-----BEGIN RSA PRIVATE KEY-----`, convert it first:
```bash
cp your-key.pem /tmp/converted-key.pem
ssh-keygen -p -m OpenSSH -f /tmp/converted-key.pem -N ""
cat /tmp/converted-key.pem | pbcopy
```
Then paste the clipboard contents as the `EC2_KEY` secret value.

**One-time EC2 setup** (required before the first pipeline run):
```bash
ssh -i /path/to/your-key.pem USER@YOUR_EC2_HOST
cd ~
git clone https://github.com/YOUR_USERNAME/business-performance-dash.git
exit
```

The pipeline does `git pull`, not `git clone` — so the repo must exist on the server before the first run.

**EC2 Security Group:** Ensure inbound TCP traffic is allowed on the port the container runs on (Custom TCP rule, Source `0.0.0.0/0`).

---

## Running the Tests

```bash
source venv/bin/activate
pytest tests/ -v
```

All 43 tests pass in under 2 seconds. The test suite covers:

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
| Ochre (trend line) | `#C9882A` |
| Positive indicator | `#2ECC71` |
| Negative indicator | `#E74C3C` |
| Neutral (charts) | `#3498DB` |

---

## License

Copyright (c) 2026 Stratiq. All rights reserved.
This software is proprietary and confidential. Unauthorised copying, distribution, or modification is strictly prohibited.
