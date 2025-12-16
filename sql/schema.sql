-- SQL schema for Data-Analitics-ZHAW project

-- books table
CREATE TABLE IF NOT EXISTS books (
  book_id SERIAL PRIMARY KEY,
  title TEXT,
  author TEXT,
  year INT,
  genre TEXT,
  source TEXT,
  raw_path TEXT
);

-- segments table: unit of analysis
CREATE TABLE IF NOT EXISTS segments (
  segment_id SERIAL PRIMARY KEY,
  book_id INT REFERENCES books(book_id),
  start_pos INT,
  end_pos INT,
  text TEXT,
  segment_type_hint TEXT
);

-- extracted numeric and linguistic features per segment
CREATE TABLE IF NOT EXISTS segment_features (
  segment_id INT PRIMARY KEY REFERENCES segments(segment_id),
  avg_sentence_length REAL,
  num_dialogue_markers INT,
  verb_density REAL,
  lexical_diversity REAL,
  segment_length_words INT,
  punctuation_ratio REAL,
  pronoun_ratio REAL,
  ner_ratio REAL
);

-- weak / gold labels
CREATE TABLE IF NOT EXISTS labels (
  segment_id INT PRIMARY KEY REFERENCES segments(segment_id),
  speaker_type VARCHAR(16), -- 'narrator' | 'character'
  label_source VARCHAR(32), -- 'heuristic' | 'manual' | 'model'
  label_confidence REAL
);
