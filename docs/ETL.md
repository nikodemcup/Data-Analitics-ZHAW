# ETL: mapping processed segments into the database

This document describes how the ETL step maps `data/processed/segments_combined.csv` into the normalized database schema (`books`, `segments`, `segment_features`, `labels`) and how to run it safely.

## Overview
- Input: `data/processed/segments_combined.csv` (produced by `src/run_collection.py`).
- Target tables:
  - `books` (book metadata; upserted)
  - `segments` (unit of analysis; one row per segment)
  - `segment_features` (numeric textual features, one row per segment_id)
  - `labels` (weak/gold speaker labels per segment_id)

Important design choices:
- ETL is idempotent: segments are checked by `(book_id, text)` and will not be duplicated.
- `segment_features` and `labels` use `ON CONFLICT` upserts to update existing values.
- Use the `dry_run` option to verify mapping counts before committing.

## How to run (local Postgres / docker-compose)
1. Ensure Postgres is running (via `docker-compose up -d`).
2. Ensure `sql/schema.sql` has been applied (the ETL will attempt to apply it automatically if found).
3. From the repo root run (recommended from an activated venv):

```bash
python - <<'PY'
from src.etl import map_combined_to_db
print('Inserting...')
inserted = map_combined_to_db('data/processed/segments_combined.csv', dry_run=False)
print('Inserted segments:', inserted)
PY
```

If you prefer a dry run to estimate insertions without committing:

```bash
python - <<'PY'
from src.etl import map_combined_to_db
inserted = map_combined_to_db('data/processed/segments_combined.csv', dry_run=True)
print('Dry-run count (would insert):', inserted)
PY
```

## Notes and troubleshooting
- For production mapping use PostgreSQL (recommended). If you see `RETURNING segment_id` errors when using an embedded SQL engine, switch to Postgres.
- For local unit tests and lightweight in-memory SQL runs we use **DuckDB** (fast, embeddable OLAP DB) instead of SQLite.
- If the database already contains matching segments (same `book_id` + identical `text`), the ETL will reuse existing `segment_id` and update features/labels via `ON CONFLICT` upserts.
- For large datasets consider increasing `batch_size` to tune transaction size.

## Migration to final schema
After mapping into `segments` / `segment_features` / `labels`, you may optionally move data into aggregated or optimized tables, or add indices:

```sql
CREATE INDEX IF NOT EXISTS idx_segments_bookid ON segments(book_id);
CREATE INDEX IF NOT EXISTS idx_labels_speaker ON labels(speaker_type);
```

For further changes, create a new SQL migration under `sql/` and apply it using `psql` or the `src/db.py` helper.

---
You can use the convenience CLI script `scripts/run_etl.py` which wraps `map_combined_to_db` and exposes flags for `--dry-run`, `--batch-size`, `--csv`, and `--db-url`.

Example:

```bash
# dry-run example
python scripts/run_etl.py --csv data/processed/segments_combined.csv --dry-run

# commit to DB (uses DATABASE_URL env or provide --db-url)
python scripts/run_etl.py --csv data/processed/segments_combined.csv

# override DB URL
python scripts/run_etl.py --csv data/processed/segments_combined.csv --db-url postgresql+psycopg2://user:pw@localhost/data_analytics
```
