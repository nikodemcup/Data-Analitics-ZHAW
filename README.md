# Data-Analitics-ZHAW

Project focused on segment-level text analysis of public-domain books with emphasis on data analytics and NLP. The goal is to distinguish narrator text from character dialogue, explore structural patterns, and provide insights useful for TTS segmentation (no audio generation).

## Research Questions
- RQ1: Can textual features be used to reliably distinguish narrator text from character dialogue? (classification)
- RQ2: What structural patterns of text segments emerge in audiobook-oriented literature? (clustering)
- RQ3: What segment lengths and structures are optimal for TTS generation pipelines? (statistical analysis)

## Repo structure
- `data/` - raw and processed data (not committed)
- `notebooks/` - exploratory and modeling notebooks (consolidated into `notebooks/main_pipeline.ipynb`)
- `src/` - python modules (data collection, preprocessing, features, models)
- `sql/` - database schema and migrations
- `docs/` - design notes and decisions

## Quickstart (local, development)
1. Copy `.env.example` to `.env` and adjust credentials if needed.
2. Start Postgres: `docker-compose up -d`
3. Install dependencies: `pip install -r requirements.txt`
4. Initialize DB (optional): use `src/db.py` helpers to run `sql/schema.sql`. See `docs/ETL.md` for the ETL mapping instructions and migration notes.
5. Run notebooks in `notebooks/` for EDA and modeling.

## Next steps
- Data collection from Project Gutenberg and Open Library API
- Preprocessing and heuristic labeling of segments
- Feature extraction and model training (classification + clustering)

A presentable notebook `notebooks/presentation.ipynb` is included with full Markdown sections and runnable example code for demoing the project to a supervisor. Use it as the main demo notebook during presentations. If you want, I can further expand it with more detailed plots and a larger sample dataset.