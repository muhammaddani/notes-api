"""Test untuk autentikasi berbasis API key.

Menguji bahwa operasi tulis (POST/PATCH/DELETE) dilindungi ketika `API_KEY`
dikonfigurasi, sementara operasi baca (GET) tetap terbuka.
"""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.security import get_api_key

KUNCI = "rahasia-uji-123"


@pytest.fixture()
def secure_client(monkeypatch):
    """TestClient dengan API_KEY aktif dan database bersih."""

    monkeypatch.setenv("API_KEY", KUNCI)

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


class TestSecureMode:
    def test_read_endpoints_stay_open(self, secure_client):
        assert secure_client.get("/").status_code == 200
        assert secure_client.get("/health").status_code == 200
        assert secure_client.get("/notes").status_code == 200

    def test_post_without_key_is_rejected(self, secure_client):
        response = secure_client.post("/notes", json={"title": "Tanpa kunci"})
        assert response.status_code == 401

    def test_post_with_wrong_key_is_rejected(self, secure_client):
        response = secure_client.post(
            "/notes",
            json={"title": "Kunci salah"},
            headers={"X-API-Key": "kunci-palsu"},
        )
        assert response.status_code == 403

    def test_post_with_correct_key_succeeds(self, secure_client):
        response = secure_client.post(
            "/notes",
            json={"title": "Dengan kunci"},
            headers={"X-API-Key": KUNCI},
        )
        assert response.status_code == 201
        assert response.json()["title"] == "Dengan kunci"

    def test_patch_requires_key(self, secure_client):
        created = secure_client.post(
            "/notes", json={"title": "Awal"}, headers={"X-API-Key": KUNCI}
        ).json()
        without = secure_client.patch(f"/notes/{created['id']}", json={"title": "Baru"})
        assert without.status_code == 401
        with_key = secure_client.patch(
            f"/notes/{created['id']}",
            json={"title": "Baru"},
            headers={"X-API-Key": KUNCI},
        )
        assert with_key.status_code == 200

    def test_delete_requires_key(self, secure_client):
        created = secure_client.post(
            "/notes", json={"title": "Hapus"}, headers={"X-API-Key": KUNCI}
        ).json()
        assert secure_client.delete(f"/notes/{created['id']}").status_code == 401
        assert (
            secure_client.delete(
                f"/notes/{created['id']}", headers={"X-API-Key": KUNCI}
            ).status_code
            == 204
        )


class TestGetApiKeyHelper:
    def test_returns_none_when_unset(self, monkeypatch):
        monkeypatch.delenv("API_KEY", raising=False)
        assert get_api_key() is None

    def test_returns_none_when_blank(self, monkeypatch):
        monkeypatch.setenv("API_KEY", "   ")
        assert get_api_key() is None

    def test_returns_value_when_set(self, monkeypatch):
        monkeypatch.setenv("API_KEY", "abc")
        assert get_api_key() == "abc"