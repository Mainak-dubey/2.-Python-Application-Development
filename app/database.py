"""SQLAlchemy engine, session factory, and database dependency."""

import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

import app.config  # noqa: F401 - load project settings before reading DATABASE_URL

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./students.db")

# SQLite connections are scoped to threads, including FastAPI's sync handlers.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""


def get_db() -> Generator[Session, None, None]:
    """Yield one database session and always close it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
