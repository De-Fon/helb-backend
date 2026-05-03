from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from dotenv import load_dotenv
import os


load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not found. Check your .env file.")


# ─────────────────────────────────────────
# Engine — the core connection to Postgres
# ─────────────────────────────────────────
engine = create_engine(
    DATABASE_URL,
    echo=True
    # echo=True prints every SQL statement SQLAlchemy generates
)

SessionLocal = sessionmaker(
    bind=engine,        # Use our Postgres connection
    autocommit=False,   # We manually decide when to save changes
    autoflush=False     # Don't auto-send pending changes to DB before queries
)

# SessionLocal is NOT a session — it's a FACTORY that CREATES sessions.
class Base(DeclarativeBase):
    pass
# Every model (table definition) we create will inherit from Base.
def get_db():
    db = SessionLocal()     # Create a new session
    try:
        yield db            # Give the session to whoever called this
    finally:
        db.close()          # ALWAYS close the session — success or failure
