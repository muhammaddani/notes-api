"""Konfigurasi database untuk Notes API.

Memakai SQLite agar proyek bisa dijalankan tanpa setup apa pun. URL database
bisa ditimpa lewat environment variable `DATABASE_URL`, yang berguna untuk
test (memakai database di memori).
"""

from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


def get_database_url() -> str:
    return os.getenv("DATABASE_URL", "sqlite:///./notes.db")


class Base(DeclarativeBase):
    """Kelas dasar untuk seluruh model SQLAlchemy."""


def make_engine(url: str | None = None):
    """Buat engine SQLAlchemy.

    Argumen `check_same_thread=False` diperlukan untuk SQLite agar bisa
    dipakai lintas thread oleh FastAPI.
    """

    return create_engine(
        url or get_database_url(),
        connect_args={"check_same_thread": False} if "sqlite" in (url or get_database_url()) else {},
    )


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Session:
    """Dependency FastAPI: sediakan sesi database lalu tutup otomatis."""

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()