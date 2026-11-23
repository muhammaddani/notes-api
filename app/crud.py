"""Logika akses data (CRUD) untuk Notes API.

Dipisahkan dari lapisan HTTP agar mudah diuji dan dipakai ulang.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


def create_note(db: Session, payload: schemas.NoteCreate) -> models.Note:
    note = models.Note(
        title=payload.title,
        content=payload.content,
        completed=payload.completed,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def list_notes(
    db: Session,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[models.Note]:
    stmt = select(models.Note).order_by(models.Note.created_at.desc())
    if search:
        like = f"%{search.strip()}%"
        stmt = stmt.where(
            models.Note.title.ilike(like) | models.Note.content.ilike(like)
        )
    stmt = stmt.limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


def get_note(db: Session, note_id: int) -> models.Note | None:
    return db.get(models.Note, note_id)


def update_note(
    db: Session, note: models.Note, payload: schemas.NoteUpdate
) -> models.Note:
    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(note, field, value)
    db.commit()
    db.refresh(note)
    return note


def delete_note(db: Session, note: models.Note) -> None:
    db.delete(note)
    db.commit()