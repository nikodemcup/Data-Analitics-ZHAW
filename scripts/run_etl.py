#!/usr/bin/env python3
"""Convenience CLI wrapper for the ETL mapping (src.etl.map_combined_to_db)

Usage examples:
  ./scripts/run_etl.py --csv data/processed/segments_combined.csv --dry-run
  ./scripts/run_etl.py --csv data/processed/segments_combined.csv --batch-size 1000
  DATABASE_URL=postgresql+psycopg2://user:pw@host/db ./scripts/run_etl.py --csv ...
"""
import argparse
import os
from src.etl import map_combined_to_db


def parse_args():
    p = argparse.ArgumentParser(description='Run ETL mapping for combined segments CSV')
    p.add_argument('--csv', default='data/processed/segments_combined.csv', help='Path to combined CSV')
    p.add_argument('--dry-run', action='store_true', help='Perform a dry-run without committing')
    p.add_argument('--batch-size', type=int, default=500, help='Batch size for DB transactions')
    p.add_argument('--db-url', default=None, help='Optional DATABASE_URL to use (overrides env)')
    return p.parse_args()


if __name__ == '__main__':
    args = parse_args()
    if args.db_url:
        os.environ['DATABASE_URL'] = args.db_url

    print('Running ETL (dry_run=%s) for CSV: %s' % (args.dry_run, args.csv))
    inserted = map_combined_to_db(args.csv, batch_size=args.batch_size, dry_run=args.dry_run)
    print('ETL processed rows (segments):', inserted)
