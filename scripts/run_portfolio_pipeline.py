"""One command: download (if needed) → mart → CSV export → portfolio HTML."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
SCRIPTS = ROOT / "scripts"


def run(name: str) -> None:
    path = SCRIPTS / name
    print(f"\n=== {name} ===")
    subprocess.run([PY, str(path)], cwd=ROOT, check=True)


def main() -> None:
    db = ROOT / "data" / "raw" / "Chinook_Sqlite.sqlite"
    if not db.exists():
        run("download_data.py")
    run("build_mart.py")
    run("export_for_powerbi.py")
    run("generate_portfolio_assets.py")
    print("\nDone. Open portfolio_assets/executive_dashboard.html in a browser.")


if __name__ == "__main__":
    main()
