# Project 4 — SpaceX Launch Log 🚀

A beginner data-analyst project that downloads SpaceX launch history and rocket
details from the **free, no-key [SpaceX API](https://github.com/r-spacex/SpaceX-API)**
and stores them in **two** SQLite tables. `analyze.py` JOINs them to answer
questions like "which rocket has flown the most?"

## What you learn
- Storing data in **multiple related tables** (launches ↔ rockets)
- Foreign keys in practice (`rocket_id` links the tables)
- `JOIN` to combine tables, plus `GROUP BY` and `CASE WHEN`
- Deriving a `year` column from a timestamp

## Run it

```bash
python fetch_and_store.py          # fetch all launches + rockets
python fetch_and_store.py --sample # offline demo
python analyze.py                  # stats, per-year, by-rocket
```

No `pip install` needed.

## Files
| File | Purpose |
|------|---------|
| `fetch_and_store.py` | Fetches launches + rockets, writes to `data.db` |
| `analyze.py` | JOINs the tables and prints summaries |
| `sample_data.json` | Offline demo data |
| `data.db` | SQLite database (created on first run) |

## Try this next (SQL practice)
```bash
sqlite3 data.db
```

```sql
-- All Falcon 9 launches, newest first
SELECT name, date_utc, success
FROM launches l JOIN rockets r ON r.id = l.rocket_id
WHERE r.name = 'Falcon 9'
ORDER BY date_utc DESC;

-- First and last launch date overall
SELECT MIN(date_utc) AS first_launch, MAX(date_utc) AS last_launch
FROM launches;
```

### Bonus with pandas (optional)
```python
import pandas as pd, sqlite3
df = pd.read_sql(
    "SELECT r.name, l.success FROM launches l JOIN rockets r ON r.id=l.rocket_id",
    sqlite3.connect("data.db"),
)
print(df.groupby("name")["success"].agg(["count", "mean"]))
```
