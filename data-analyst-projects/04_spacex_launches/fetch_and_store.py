"""
Project 4 - SpaceX Launch Log
=============================
Download SpaceX launch history and rocket details from the free
[SpaceX API](https://github.com/r-spacex/SpaceX-API) and store them in two
SQLite tables. `analyze.py` JOINs them to answer questions like "which rocket
has flown the most?" and "what is the overall success rate?".

Usage:
    python fetch_and_store.py          # fetch all launches + rockets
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
LAUNCHES_URL = "https://api.spacexdata.com/v4/launches"
ROCKETS_URL = "https://api.spacexdata.com/v4/rockets"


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


def store(conn, launches, rockets):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS launches (
            id         TEXT PRIMARY KEY,
            name       TEXT,
            date_utc   TEXT,
            year       INTEGER,
            success    INTEGER,   -- 1 success, 0 failure, NULL unknown
            rocket_id  TEXT,
            launchpad_id TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS rockets (
            id     TEXT PRIMARY KEY,
            name   TEXT,
            type   TEXT,
            active INTEGER
        )
        """
    )

    rocket_rows = [
        (r["id"], r["name"], r.get("type"), 1 if r.get("active") else 0)
        for r in rockets
    ]
    conn.executemany(
        """
        INSERT INTO rockets (id, name, type, active)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET name=excluded.name,
            type=excluded.type, active=excluded.active
        """,
        rocket_rows,
    )

    launch_rows = []
    for l in launches:
        year = int(l["date_utc"][:4]) if l.get("date_utc") else None
        success = l.get("success")
        launch_rows.append(
            (
                l["id"],
                l.get("name"),
                l.get("date_utc"),
                year,
                (1 if success else 0) if success is not None else None,
                l.get("rocket"),
                l.get("launchpad"),
            )
        )
    conn.executemany(
        """
        INSERT INTO launches (id, name, date_utc, year, success, rocket_id, launchpad_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET name=excluded.name,
            date_utc=excluded.date_utc, year=excluded.year,
            success=excluded.success, rocket_id=excluded.rocket_id,
            launchpad_id=excluded.launchpad_id
        """,
        launch_rows,
    )
    conn.commit()
    return len(launch_rows), len(rocket_rows)


def main():
    parser = argparse.ArgumentParser(description="Fetch SpaceX into SQLite.")
    parser.add_argument("--sample", action="store_true", help="Use bundled sample data.")
    args = parser.parse_args()

    if args.sample:
        sample = load_sample()
        launches, rockets = sample["launches"], sample["rockets"]
        print("[sample] Using bundled SpaceX data")
    else:
        print("Downloading launches and rockets from SpaceX API...")
        launches = fetch_json(LAUNCHES_URL)
        rockets = fetch_json(ROCKETS_URL)

    conn = connect()
    try:
        n_l, n_r = store(conn, launches, rockets)
        print(f"Stored {n_l} launches and {n_r} rockets in {DB}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
