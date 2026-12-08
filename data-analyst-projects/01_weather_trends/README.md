# Project 1 — Weather Trends 🌦️

A beginner data-analyst project that pulls daily weather for any city from the
**free, no-key [Open-Meteo API](https://open-meteo.com)**, stores it in a
**SQLite** database, and answers simple questions with SQL.

## What you learn
- Calling a REST API and reading JSON
- Designing a small SQLite table and inserting rows (idempotently)
- Writing SQL: `AVG`, `SUM`, `COUNT`, `CASE`, `ORDER BY ... LIMIT`, joins-free analysis
- Turning numbers into a tiny text chart

## Run it

```bash
# 1) Fetch the last 30 days of weather for London (default city)
python fetch_and_store.py

# Any city Open-Meteo knows:
python fetch_and_store.py --city "Paris"
python fetch_and_store.py --city "Tokyo" --days 60

# 2) Analyze what we stored
python analyze.py
python analyze.py --city Paris
```

No `pip install` needed — it uses Python's standard library.

## Files
| File | Purpose |
|------|---------|
| `fetch_and_store.py` | Geocodes the city, fetches daily weather, writes to `data.db` |
| `analyze.py` | Runs SQL queries and prints a summary + a text chart |
| `sample_data.json` | Offline demo data — run `python fetch_and_store.py --sample` |
| `data.db` | The SQLite database (created on first run) |

## Try this next (SQL practice)
Open the database directly and experiment:

```bash
sqlite3 data.db
```

```sql
-- Longest dry streak (days with no rain in a row)
SELECT city, COUNT(*) AS days, AVG(temp_max) AS avg_high
FROM weather
GROUP BY city;

-- Days where the low dropped below 5°C
SELECT date, temp_min FROM weather WHERE temp_min < 5 ORDER BY temp_min;
```

### Bonus with pandas (optional)
`pip install pandas`, then:

```python
import pandas as pd, sqlite3
df = pd.read_sql("SELECT * FROM weather", sqlite3.connect("data.db"))
print(df.groupby("city")["temp_max"].mean())
```
