"""Script to download a small batch of Project Gutenberg books, preprocess, label and extract features.

Saves results to data/raw/ and data/processed/ and attempts to insert into DB if reachable.
"""
import logging
from pathlib import Path
from src.data_collection import download_gutenberg_text, fetch_openlibrary_metadata, save_raw_book
from src.preprocessing import clean_gutenberg_text, segment_paragraphs
from src.labeling import label_segment_by_heuristic
from src.features import compute_basic_features
from src.db import get_engine, run_sql_file
import pandas as pd
import json

logger = logging.getLogger('run_collection')
logging.basicConfig(level=logging.INFO)

RAW_DIR = Path('data/raw')
PROCESSED_DIR = Path('data/processed')
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# A small batch of public-domain books (commonly available)
BOOK_IDS = [1342, 84, 1661, 2701, 345]  # Pride&Prejudice, Frankenstein, Sherlock, Moby-Dick, Dracula


def process_book(gutenberg_id: int):
    try:
        text = download_gutenberg_text(gutenberg_id)
    except Exception as exc:
        logger.warning('Failed to download %s: %s', gutenberg_id, exc)
        return None

    # Save raw
    meta = {'gutenberg_id': gutenberg_id}
    title = f'gutenberg_{gutenberg_id}'
    txt_path = RAW_DIR / f"{title}.txt"
    meta_path = RAW_DIR / f"{title}.json"
    txt_path.write_text(text, encoding='utf-8')
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    logger.info('Saved raw text for %s', gutenberg_id)

    # Preprocess
    cleaned = clean_gutenberg_text(text)
    paragraphs = segment_paragraphs(cleaned)
    rows = []
    for i, p in enumerate(paragraphs):
        if len(p.strip()) < 10:
            continue
        label, conf = label_segment_by_heuristic(p)
        feats = compute_basic_features(p)
        row = {
            'book_id': gutenberg_id,
            'segment_index': i,
            'text': p,
            'speaker_type': label,
            'label_confidence': conf,
        }
        row.update(feats)
        rows.append(row)

    if not rows:
        logger.warning('No segments produced for %s', gutenberg_id)
        return None

    df = pd.DataFrame(rows)
    out_path = PROCESSED_DIR / f'segments_{gutenberg_id}.csv'
    df.to_csv(out_path, index=False)
    logger.info('Saved processed segments for %s -> %s', gutenberg_id, out_path)
    return df


def run_batch(book_ids=BOOK_IDS):
    all_dfs = []
    for bid in book_ids:
        logger.info('Processing book %s', bid)
        df = process_book(bid)
        if df is not None:
            all_dfs.append(df)

    if not all_dfs:
        logger.error('No books processed successfully')
        return None

    combined = pd.concat(all_dfs, ignore_index=True)
    combined_path = PROCESSED_DIR / 'segments_combined.csv'
    combined.to_csv(combined_path, index=False)
    logger.info('Saved combined segments to %s', combined_path)

    # Try DB insert (safe, optional)
    try:
        engine = get_engine()
        logger.info('Connected to DB via engine: %s', engine.url)
        schema_path = Path('sql') / 'schema.sql'
        if schema_path.exists():
            try:
                run_sql_file(engine, str(schema_path))
            except Exception:
                logger.exception('Applying schema failed; continuing with best-effort inserts')
        else:
            logger.warning('Schema file not found at %s; skipping schema apply', schema_path)

        # write to books table (basic) — use upsert to avoid duplicate primary key
        try:
            from sqlalchemy import text
            vals = ','.join([f"({int(b)})" for b in book_ids])
            insert_sql = text(f"INSERT INTO books (book_id) VALUES {vals} ON CONFLICT (book_id) DO NOTHING")
            with engine.begin() as conn:
                conn.execute(insert_sql)
            logger.info('Upserted books into books table')
        except Exception:
            logger.exception('Failed to upsert into books; continuing')

        # Try inserting into a flexible raw table first to avoid schema mismatch
        try:
            combined.to_sql('segments_raw', engine, if_exists='append', index=False)
            logger.info('Inserted data into DB table: segments_raw')
        except Exception:
            # fallback: try insert into segments if it matches expected columns
            try:
                combined.to_sql('segments', engine, if_exists='append', index=False)
                logger.info('Inserted data into DB table: segments')
            except Exception:
                logger.exception('Failed to insert segments into DB; skipping DB insert')
    except Exception as exc:
        logger.exception('DB step skipped or failed: %s', exc)

    # Summary
    summary = combined.groupby('speaker_type').size().to_dict()
    logger.info('Summary speaker counts: %s', summary)
    return combined


if __name__ == '__main__':
    df = run_batch()
    if df is not None:
        print('Processed segments shape:', df.shape)
    else:
        print('No data processed')
