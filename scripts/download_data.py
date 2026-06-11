"""Download Chinook SQLite (public sample DB) into data/raw/."""

from __future__ import annotations

import urllib.request
from pathlib import Path

CHINOOK_SQLITE_URL = (
    "https://raw.githubusercontent.com/lerocha/chinook-database/"
    "master/ChinookDatabase/DataSources/Chinook_Sqlite.sqlite"
)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out = root / "data" / "raw" / "Chinook_Sqlite.sqlite"
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading Chinook SQLite to:\n  {out}")
    urllib.request.urlretrieve(CHINOOK_SQLITE_URL, out)
    print("Done.")


if __name__ == "__main__":
    main()
