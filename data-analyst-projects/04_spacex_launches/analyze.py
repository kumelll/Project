"""
Project 4 - SpaceX Launch Log (Analysis)
=========================================
Explore launches joined with rocket names:

  * total launches and overall success rate
  * launches per year
  * which rocket has flown the most (JOIN + GROUP BY)
  * success rate by rocket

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


def main():
    conn = connect()
    try:
        if not conn.execute("SELECT 1 FROM launches LIMIT 1").fetchone():
            raise SystemExit("No data yet. Run `python fetch_and_store.py` first.")

        print("\n=== SpaceX Launch Log ===\n")

        row = conn.execute(
            """
            SELECT
                COUNT(*)                                    AS total,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) AS ok,
                SUM(CASE WHEN success = 0 THEN 1 ELSE 0 END) AS fail
            FROM launches
            """
        ).fetchone()
        known = (row["ok"] or 0) + (row["fail"] or 0)
        rate = (row["ok"] / known * 100) if known else 0
        print_table(
            ["Metric", "Value"],
            [
                ["Total launches", row["total"]],
                ["Successful", row["ok"]],
                ["Failed", row["fail"]],
                ["Success rate", f"{rate:.1f}%"],
            ],
        )

        print("\nLaunches per year:")
        rows = conn.execute(
            "SELECT year, COUNT(*) AS n FROM launches GROUP BY year ORDER BY year"
        ).fetchall()
        max_n = max(r["n"] for r in rows)
        for r in rows:
            yr = r["year"] if r["year"] is not None else "unknown"
            print(f"  {yr}  {ascii_bar(r['n'], max_n, 25)} {r['n']}")

        print("\nLaunches by rocket (JOIN):")
        rows = conn.execute(
            """
            SELECT r.name AS rocket, COUNT(*) AS flights
            FROM launches l JOIN rockets r ON r.id = l.rocket_id
            GROUP BY r.name ORDER BY flights DESC
            """
        ).fetchall()
        max_f = max(r["flights"] for r in rows)
        for r in rows:
            print(f"  {r['rocket']:<12} {ascii_bar(r['flights'], max_f, 25)} {r['flights']}")

        print("\nSuccess rate by rocket:")
        for r in conn.execute(
            """
            SELECT r.name AS rocket, COUNT(*) AS flights,
                   ROUND(100.0 * SUM(CASE WHEN l.success=1 THEN 1 ELSE 0 END)
                         / COUNT(*), 1) AS success_pct
            FROM launches l JOIN rockets r ON r.id = l.rocket_id
            GROUP BY r.name ORDER BY success_pct DESC
            """
        ).fetchall():
            print(f"  {r['rocket']:<12} {r['flights']} flights  {r['success_pct']}% success")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
