"""
Project 1 - Weather Trends (Analysis)
=====================================
Read the weather we stored in SQLite and answer questions with SQL:

  * What were the average high and low temperatures?
  * Hottest and coldest day on record?
  * How many rainy days, and total rainfall?
  * A simple day-by-day temperature chart (text bars).

Usage:
    python analyze.py                 # analyzes the most recent city stored
    python analyze.py --city London   # pick a specific city
"""

import argparse
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "data.db"


def connect(db_path=DB):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def ascii_bar(value, max_value, width=30):
    """Return a simple text bar, e.g. '██████░░░░ 42%'."""
    if max_value <= 0:
        return " " * width
    filled = max(0, min(width, int(round(value / max_value * width))))
    return "█" * filled + "░" * (width - filled) + f" {int(round(value / max_value * 100))}%"


def print_table(headers, rows, limit=None):
    """Pretty-print rows as an aligned text table."""
    if limit is not None:
        rows = rows[:limit]
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    line = "+".join("-" * (w + 2) for w in widths)
    fmt = lambda cells: "|".join(f" {str(c).ljust(w)} " for c, w in zip(cells, widths))
    print(line)
    print(fmt(headers))
    print(line)
    for row in rows:
        print(fmt(row))
    print(line)


def main():
    parser = argparse.ArgumentParser(description="Analyze stored weather.")
    parser.add_argument("--city", default=None, help="City to analyze.")
    args = parser.parse_args()

    conn = connect()
    try:
        cities = [r["city"] for r in conn.execute("SELECT DISTINCT city FROM weather")]
        if not cities:
            raise SystemExit("No data yet. Run `python fetch_and_store.py` first.")
        city = args.city or cities[-1]
        if city not in cities:
            raise SystemExit(f"No data for '{city}'. Available: {cities}")

        print(f"\n=== Weather summary for {city} ===\n")

        row = conn.execute(
            """
            SELECT
                COUNT(*)                       AS days,
                ROUND(AVG(temp_max), 1)        AS avg_high,
                ROUND(AVG(temp_min), 1)        AS avg_low,
                ROUND(AVG((temp_max+temp_min)/2.0), 1) AS avg_mean,
                ROUND(SUM(precipitation), 1)   AS total_rain,
                SUM(CASE WHEN precipitation > 0 THEN 1 ELSE 0 END) AS rainy_days
            FROM weather WHERE city = ?
            """,
            (city,),
        ).fetchone()

        print_table(
            ["Metric", "Value"],
            [
                ["Days recorded", row["days"]],
                ["Average high (°C)", row["avg_high"]],
                ["Average low (°C)", row["avg_low"]],
                ["Average mean (°C)", row["avg_mean"]],
                ["Total rainfall (mm)", row["total_rain"]],
                ["Rainy days", row["rainy_days"]],
            ],
        )

        hottest = conn.execute(
            "SELECT date, temp_max FROM weather WHERE city=? ORDER BY temp_max DESC LIMIT 1",
            (city,),
        ).fetchone()
        coldest = conn.execute(
            "SELECT date, temp_min FROM weather WHERE city=? ORDER BY temp_min ASC LIMIT 1",
            (city,),
        ).fetchone()
        print(f"\nHottest day: {hottest['date']} at {hottest['temp_max']}°C")
        print(f"Coldest day: {coldest['date']} at {coldest['temp_min']}°C")

        print("\nDaily high temperatures:")
        rows = conn.execute(
            "SELECT date, temp_max FROM weather WHERE city=? ORDER BY date", (city,)
        ).fetchall()
        max_t = max(r["temp_max"] for r in rows)
        for r in rows:
            print(f"  {r['date']}  {ascii_bar(r['temp_max'], max_t, 20)}  {r['temp_max']}°C")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
