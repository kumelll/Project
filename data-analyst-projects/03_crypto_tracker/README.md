# Project 3 — Crypto Price Tracker 🪙

A beginner data-analyst project that pulls the top cryptocurrencies from the
**free, no-key [CoinGecko API](https://www.coingecko.com/en/api)** and stores a
timestamped **snapshot** in **SQLite**. Fetch again later and you can compare
prices over time.

## What you learn
- Storing *time-series snapshots* (a new row each run, not an update)
- Working with money/decimals and percentages
- SQL `CASE WHEN` for counts (how many coins are up vs down today)
- Why a timestamp column matters for trend analysis

## Run it

```bash
python fetch_and_store.py            # top 50 coins right now
python fetch_and_store.py --top 20   # smaller list
python fetch_and_store.py --sample   # offline demo
python analyze.py                    # analyze the latest snapshot
```

No `pip install` needed.

## Files
| File | Purpose |
|------|---------|
| `fetch_and_store.py` | Fetches coins + timestamp, writes to `data.db` |
| `analyze.py` | Analyzes the most recent snapshot |
| `sample_data.json` | Offline demo data |
| `data.db` | SQLite database (created on first run) |

## Try this next (SQL practice)
```bash
sqlite3 data.db
```

```sql
-- Compare the two most recent snapshots for Bitcoin
SELECT fetched_at, current_price
FROM crypto_snapshots
WHERE coin_id = 'bitcoin'
ORDER BY fetched_at DESC LIMIT 2;

-- Average 24h change across all tracked coins in the latest snapshot
SELECT fetched_at, ROUND(AVG(change_24h), 2) AS avg_change
FROM crypto_snapshots
GROUP BY fetched_at ORDER BY fetched_at DESC LIMIT 1;
```

### Bonus with pandas (optional)
```python
import pandas as pd, sqlite3
df = pd.read_sql("SELECT * FROM crypto_snapshots", sqlite3.connect("data.db"))
latest = df[df.fetched_at == df.fetched_at.max()]
print(latest.sort_values("market_cap", ascending=False).head(10))
```
