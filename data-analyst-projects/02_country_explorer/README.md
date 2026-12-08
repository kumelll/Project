# Project 2 — Country Explorer 🌍

A beginner data-analyst project that downloads facts about every country from
the **free, no-key [REST Countries API](https://restcountries.com)**, stores
them in a **SQLite** database, and ranks them with SQL.

## What you learn
- Reading a list of JSON objects from an API
- Flattening nested JSON (`name.common`, `capital[0]`) into flat rows
- `INSERT ... ON CONFLICT` (upsert) so re-running is safe
- SQL grouping: `GROUP BY`, `AVG`, computed columns (density = pop / area)

## Run it

```bash
python fetch_and_store.py          # fetch all countries
python fetch_and_store.py --sample # offline demo
python analyze.py                  # rankings + density by region
```

No `pip install` needed.

## Files
| File | Purpose |
|------|---------|
| `fetch_and_store.py` | Downloads countries, writes to `data.db` |
| `analyze.py` | Ranks countries, computes density per region |
| `sample_data.json` | Offline demo data |
| `data.db` | SQLite database (created on first run) |

## Try this next (SQL practice)
```bash
sqlite3 data.db
```

```sql
-- Most densely populated countries
SELECT name, ROUND(population*1.0/area, 1) AS density
FROM countries WHERE area > 0
ORDER BY density DESC LIMIT 10;

-- Total population per region
SELECT region, SUM(population) AS total
FROM countries GROUP BY region ORDER BY total DESC;
```

### Bonus with pandas (optional)
```python
import pandas as pd, sqlite3
df = pd.read_sql("SELECT * FROM countries", sqlite3.connect("data.db"))
print(df.sort_values("population", ascending=False).head(10))
```
