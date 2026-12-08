"""
Project 1 - Weather Trends
==========================
Fetch daily weather (high, low, rainfall) for a city from the free Open-Meteo
API (no API key needed) and store it in SQLite. Run `analyze.py` afterwards to
explore the data with SQL.

Usage:
    python fetch_and_store.py                 # fetch London's last 30 days
    python fetch_and_store.py --city "Paris"  # any city Open-Meteo knows
    python fetch_and_store.py --sample        # offline demo with sample data
"""

import argparse
import json
import sqlite3
from pathlib import Path

try:
    import requests
    _HAS_REQUESTS = True
except ImportError:  # fall back to the standard library
    import urllib.request
    _HAS_REQUESTS = False

DB = Path(__file__).resolve().parent / "data.db"
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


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
    """Open a SQLite connection that lets you read rows by column name."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def load_sample(filename="sample_data.json"):
    """Load the bundled sample JSON used for the offline --sample demo."""
    path = Path(__file__).resolve().parent / filename
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def geocode_city(city):
    """Turn a city name into latitude/longitude using Open-Meteo geocoding."""
    data = fetch_json(GEOCODE_URL, params={"name": city, "count": 1})
    results = data.get("results")
    if not results:
        raise SystemExit(f"Could not find coordinates for '{city}'.")
    return results[0]


def fetch_forecast(lat, lon, days):
    """Fetch daily temperature and precipitation for the past `days` days."""
    return fetch_json(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "past_days": days,
            "timezone": "auto",
        },
    )


def store_weather(conn, city, daily):
    """Insert daily weather rows (re-run safely thanks to ON CONFLICT)."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY,
            city TEXT,
            date TEXT,
            temp_max REAL,
            temp_min REAL,
            precipitation REAL,
            UNIQUE(city, date)
        )
        """
    )
    dates = daily["time"]
    for i, date in enumerate(dates):
        conn.execute(
            """
            INSERT INTO weather (city, date, temp_max, temp_min, precipitation)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(city, date) DO UPDATE SET
                temp_max=excluded.temp_max,
                temp_min=excluded.temp_min,
                precipitation=excluded.precipitation
            """,
            (
                city,
                date,
                daily["temperature_2m_max"][i],
                daily["temperature_2m_min"][i],
                daily["precipitation_sum"][i],
            ),
        )
    conn.commit()
    return len(dates)


def main():
    parser = argparse.ArgumentParser(description="Fetch weather into SQLite.")
    parser.add_argument("--city", default="London", help="City to look up.")
    parser.add_argument("--days", type=int, default=30, help="Days of history.")
    parser.add_argument("--sample", action="store_true", help="Use bundled sample data.")
    args = parser.parse_args()

    if args.sample:
        sample = load_sample()
        city = sample["geocoding"]["results"][0]["name"]
        daily = sample["forecast"]["daily"]
        print(f"[sample] Using bundled data for {city}")
    else:
        place = geocode_city(args.city)
        city = place["name"]
        print(f"Found {city} at {place['latitude']}, {place['longitude']}")
        daily = fetch_forecast(place["latitude"], place["longitude"], args.days)["daily"]

    conn = connect()
    try:
        n = store_weather(conn, city, daily)
        print(f"Stored {n} day(s) of weather for {city} in {DB}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
