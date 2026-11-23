"""Autentikasi sederhana berbasis API key untuk Notes API.

API key dibaca dari environment variable `API_KEY`. Jika tidak diset, mode
pengembangan tanpa kunci dipakai (memudahkan mencoba aplikasi), tetapi
sebuah peringatan akan muncul.

Endpoint yang mengubah data (POST/PATCH/DELETE) dilindungi. Endpoint baca
(GET) tetap terbuka agar mudah dicoba.
"""

from __future__ import annotations

import os
import secrets

from fastapi import Header, HTTPException, status


def get_api_key() -> str | None:
    """Ambil API key yang dikonfigurasi, atau None jika mode terbuka."""
    key = os.getenv("API_KEY")
    return key.strip() if key and key.strip() else None


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Dependency FastAPI: pastikan request menyertakan API key yang benar.

    Jika `API_KEY` tidak dikonfigurasi, autentikasi dilewati (mode
    pengembangan). Perbandingan memakai `secrets.compare_digest` untuk
    menghindari kebocoran lewat waktu respons.
    """

    expected = get_api_key()
    if expected is None:
        return  # mode pengembangan: tanpa kunci

    if x_api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key tidak diberikan. Sertakan header 'X-API-Key'.",
        )

    if not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API key tidak valid.",
        )