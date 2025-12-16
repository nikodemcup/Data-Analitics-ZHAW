from pathlib import Path
import pandas as pd
from sqlalchemy import text
from src.db import get_engine
from typing import Optional


def map_combined_to_db(csv_path: str = 'data/processed/segments_combined.csv', engine=None, batch_size: int = 500, dry_run: bool = False):
    """Map combined CSV to normalized DB schema:
    - insert books (upsert)
    - insert segments (avoid duplicates by book_id + segment text check)
    - insert segment_features and labels referencing inserted segment_id

    Returns number of inserted segments.
    """
    p = Path(csv_path)
    if not p.exists():
        raise FileNotFoundError(csv_path)

    if engine is None:
        engine = get_engine()

    df = pd.read_csv(p)
    inserted = 0

    # Upsert books
    book_ids = sorted(df['book_id'].unique().tolist())
    vals = ','.join([f"({int(b)})" for b in book_ids])
    upsert_sql = f"INSERT INTO books (book_id) VALUES {vals} ON CONFLICT (book_id) DO NOTHING"
    if not dry_run:
        with engine.begin() as conn:
            # use exec_driver_sql to avoid SQLAlchemy dialect compilation caching issues across test environments
            conn.exec_driver_sql(upsert_sql)

    # Process in batches
    rows = df.to_dict(orient='records')
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i+batch_size]
        if dry_run:
            inserted += len(batch)
            continue
        with engine.begin() as conn:
            for r in batch:
                # check if this segment exists (by book_id and text)
                # Use exec_driver_sql with literal bindings to avoid cross-dialect compilation issues
                bid = int(r['book_id'])
                txt = (r['text'] or '').replace("'", "''")
                sel = conn.exec_driver_sql(f"SELECT segment_id FROM segments WHERE book_id={bid} AND text='{txt}' LIMIT 1").fetchone()
                if sel:
                    seg_id = sel[0]
                else:
                    # insert segment (deterministic id generation for in-memory DBs)
                    conn.exec_driver_sql(f"INSERT INTO segments (segment_id, book_id, start_pos, end_pos, text, segment_type_hint) VALUES ((SELECT COALESCE(MAX(segment_id),0)+1 FROM segments), {bid}, NULL, NULL, '{txt}', '{(r.get('speaker_type') or '').replace("'", "''")}')")
                    sel2 = conn.exec_driver_sql(f"SELECT segment_id FROM segments WHERE book_id={bid} AND text='{txt}' LIMIT 1").fetchone()
                    if sel2:
                        seg_id = sel2[0]
                    else:
                        # fallback error
                        raise RuntimeError('Failed to retrieve segment_id after insert for book_id=%s' % r['book_id'])
                # insert features
                # insert/update features (use exec_driver_sql; escape text as needed)
                avg_sl = float(r.get('avg_sentence_length') or 0)
                num_dm = int(r.get('num_dialogue_markers') or 0)
                verb_d = float(r.get('verb_density') or 0)
                lex = float(r.get('lexical_diversity') or 0)
                seg_len = int(r.get('segment_length_words') or 0)
                punct = float(r.get('punctuation_ratio') or 0)
                pron = float(r.get('pronoun_ratio') or 0)
                ner = float(r.get('ner_ratio') or 0)

                conn.exec_driver_sql(f"INSERT INTO segment_features (segment_id, avg_sentence_length, num_dialogue_markers, verb_density, lexical_diversity, segment_length_words, punctuation_ratio, pronoun_ratio, ner_ratio) VALUES ({seg_id}, {avg_sl}, {num_dm}, {verb_d}, {lex}, {seg_len}, {punct}, {pron}, {ner}) ON CONFLICT (segment_id) DO UPDATE SET avg_sentence_length=EXCLUDED.avg_sentence_length")

                # insert/update label
                sp = (r.get('speaker_type') or '').replace("'", "''")
                confv = float(r.get('label_confidence') or 0.0)
                conn.exec_driver_sql(f"INSERT INTO labels (segment_id, speaker_type, label_source, label_confidence) VALUES ({seg_id}, '{sp}', 'heuristic', {confv}) ON CONFLICT (segment_id) DO UPDATE SET speaker_type=EXCLUDED.speaker_type, label_confidence=EXCLUDED.label_confidence")
                inserted += 1
    return inserted
