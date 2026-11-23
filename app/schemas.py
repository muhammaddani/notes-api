"""Skema Pydantic untuk validasi request dan response Notes API."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class NoteBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Judul catatan")
    content: str = Field("", max_length=10_000, description="Isi catatan")
    completed: bool = Field(False, description="Apakah catatan sudah selesai")

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Judul tidak boleh kosong atau hanya berisi spasi.")
        return cleaned

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        return value.strip()


class NoteCreate(NoteBase):
    """Payload untuk membuat catatan baru."""


class NoteUpdate(BaseModel):
    """Payload untuk memperbarui sebagian field catatan.

    Semua field opsional; hanya field yang dikirim yang akan diubah.
    """

    title: str | None = Field(None, min_length=1, max_length=200)
    content: str | None = Field(None, max_length=10_000)
    completed: bool | None = None

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Judul tidak boleh kosong atau hanya berisi spasi.")
        return cleaned

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None


class NoteRead(NoteBase):
    """Representasi catatan yang dikirim kembali ke klien."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime