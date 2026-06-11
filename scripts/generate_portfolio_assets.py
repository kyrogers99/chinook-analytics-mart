"""Generate static portfolio assets (HTML + chart PNGs) — no GUI required."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

ROOT = Path(__file__).resolve().parents[1]
MART = ROOT / "data" / "mart" / "fact_invoice_line.parquet"
OUT = ROOT / "portfolio_assets"
OUT.mkdir(parents=True, exist_ok=True)


def load() -> pd.DataFrame:
    if not MART.exists():
        raise SystemExit(f"Missing {MART}. Run: python scripts/build_mart.py")
    df = pd.read_parquet(MART)
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    return df


def kpis(df: pd.DataFrame) -> dict:
    rev = float(df["line_revenue"].sum())
    orders = int(df["invoice_id"].nunique())
    customers = int(df["customer_id"].nunique())
    aov = rev / orders if orders else 0.0
    return {
        "revenue": rev,
        "orders": orders,
        "customers": customers,
        "aov": aov,
        "rows": len(df),
        "date_min": str(df["invoice_date"].min().date()),
        "date_max": str(df["invoice_date"].max().date()),
    }


def figures(df: pd.DataFrame) -> dict[str, go.Figure]:
    by_country = (
        df.groupby("country", as_index=False)["line_revenue"]
        .sum()
        .sort_values("line_revenue", ascending=False)
        .head(12)
    )
    fig_country = px.bar(
        by_country,
        x="country",
        y="line_revenue",
        title="Revenue by country (top 12)",
        color_discrete_sequence=["#2563eb"],
    )
    fig_country.update_layout(margin=dict(l=40, r=20, t=50, b=80), height=400)

    df = df.copy()
    df["_month"] = df["invoice_date"].dt.to_period("M").dt.to_timestamp()
    by_month = df.groupby("_month", as_index=False)["line_revenue"].sum()
    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=by_month["_month"],
            y=by_month["line_revenue"],
            mode="lines+markers",
            line=dict(color="#2563eb", width=2.5),
            name="Revenue",
        )
    )
    fig_trend.update_layout(
        title="Revenue over time (monthly)",
        margin=dict(l=40, r=20, t=50, b=40),
        height=400,
    )

    by_genre = (
        df.groupby("genre_name", as_index=False)["line_revenue"]
        .sum()
        .sort_values("line_revenue", ascending=False)
        .head(10)
    )
    fig_genre = px.bar(
        by_genre,
        x="line_revenue",
        y="genre_name",
        orientation="h",
        title="Top genres by revenue",
        color_discrete_sequence=["#2563eb"],
    )
    fig_genre.update_layout(margin=dict(l=120, r=20, t=50, b=40), height=400)

    return {"country": fig_country, "trend": fig_trend, "genre": fig_genre}


def write_html(metrics: dict, figs: dict[str, go.Figure]) -> Path:
    cards = f"""
    <div class="kpis">
      <div class="kpi"><div class="label">Revenue</div><div class="value">${metrics['revenue']:,.2f}</div></div>
      <div class="kpi"><div class="label">Orders</div><div class="value">{metrics['orders']:,}</div></div>
      <div class="kpi"><div class="label">Customers</div><div class="value">{metrics['customers']:,}</div></div>
      <div class="kpi"><div class="label">Avg order value</div><div class="value">${metrics['aov']:,.2f}</div></div>
    </div>
    """
    charts_html = "\n".join(
        pio.to_html(fig, full_html=False, include_plotlyjs=False) for fig in figs.values()
    )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Chinook Executive Dashboard — Kyle Rogers Portfolio</title>
  <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
  <style>
    body {{ font-family: system-ui, Segoe UI, sans-serif; margin: 0; background: #f8fafc; color: #0f172a; }}
    .wrap {{ max-width: 1100px; margin: 0 auto; padding: 24px 20px 48px; }}
    h1 {{ font-size: 1.5rem; margin: 0 0 4px; }}
    .sub {{ color: #64748b; margin-bottom: 20px; font-size: 0.95rem; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 24px; }}
    .kpi {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 16px; }}
    .label {{ font-size: 0.8rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em; }}
    .value {{ font-size: 1.35rem; font-weight: 700; margin-top: 6px; }}
    .chart {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 8px; margin-bottom: 16px; }}
    footer {{ color: #94a3b8; font-size: 0.85rem; margin-top: 24px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Music retail revenue — executive dashboard</h1>
    <p class="sub">Portfolio sample · SQL → Python mart → KPI reporting · Chinook public dataset · {metrics['date_min']} to {metrics['date_max']}</p>
    {cards}
    <div class="chart">{pio.to_html(figs['trend'], full_html=False, include_plotlyjs=False)}</div>
    <div class="chart">{pio.to_html(figs['country'], full_html=False, include_plotlyjs=False)}</div>
    <div class="chart">{pio.to_html(figs['genre'], full_html=False, include_plotlyjs=False)}</div>
    <footer>Kyle Rogers · Reporting &amp; BI portfolio piece · {metrics['rows']:,} invoice lines in mart</footer>
  </div>
</body>
</html>
"""
    path = OUT / "executive_dashboard.html"
    path.write_text(html, encoding="utf-8")
    return path


def write_pngs(figs: dict[str, go.Figure]) -> list[str]:
    saved: list[str] = []
    for name, fig in figs.items():
        out = OUT / f"chart_{name}.png"
        try:
            fig.write_image(str(out), width=1000, height=450, scale=2)
            saved.append(str(out.name))
        except Exception:
            pass
    return saved


def main() -> None:
    df = load()
    metrics = kpis(df)
    figs = figures(df)

    html_path = write_html(metrics, figs)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    pngs = write_pngs(figs)
    lines = [
        f"Wrote {html_path}",
        f"Wrote {OUT / 'metrics.json'}",
    ]
    if pngs:
        lines.append("PNG charts: " + ", ".join(pngs))
    else:
        lines.append("PNG charts skipped (install kaleido: pip install kaleido)")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
