"""Build analytic mart (Parquet) from Chinook SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

MART_QUERY = """
SELECT
  il.InvoiceLineId AS invoice_line_id,
  i.InvoiceId AS invoice_id,
  i.InvoiceDate AS invoice_date,
  c.CustomerId AS customer_id,
  c.Country AS country,
  il.UnitPrice * il.Quantity AS line_revenue,
  il.Quantity AS quantity,
  ar.Name AS artist_name,
  g.Name AS genre_name
FROM InvoiceLine il
JOIN Invoice i ON il.InvoiceId = i.InvoiceId
JOIN Customer c ON i.CustomerId = c.CustomerId
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist ar ON al.ArtistId = ar.ArtistId
JOIN Genre g ON t.GenreId = g.GenreId
"""


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    db = root / "data" / "raw" / "Chinook_Sqlite.sqlite"
    if not db.exists():
        raise SystemExit(f"Missing database: {db}\nRun: python scripts/download_data.py")

    mart_dir = root / "data" / "mart"
    mart_dir.mkdir(parents=True, exist_ok=True)

    con = sqlite3.connect(db)
    try:
        df = pd.read_sql_query(MART_QUERY, con)
    finally:
        con.close()

    df["invoice_date"] = pd.to_datetime(df["invoice_date"], utc=False)

    if df["line_revenue"].isna().any():
        raise SystemExit("Validation failed: null line_revenue")
    if (df["line_revenue"] < 0).any():
        raise SystemExit("Validation failed: negative line_revenue")

    out = mart_dir / "fact_invoice_line.parquet"
    df.to_parquet(out, index=False)
    print(f"Wrote {len(df):,} rows to {out}")


if __name__ == "__main__":
    main()
