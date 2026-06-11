"""Export Chinook mart to CSV for Power BI Desktop import."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MART = ROOT / "data" / "mart" / "fact_invoice_line.parquet"
OUT_DIR = ROOT / "powerbi_export"


def main() -> None:
    if not MART.exists():
        raise SystemExit(f"Missing mart: {MART}\nRun: python scripts/build_mart.py")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(MART)

    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    df["year"] = df["invoice_date"].dt.year
    df["month"] = df["invoice_date"].dt.to_period("M").astype(str)

    out = OUT_DIR / "fact_invoice_line.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {len(df):,} rows to {out}")
    print("\nPower BI: Get Data > Text/CSV > select this file > Load.")


if __name__ == "__main__":
    main()
