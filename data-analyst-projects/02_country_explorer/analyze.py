"""
Project 2 - Country Explorer (Analysis)
========================================
Explore the countries we stored in SQLite:

  * 10 most populous countries
  * 10 largest by area
  * average population density per region
  * how many countries live in each region

Usage:
    python analyze.py
"""

import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "data.db"


def connect(db_path=DB):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def ascii_bar(value, max_value, width=30):
    if max_value <= 0:
        return " " * width
    filled = max(0, min(width, int(round(value / max_value * width))))
    return "█" * filled + "░" * (width - filled) + f" {int(round(value / max_value * 100))}%"


def print_table(headers, rows, limit=None):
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


def fmt_int(n):
    return f"{int(n):,}"


def main():
    conn = connect()
    try:
        if not conn.execute("SELECT 1 FROM countries LIMIT 1").fetchone():
            raise SystemExit("No data yet. Run `python fetch_and_store.py` first.")

        print("\n=== Country Explorer ===\n")

        print("Top 10 most populous countries:")
        rows = conn.execute(
            "SELECT name, population FROM countries ORDER BY population DESC LIMIT 10"
        ).fetchall()
        max_pop = rows[0]["population"]
        print_table(["Country", "Population"], [[r["name"], fmt_int(r["population"])] for r in rows])
        print("\n  Population share (vs #1):")
        for r in rows:
            print(f"  {r['name']:<18} {ascii_bar(r['population'], max_pop, 25)}")

        print("\nTop 10 largest countries by area (km²):")
        rows = conn.execute(
            "SELECT name, area FROM countries WHERE area > 0 ORDER BY area DESC LIMIT 10"
        ).fetchall()
        print_table(["Country", "Area (km²)"], [[r["name"], fmt_int(r["area"])] for r in rows])

        print("\nAverage population density per region (people/km²):")
        rows = conn.execute(
            """
            SELECT region,
                   COUNT(*)                    AS countries,
                   ROUND(AVG(population*1.0/area), 1) AS avg_density
            FROM countries WHERE area > 0
            GROUP BY region ORDER BY avg_density DESC
            """
        ).fetchall()
        max_d = max(r["avg_density"] for r in rows)
        for r in rows:
            print(f"  {r['region']:<12} countries={r['countries']:<4} "
                  f"{ascii_bar(r['avg_density'], max_d, 20)} {r['avg_density']}")

        print("\nHow many countries per region:")
        rows = conn.execute(
            "SELECT region, COUNT(*) AS n FROM countries GROUP BY region ORDER BY n DESC"
        ).fetchall()
        max_n = rows[0]["n"]
        for r in rows:
            print(f"  {r['region']:<12} {ascii_bar(r['n'], max_n, 20)} {r['n']}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
