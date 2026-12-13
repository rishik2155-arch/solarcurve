"""Download the Our World in Data series used by solarcurve.

Run from the repo root:

    python scripts/download_data.py

Each chart is saved as data/raw/<chart>.csv with its metadata in
data/raw/<chart>.meta.json. The metadata file also records the download date,
because OWID revises and re-deflates these series every year.
Files already on disk are kept unless --force is given.
"""

import argparse
import datetime
import json
from pathlib import Path

import requests

BASE_URL = "https://ourworldindata.org/grapher"
QUERY = "?v=1&csvType=full&useColumnShortNames=false"
HEADERS = {"User-Agent": "solarcurve/0.1 (research project)"}

CHARTS = [
    "solar-pv-prices",
    "installed-solar-pv-capacity",
    "price-of-lithium-ion-battery-cells",
    "battery-price-vs-cumulative-production",
]

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def download_chart(chart, force=False):
    csv_path = RAW_DIR / f"{chart}.csv"
    meta_path = RAW_DIR / f"{chart}.meta.json"
    if csv_path.exists() and not force:
        print(f"cached   {csv_path.name}")
        return

    csv_url = f"{BASE_URL}/{chart}.csv{QUERY}"
    meta_url = f"{BASE_URL}/{chart}.metadata.json{QUERY}"

    response = requests.get(csv_url, headers=HEADERS, timeout=60)
    response.raise_for_status()
    csv_path.write_text(response.text)

    response = requests.get(meta_url, headers=HEADERS, timeout=60)
    response.raise_for_status()
    meta = {
        "chart": chart,
        "csv_url": csv_url,
        "downloaded": datetime.date.today().isoformat(),
        "license": "CC BY 4.0, Our World in Data",
        "owid_metadata": response.json(),
    }
    meta_path.write_text(json.dumps(meta, indent=2))
    print(f"saved    {csv_path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="download again even if cached")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for chart in CHARTS:
        download_chart(chart, force=args.force)


if __name__ == "__main__":
    main()
