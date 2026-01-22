from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from .config import DB_URL

# sqlite needs check_same_thread=False for FastAPI
connect_args = {"check_same_thread": False} if DB_URL.startswith("sqlite") else {}

engine = create_engine(DB_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

def run_sql(sql: str):
    """Execute SQL and return rows as list[dict]."""
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        rows = result.mappings().all()
        return [dict(r) for r in rows]

def explain_sql(sql: str):
    """Dry-run validation. In SQLite, EXPLAIN QUERY PLAN helps catch many errors."""
    with engine.connect() as conn:
        conn.execute(text(f"EXPLAIN QUERY PLAN {sql}"))
