"""SQLite for local dev/testing (no separate server to install/run). Swap
DATABASE_URL for a postgresql+psycopg2:// URL in production — the ORM layer
(SQLAlchemy) doesn't change; see docs/roadmap.md Phase 3 notes."""

from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./warehouse.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from . import models_db  # noqa: F401  (ensures models are registered)

    Base.metadata.create_all(bind=engine)
