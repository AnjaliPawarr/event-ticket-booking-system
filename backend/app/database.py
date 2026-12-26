import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env.local")
load_dotenv(root / ".env")

url = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")
url = url.replace("postgresql://", "postgresql+psycopg://", 1)
args = {"check_same_thread": False} if url.startswith("sqlite") else {}
engine = create_engine(url, connect_args=args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()