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
        labels={"country": "Country", "line_revenue": "Revenue"},
    )
    fig_country.update_traces(
        hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>",
    )
    fig_country.update_layout(
        margin=dict(l=40, r=16, t=44, b=72),
        height=280,
        xaxis_title="",
        yaxis_title="Revenue ($)",
        hoverlabel=dict(bgcolor="white", font_size=13),
    )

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
            hovertemplate="<b>%{x|%b %Y}</b><br>Revenue: $%{y:,.2f}<extra></extra>",
        )
    )
    fig_trend.update_layout(
        title="Revenue over time (monthly)",
        margin=dict(l=40, r=16, t=44, b=36),
        height=260,
        xaxis_title="",
        yaxis_title="Revenue ($)",
        hoverlabel=dict(bgcolor="white", font_size=13),
        hovermode="x unified",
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
        labels={"genre_name": "Genre", "line_revenue": "Revenue"},
    )
    fig_genre.update_traces(
        hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.2f}<extra></extra>",
    )
    fig_genre.update_layout(
        margin=dict(l=100, r=16, t=44, b=36),
        height=280,
        xaxis_title="Revenue ($)",
        yaxis_title="",
        hoverlabel=dict(bgcolor="white", font_size=13),
    )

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
    .wrap {{ max-width: 1200px; margin: 0 auto; padding: 16px 16px 20px; }}
    h1 {{ font-size: 1.25rem; margin: 0 0 2px; }}
    .sub {{ color: #64748b; margin-bottom: 12px; font-size: 0.85rem; }}
    .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 12px; }}
    .kpi {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 14px; }}
    .label {{ font-size: 0.72rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em; }}
    .value {{ font-size: 1.15rem; font-weight: 700; margin-top: 4px; }}
    .chart {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 4px; overflow: hidden; }}
    .chart .plotly-graph-div {{ height: 100% !important; }}
    .chart-wide {{ margin-bottom: 10px; }}
    .chart-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 10px; }}
    footer {{ color: #94a3b8; font-size: 0.78rem; margin-top: 8px; }}
    @media (max-width: 900px) {{
      .kpis {{ grid-template-columns: repeat(2, 1fr); }}
      .chart-row {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Music retail revenue — executive dashboard</h1>
    <p class="sub">Portfolio sample · SQL → Python mart → KPI reporting · Chinook public dataset · {metrics['date_min']} to {metrics['date_max']}</p>
    {cards}
    <div class="chart chart-wide">{pio.to_html(figs['trend'], full_html=False, include_plotlyjs=False)}</div>
    <div class="chart-row">
      <div class="chart">{pio.to_html(figs['country'], full_html=False, include_plotlyjs=False)}</div>
      <div class="chart">{pio.to_html(figs['genre'], full_html=False, include_plotlyjs=False)}</div>
    </div>
    <footer>Kyle Rogers · Reporting &amp; BI portfolio piece · {metrics['rows']:,} invoice lines in mart</footer>
  </div>
</body>
</html>
"""
    path = OUT / "executive_dashboard.html"
    path.write_text(html, encoding="utf-8")
    return path


def write_linkedin_png(metrics: dict, figs: dict[str, go.Figure]) -> str | None:
    """Single tall PNG for LinkedIn — no browser screenshot needed."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None

    paths: list[Path] = []
    for name in ("trend", "country", "genre"):
        tmp = OUT / f"_tmp_{name}.png"
        try:
            figs[name].write_image(str(tmp), width=1100, height=300, scale=2)
            paths.append(tmp)
        except Exception:
            for p in paths:
                p.unlink(missing_ok=True)
            return None

    w = 2200
    header_h = 200
    chart_h = 600
    total_h = header_h + chart_h * 3 + 80
    canvas = Image.new("RGB", (w, total_h), "#f8fafc")
    draw = ImageDraw.Draw(canvas)
    try:
        title_f = ImageFont.truetype("segoeui.ttf", 52)
        sub_f = ImageFont.truetype("segoeui.ttf", 28)
        kpi_l = ImageFont.truetype("segoeui.ttf", 24)
        kpi_v = ImageFont.truetype("segoeb.ttf", 40)
    except OSError:
        title_f = sub_f = kpi_l = kpi_v = ImageFont.load_default()

    draw.text((60, 36), "Music retail revenue — executive dashboard", fill="#0f172a", font=title_f)
    draw.text(
        (60, 100),
        f"Portfolio sample · Chinook dataset · {metrics['date_min']} to {metrics['date_max']}",
        fill="#64748b",
        font=sub_f,
    )
    kpi_items = [
        ("Revenue", f"${metrics['revenue']:,.2f}"),
        ("Orders", f"{metrics['orders']:,}"),
        ("Customers", f"{metrics['customers']:,}"),
        ("AOV", f"${metrics['aov']:,.2f}"),
    ]
    x0 = 60
    for label, val in kpi_items:
        draw.rounded_rectangle((x0, 140, x0 + 480, header_h - 10), radius=12, fill="#ffffff", outline="#e2e8f0")
        draw.text((x0 + 20, 152), label.upper(), fill="#64748b", font=kpi_l)
        draw.text((x0 + 20, 182), val, fill="#0f172a", font=kpi_v)
        x0 += 520

    y = header_h + 20
    for p in paths:
        img = Image.open(p).convert("RGB")
        img = img.resize((w - 120, chart_h), Image.Resampling.LANCZOS)
        canvas.paste(img, (60, y))
        y += chart_h + 20
        p.unlink(missing_ok=True)

    out = OUT / "linkedin_dashboard.png"
    canvas.save(out, "PNG", optimize=True)
    return out.name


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
    linkedin = write_linkedin_png(metrics, figs)
    lines = [
        f"Wrote {html_path}",
        f"Wrote {OUT / 'metrics.json'}",
    ]
    if linkedin:
        lines.append(f"LinkedIn screenshot: {linkedin}")
    if pngs:
        lines.append("PNG charts: " + ", ".join(pngs))
    else:
        lines.append("PNG charts skipped (install kaleido: pip install kaleido)")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
