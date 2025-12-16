import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')

def get_engine():
    if DATABASE_URL:
        return create_engine(DATABASE_URL)
    # fallback to env vars for docker-compose
    user = os.getenv('POSTGRES_USER', 'postgres')
    pw = os.getenv('POSTGRES_PASSWORD', 'postgres')
    db = os.getenv('POSTGRES_DB', 'data_analytics')
    host = os.getenv('POSTGRES_HOST', 'localhost')
    url = f"postgresql+psycopg2://{user}:{pw}@{host}:5432/{db}"
    return create_engine(url)


def run_sql_file(engine, path):
    with open(path, 'r', encoding='utf-8') as fh:
        sql = fh.read()
    with engine.connect() as conn:
        # use exec_driver_sql to avoid SQLAlchemy compiled-statement/dialect issues
        conn.exec_driver_sql(sql)
        conn.commit()


def get_session(engine):
    Session = sessionmaker(bind=engine)
    return Session()
