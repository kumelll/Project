# Beginner Data Analyst Projects (Python + SQLite + APIs) 📊

A small collection of **beginner-friendly** data-analyst projects. Each one:

1. Calls a **free public API** (no API key required),
2. Stores the data in a **SQLite** database,
3. Analyzes it with **SQL** and prints clear, readable results.

Everything runs with **only Python 3's standard library** — no `pip install`
needed. Each project is self-contained in its own folder (helpers are inlined,
so there are no shared packages to worry about).

---

## The projects

| # | Project | API used | What you analyze |
|---|---------|----------|------------------|
| 1 | [Weather Trends](01_weather_trends) | [Open-Meteo](https://open-meteo.com) | daily highs/lows, rainfall, hottest/coldest day |
| 2 | [Country Explorer](02_country_explorer) | [REST Countries](https://restcountries.com) | population, area, density per region |
| 3 | [Crypto Price Tracker](03_crypto_tracker) | [CoinGecko](https://www.coingecko.com/en/api) | market cap, 24h gainers/losers, market mood |
| 4 | [SpaceX Launch Log](04_spacex_launches) | [SpaceX API](https://github.com/r-spacex/SpaceX-API) | launches per year, success rate by rocket (JOIN) |

---

## How to run any project

```bash
cd data-analyst-projects/01_weather_trends
python fetch_and_store.py     # download from the API -> data.db
python analyze.py             # run SQL queries on data.db
```

Every project also works **offline** with bundled sample data — handy if you
have no internet or just want a quick demo:

```bash
python fetch_and_store.py --sample
python analyze.py
```

---

## What you'll learn

- Calling REST APIs and reading JSON
- Designing SQLite tables and inserting/upserting rows
- Core SQL: `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`, `JOIN`, `CASE WHEN`, aggregates (`AVG`, `SUM`, `COUNT`, `MIN`/`MAX`)
- Turning query results into simple text charts

## Project layout

Each folder is fully standalone — just three scripts plus its sample data:

```
01_weather_trends/
├── fetch_and_store.py   # download + save to SQLite
├── analyze.py           # read from SQLite + print insights
├── sample_data.json     # offline demo data
├── data.db              # created when you run it
└── README.md            # project-specific notes
```

## Next steps

- Open any `data.db` with `sqlite3 data.db` and write your own queries.
- Swap the city/coin/count and re-run to compare results.
- (Optional) Install `pandas` and try the bonus examples in each README to
  analyze the same SQLite data with DataFrames.
