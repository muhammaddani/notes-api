"""Test endpoint untuk Notes API."""

from __future__ import annotations


def make_note(client, title="Belanja", content="Kopi dan teh", completed=False):
    response = client.post(
        "/notes",
        json={"title": title, "content": content, "completed": completed},
    )
    assert response.status_code == 201
    return response.json()


class TestMeta:
    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["name"] == "Notes API"

    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestCreate:
    def test_create_returns_201_and_body(self, client):
        note = make_note(client)
        assert note["id"] > 0
        assert note["title"] == "Belanja"
        assert note["content"] == "Kopi dan teh"
        assert note["completed"] is False
        assert "created_at" in note and "updated_at" in note

    def test_create_trims_title_and_content(self, client):
        note = make_note(client, title="  Cucian  ", content="  beres  ")
        assert note["title"] == "Cucian"
        assert note["content"] == "beres"

    def test_create_blank_title_rejected(self, client):
        response = client.post("/notes", json={"title": "   ", "content": "x"})
        assert response.status_code == 422

    def test_create_missing_title_rejected(self, client):
        response = client.post("/notes", json={"content": "tanpa judul"})
        assert response.status_code == 422

    def test_create_title_too_long_rejected(self, client):
        response = client.post("/notes", json={"title": "a" * 201})
        assert response.status_code == 422

    def test_create_content_optional(self, client):
        response = client.post("/notes", json={"title": "Tanpa isi"})
        assert response.status_code == 201
        assert response.json()["content"] == ""


class TestRead:
    def test_list_empty(self, client):
        response = client.get("/notes")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_by_id(self, client):
        note = make_note(client)
        response = client.get(f"/notes/{note['id']}")
        assert response.status_code == 200
        assert response.json()["id"] == note["id"]

    def test_get_missing_returns_404(self, client):
        response = client.get("/notes/99999")
        assert response.status_code == 404
        assert "tidak ditemukan" in response.json()["detail"]

    def test_list_orders_newest_first(self, client):
        first = make_note(client, title="Pertama")
        second = make_note(client, title="Kedua")
        titles = [n["title"] for n in client.get("/notes").json()]
        assert titles.index(second["title"]) < titles.index(first["title"])


class TestSearch:
    def test_search_matches_title(self, client):
        make_note(client, title="Resep kopi", content="cara menyeduh")
        make_note(client, title="Daftar belanja", content="sabun dan sampo")
        results = client.get("/notes", params={"search": "kopi"}).json()
        assert len(results) == 1
        assert results[0]["title"] == "Resep kopi"

    def test_search_matches_content(self, client):
        make_note(client, title="A", content="beli beras")
        make_note(client, title="B", content="beli gula")
        results = client.get("/notes", params={"search": "beras"}).json()
        assert len(results) == 1
        assert results[0]["title"] == "A"

    def test_search_case_insensitive(self, client):
        make_note(client, title="KOPI Susu", content="resep")
        results = client.get("/notes", params={"search": "kopi"}).json()
        assert len(results) == 1

    def test_search_no_match(self, client):
        make_note(client, title="A")
        results = client.get("/notes", params={"search": "zzz"}).json()
        assert results == []


class TestPagination:
    def test_limit(self, client):
        for i in range(5):
            make_note(client, title=f"Note {i}")
        results = client.get("/notes", params={"limit": 2}).json()
        assert len(results) == 2

    def test_offset(self, client):
        for i in range(5):
            make_note(client, title=f"Note {i}")
        all_notes = client.get("/notes").json()
        offset_notes = client.get("/notes", params={"offset": 2}).json()
        assert len(offset_notes) == len(all_notes) - 2

    def test_limit_bounds_rejected(self, client):
        assert client.get("/notes", params={"limit": 0}).status_code == 422
        assert client.get("/notes", params={"limit": 101}).status_code == 422

    def test_negative_offset_rejected(self, client):
        assert client.get("/notes", params={"offset": -1}).status_code == 422


class TestUpdate:
    def test_patch_title(self, client):
        note = make_note(client)
        response = client.patch(f"/notes/{note['id']}", json={"title": "Judul baru"})
        assert response.status_code == 200
        assert response.json()["title"] == "Judul baru"

    def test_patch_only_changes_given_fields(self, client):
        note = make_note(client, title="Asli", content="Isi asli")
        response = client.patch(f"/notes/{note['id']}", json={"completed": True})
        body = response.json()
        assert body["completed"] is True
        assert body["title"] == "Asli"
        assert body["content"] == "Isi asli"

    def test_patch_missing_returns_404(self, client):
        response = client.patch("/notes/99999", json={"title": "x"})
        assert response.status_code == 404

    def test_patch_blank_title_rejected(self, client):
        note = make_note(client)
        response = client.patch(f"/notes/{note['id']}", json={"title": "  "})
        assert response.status_code == 422


class TestDelete:
    def test_delete_returns_204(self, client):
        note = make_note(client)
        assert client.delete(f"/notes/{note['id']}").status_code == 204
        assert client.get(f"/notes/{note['id']}").status_code == 404

    def test_delete_missing_returns_404(self, client):
        assert client.delete("/notes/99999").status_code == 404