"""
Project 2 - Country Explorer
=============================
Download country facts (population, area, region) from the free
[REST Countries API](https://restcountries.com) and store them in SQLite.
`analyze.py` then ranks countries and computes population density per region.

Usage:
    python fetch_and_store.py          # fetch every country
    python fetch_and_store.py --sample # offline demo with sample data
"""

import argparse
import json
import sqlite3
from pathlib import Path

try:
    import requests
    _HAS_REQUESTS = True
except ImportError:
    import urllib.request
    _HAS_REQUESTS = False

DB = Path(__file__).resolve().parent / "data.db"
API_URL = "https://restcountries.com/v3.1/all"
FIELDS = "name,capital,region,subregion,population,area,cca3"


def fetch_json(url, params=None, timeout=20):
    """Fetch a JSON document from a URL (uses requests if present)."""
    if params:
        from urllib.parse import urlencode
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}{urlencode(params)}"
    if _HAS_REQUESTS:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    req = urllib.request.Request(url, headers={"User-Agent": "beginner-da/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def connect(db_path=DB):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def load_sample(filename="sample_data.json"):
    path = Path(__file__).resolve().parent / filename
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def transform(raw):
    """Flatten the API's nested JSON into rows we can insert."""
    rows = []
    for c in raw:
        rows.append(
            (
                c.get("cca3"),
                c.get("name", {}).get("common"),
                (c.get("capital") or [""])[0],
                c.get("region"),
                c.get("subregion"),
                c.get("population") or 0,
                c.get("area") or 0.0,
            )
        )
    return rows


def store(conn, rows):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS countries (
            code      TEXT PRIMARY KEY,
            name      TEXT,
            capital   TEXT,
            region    TEXT,
            subregion TEXT,
            population INTEGER,
            area      REAL
        )
        """
    )
    conn.executemany(
        """
        INSERT INTO countries (code, name, capital, region, subregion, population, area)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(code) DO UPDATE SET
            name=excluded.name, capital=excluded.capital,
            region=excluded.region, subregion=excluded.subregion,
            population=excluded.population, area=excluded.area
        """,
        rows,
    )
    conn.commit()
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description="Fetch countries into SQLite.")
    parser.add_argument("--sample", action="store_true", help="Use bundled sample data.")
    args = parser.parse_args()

    if args.sample:
        raw = load_sample()
        print("[sample] Using bundled country data")
    else:
        print("Downloading countries from REST Countries...")
        raw = fetch_json(API_URL, params={"fields": FIELDS})

    conn = connect()
    try:
        n = store(conn, transform(raw))
        print(f"Stored {n} countries in {DB}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
