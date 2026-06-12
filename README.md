# Chinook analytics mart (portfolio)

End-to-end practice piece: download a real multi-table **SQLite** database, build an analytic **mart** in Python, and ship a small **Streamlit** app with defined KPIs.

## Why this dataset

The [Chinook](https://github.com/lerocha/chinook-database) sample models a digital media store: customers, invoices, invoice lines, tracks, artists, genres, and geography. It is **relational** (joins and grain matter), **small enough to run locally**, and **free to download** without Kaggle credentials.

## Metric definitions (what the dashboard shows)

| Metric | Definition |
|--------|------------|
| **Revenue** | Sum of `UnitPrice * Quantity` on invoice lines (matches store line revenue in this schema). |
| **Orders** | Distinct `InvoiceId` in the filtered period. |
| **Customers** | Distinct `CustomerId` with at least one invoice line in the filtered period. |
| **Avg order value (AOV)** | Revenue ÷ Orders for the same filters. |
| **Top artist / genre** | Revenue aggregated to `Artist` / `Genre` from the track on each line. |

## Reproduce

```powershell
cd "C:\Users\Kyle\Documents\Career_2026\Portfolio\chinook_analytics_mart"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\download_data.py
python scripts\build_mart.py
streamlit run streamlit_app.py
```

## Project layout

- `data/raw/` — downloaded SQLite file (gitignored).
- `data/mart/` — parquet extracts for fast loads in Streamlit (gitignored).
- `scripts/download_data.py` — fetch Chinook SQLite from the official GitHub source.
- `scripts/build_mart.py` — SQL → pandas → validated mart tables.
- `streamlit_app.py` — executive-style dashboard with filters.

## Static portfolio dashboard (no install)

Open in any browser (good for LinkedIn screenshots):

`portfolio_assets/executive_dashboard.html`

Regenerate:

```powershell
python scripts\generate_portfolio_assets.py
```

## Power BI (portfolio)

Export CSV for Power BI Desktop:

```powershell
python scripts\export_for_powerbi.py
```

Then import `powerbi_export/fact_invoice_line.csv` and build KPI cards + charts (revenue, orders, customers, AOV, trends by month/country/genre). See `docs/RDP_SESSION_POWER_BI.md` for a full walkthrough.

## Notes for interviews

- **Grain:** mart is at **invoice line** with customer country and invoice date for filtering.
- **Assumptions:** revenue is line-level; discounts are not modeled separately in Chinook (acceptable for a sample DB).
- **Stack:** Python + SQL strings + Parquet + Streamlit/Plotly + Power BI — close to many small/mid analytics teams.
