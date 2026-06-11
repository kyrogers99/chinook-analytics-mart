# RDP session: Chinook → Power BI + GitHub (2–3 hours, can split across shifts)

Do this on your **home PC** via Remote Desktop while at work. Cursor stays open; we build together.

## Why this project

- **Turn5, Sarnova, Seneca** listings asked for **Power BI** — you only show Streamlit today.
- Same Chinook data you already built — no new domain, no employer data.
- End result: **screenshots + .pbix file + GitHub link** for LinkedIn and applications.

---

## Part 1 — Export data (10 min)

```powershell
cd "C:\Users\Kyle\Documents\Career_2026\Portfolio\chinook_analytics_mart"
.\.venv\Scripts\Activate.ps1
python scripts\export_for_powerbi.py
```

CSV lands in `powerbi_export\fact_invoice_line.csv`.

---

## Part 2 — Power BI report (60–90 min with Cursor)

1. Open **Power BI Desktop** (install free from microsoft.com if needed).
2. **Get data → Text/CSV** → `powerbi_export\fact_invoice_line.csv` → **Load**.
3. In **Report** view, build:

| Visual | Field setup |
|--------|-------------|
| **Card — Revenue** | Sum of `line_revenue` |
| **Card — Orders** | Distinct count of `invoice_id` |
| **Card — Customers** | Distinct count of `customer_id` |
| **Card — AOV** | Revenue measure ÷ Orders measure (or use quick measure) |
| **Line chart** | Axis: `month`, Values: Sum `line_revenue` |
| **Bar chart** | Axis: `genre_name`, Values: Sum `line_revenue`, Top 10 |
| **Map or bar** | Axis: `country`, Values: Sum `line_revenue` |
| **Slicers** | `country`, `year` |

4. Name the report tab **Executive Overview**.
5. **File → Save as** → `Chinook_Executive_Dashboard.pbix` in the project folder.
6. **File → Export → Export to file → PNG** (or screenshot) for README/LinkedIn.

Stuck on DAX? Paste the error in Cursor — we fix it live.

---

## Part 3 — GitHub (45 min)

```powershell
cd "C:\Users\Kyle\Documents\Career_2026\Portfolio\chinook_analytics_mart"
git init
git add README.md requirements.txt scripts streamlit_app.py .gitignore docs
git commit -m "Add Chinook analytics mart portfolio project"
```

1. Create repo on github.com: `chinook-analytics-mart` (public).
2. `git remote add origin ...` → `git push -u origin main`
3. Add to README: link to repo + Power BI screenshot.

Do **not** commit `data/raw`, parquet, or CSV (already gitignored).

---

## Part 4 — LinkedIn (15 min)

- Add **Featured** → link to GitHub repo.
- Post or update headline: *Reporting & BI Analyst | Dashboards | SQL | Power BI | Python*

---

## Done when you have

- [ ] `Chinook_Executive_Dashboard.pbix`
- [ ] 1–2 PNG screenshots
- [ ] Public GitHub repo with README
- [ ] LinkedIn Featured updated

That’s a full portfolio upgrade in one RDP session.
