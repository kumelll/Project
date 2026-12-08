"""
Project 3 - Crypto Price Tracker (Analysis)
===========================================
Analyze the most recent snapshot we stored:

  * biggest coins by market cap
  * 24h gainers vs losers
  * how the market is split between "up" and "down" today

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


def fmt_usd(n):
    n = float(n)
    if n >= 1:
        return f"${n:,.0f}"
    return f"${n:.4f}".rstrip("0").rstrip(".")


def main():
    conn = connect()
    try:
        snap = conn.execute(
            "SELECT fetched_at FROM crypto_snapshots ORDER BY fetched_at DESC LIMIT 1"
        ).fetchone()
        if not snap:
            raise SystemExit("No data yet. Run `python fetch_and_store.py` first.")
        when = snap["fetched_at"]
        print(f"\n=== Crypto snapshot from {when} ===\n")

        print("Top coins by market cap:")
        rows = conn.execute(
            """
            SELECT name, current_price, market_cap, change_24h
            FROM crypto_snapshots WHERE fetched_at = ?
            ORDER BY market_cap DESC LIMIT 10
            """,
            (when,),
        ).fetchall()
        max_cap = rows[0]["market_cap"]
        print_table(
            ["Coin", "Price (USD)", "Market cap", "24h %"],
            [
                [r["name"], fmt_usd(r["current_price"]), fmt_usd(r["market_cap"]),
                 f"{r['change_24h']:+.2f}"]
                for r in rows
            ],
        )
        print("\n  Market-cap share (vs #1):")
        for r in rows:
            print(f"  {r['name']:<12} {ascii_bar(r['market_cap'], max_cap, 25)}")

        print("\nBiggest 24h gainers:")
        for r in conn.execute(
            "SELECT name, change_24h FROM crypto_snapshots WHERE fetched_at = ? "
            "ORDER BY change_24h DESC LIMIT 3",
            (when,),
        ).fetchall():
            print(f"  {r['name']:<12} {r['change_24h']:+.2f}%")

        print("\nBiggest 24h losers:")
        for r in conn.execute(
            "SELECT name, change_24h FROM crypto_snapshots WHERE fetched_at = ? "
            "ORDER BY change_24h ASC LIMIT 3",
            (when,),
        ).fetchall():
            print(f"  {r['name']:<12} {r['change_24h']:+.2f}%")

        print("\nMarket mood (24h):")
        mood = conn.execute(
            """
            SELECT
                SUM(CASE WHEN change_24h  > 0 THEN 1 ELSE 0 END) AS up,
                SUM(CASE WHEN change_24h  < 0 THEN 1 ELSE 0 END) AS down,
                SUM(CASE WHEN change_24h  = 0 THEN 1 ELSE 0 END) AS flat,
                COUNT(*)                                          AS total
            FROM crypto_snapshots WHERE fetched_at = ?
            """,
            (when,),
        ).fetchone()
        total = mood["total"] or 1
        print(f"  Up   {mood['up']:>3}  {ascii_bar(mood['up'], total, 20)}")
        print(f"  Down {mood['down']:>3}  {ascii_bar(mood['down'], total, 20)}")
        print(f"  Flat {mood['flat']:>3}  {ascii_bar(mood['flat'], total, 20)}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
