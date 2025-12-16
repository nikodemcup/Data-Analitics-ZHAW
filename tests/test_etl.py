import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
from src.etl import map_combined_to_db


def create_test_schema(engine):
    # Create minimal schema compatible with the ETL logic
    sql = '''
    CREATE TABLE books (
      book_id INTEGER PRIMARY KEY,
      title TEXT,
      author TEXT
    );
    CREATE TABLE segments (
      segment_id INTEGER PRIMARY KEY,
      book_id INTEGER,
      start_pos INTEGER,
      end_pos INTEGER,
      text TEXT,
      segment_type_hint TEXT
    );
    CREATE TABLE segment_features (
      segment_id INTEGER PRIMARY KEY,
      avg_sentence_length DOUBLE,
      num_dialogue_markers INTEGER,
      verb_density DOUBLE,
      lexical_diversity DOUBLE,
      segment_length_words INTEGER,
      punctuation_ratio DOUBLE,
      pronoun_ratio DOUBLE,
      ner_ratio DOUBLE
    );
    CREATE TABLE labels (
      segment_id INTEGER PRIMARY KEY,
      speaker_type TEXT,
      label_source TEXT,
      label_confidence DOUBLE
    );
    '''
    with engine.begin() as conn:
        for stmt in sql.split(';'):
            s = stmt.strip()
            if s:
                # use exec_driver_sql to avoid compiled-statement issues across SQLAlchemy dialects
                conn.exec_driver_sql(s)


def test_map_combined_to_duckdb(tmp_path):
    # prepare small csv
    rows = [
        {'book_id': 1, 'segment_index': 0, 'text': '"Hello," said A.', 'speaker_type': 'character', 'label_confidence': 0.9, 'avg_sentence_length': 3.0, 'num_dialogue_markers': 1, 'verb_density':0.0, 'lexical_diversity':1.0, 'segment_length_words':3, 'punctuation_ratio':0.1, 'pronoun_ratio':0.0, 'ner_ratio':0.0},
        {'book_id': 1, 'segment_index': 1, 'text': 'It was quiet.', 'speaker_type': 'narrator', 'label_confidence':0.6, 'avg_sentence_length':3.0, 'num_dialogue_markers':0, 'verb_density':0.0, 'lexical_diversity':1.0, 'segment_length_words':3, 'punctuation_ratio':0.0, 'pronoun_ratio':0.0, 'ner_ratio':0.0}
    ]
    df = pd.DataFrame(rows)
    csv_path = tmp_path / 'test_segments.csv'
    df.to_csv(csv_path, index=False)

    # DuckDB engine (in-memory)
    engine = create_engine('duckdb:///:memory:')
    create_test_schema(engine)

    inserted = map_combined_to_db(str(csv_path), engine=engine, dry_run=False)
    assert inserted == 2

    # check rows
    with engine.connect() as conn:
        res = conn.exec_driver_sql('SELECT COUNT(*) FROM segments').fetchone()[0]
        assert res == 2
        res2 = conn.exec_driver_sql('SELECT COUNT(*) FROM segment_features').fetchone()[0]
        assert res2 == 2
        res3 = conn.exec_driver_sql('SELECT COUNT(*) FROM labels').fetchone()[0]
        assert res3 == 2
