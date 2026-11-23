"""Aplikasi FastAPI untuk Notes API."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db
from .security import require_api_key


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Buat tabel saat aplikasi pertama kali dijalankan.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Notes API",
    description="REST API sederhana untuk mengelola catatan.",
    version="1.0.0",
    lifespan=lifespan,
)

DbSession = Annotated[Session, Depends(get_db)]


@app.get("/", tags=["meta"])
def root() -> dict[str, str]:
    """Info dasar API."""
    return {
        "name": "Notes API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Cek kesehatan service."""
    return {"status": "ok"}


@app.get("/notes", response_model=list[schemas.NoteRead], tags=["notes"])
def list_notes(
    db: DbSession,
    search: Annotated[str | None, Query(description="Kata kunci pencarian")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[schemas.NoteRead]:
    """Daftar catatan, dengan opsi pencarian dan paginasi."""
    return crud.list_notes(db, search=search, limit=limit, offset=offset)


@app.post(
    "/notes",
    response_model=schemas.NoteRead,
    status_code=status.HTTP_201_CREATED,
    tags=["notes"],
    dependencies=[Depends(require_api_key)],
)
def create_note(payload: schemas.NoteCreate, db: DbSession) -> schemas.NoteRead:
    """Buat catatan baru."""
    return crud.create_note(db, payload)


@app.get("/notes/{note_id}", response_model=schemas.NoteRead, tags=["notes"])
def get_note(note_id: int, db: DbSession) -> schemas.NoteRead:
    """Ambil satu catatan berdasarkan id."""
    note = crud.get_note(db, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catatan dengan id {note_id} tidak ditemukan.",
        )
    return note


@app.patch(
    "/notes/{note_id}",
    response_model=schemas.NoteRead,
    tags=["notes"],
    dependencies=[Depends(require_api_key)],
)
def update_note(
    note_id: int, payload: schemas.NoteUpdate, db: DbSession
) -> schemas.NoteRead:
    """Perbarui sebagian field catatan."""
    note = crud.get_note(db, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catatan dengan id {note_id} tidak ditemukan.",
        )
    return crud.update_note(db, note, payload)


@app.delete(
    "/notes/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["notes"],
    dependencies=[Depends(require_api_key)],
)
def delete_note(note_id: int, db: DbSession) -> None:
    """Hapus catatan."""
    note = crud.get_note(db, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catatan dengan id {note_id} tidak ditemukan.",
        )
    crud.delete_note(db, note)