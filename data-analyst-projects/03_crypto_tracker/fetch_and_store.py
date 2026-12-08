"""
Project 3 - Crypto Price Tracker
=================================
Pull the top cryptocurrencies from the free
[CoinGecko API](https://www.coingecko.com/en/api) and store a *snapshot* in
SQLite. Because each run is timestamped, you can come back later, fetch again,
and compare prices over time.

Usage:
    python fetch_and_store.py            # top 50 coins right now
    python fetch_and_store.py --top 20   # fewer coins
    python fetch_and_store.py --sample   # offline demo with sample data
"""

import argparse
import json
import sqlite3
from datetime import datetime
from pathlib import Path

try:
    import requests
    _HAS_REQUESTS = True
except ImportError:
    import urllib.request
    _HAS_REQUESTS = False

DB = Path(__file__).resolve().parent / "data.db"
API_URL = "https://api.coingecko.com/api/v3/coins/markets"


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


def fetch_market(top):
    return fetch_json(
        API_URL,
        params={
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": top,
            "page": 1,
            "price_change_percentage": "24h",
        },
    )


def store(conn, coins):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS crypto_snapshots (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            fetched_at  TEXT,
            coin_id     TEXT,
            symbol      TEXT,
            name        TEXT,
            current_price REAL,
            market_cap  REAL,
            total_volume REAL,
            change_24h  REAL,
            high_24h    REAL,
            low_24h     REAL
        )
        """
    )
    fetched_at = datetime.now().isoformat(timespec="seconds")
    rows = [
        (
            fetched_at,
            c["id"],
            c["symbol"],
            c["name"],
            c.get("current_price") or 0.0,
            c.get("market_cap") or 0.0,
            c.get("total_volume") or 0.0,
            c.get("price_change_percentage_24h") or 0.0,
            c.get("high_24h") or 0.0,
            c.get("low_24h") or 0.0,
        )
        for c in coins
    ]
    conn.executemany(
        """
        INSERT INTO crypto_snapshots
            (fetched_at, coin_id, symbol, name, current_price, market_cap,
             total_volume, change_24h, high_24h, low_24h)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description="Fetch crypto into SQLite.")
    parser.add_argument("--top", type=int, default=50, help="How many coins to fetch.")
    parser.add_argument("--sample", action="store_true", help="Use bundled sample data.")
    args = parser.parse_args()

    if args.sample:
        coins = load_sample()
        print("[sample] Using bundled crypto data")
    else:
        print(f"Fetching top {args.top} coins from CoinGecko...")
        coins = fetch_market(args.top)

    conn = connect()
    try:
        n = store(conn, coins)
        print(f"Stored {n} coins (snapshot) in {DB}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
