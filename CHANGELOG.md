# Changelog

Semua perubahan penting pada proyek ini didokumentasikan di file ini.

Format mengikuti [Keep a Changelog](https://keepachangelog.com/) dan proyek ini
menganut [Semantic Versioning](https://semver.org/).

## [1.1.0] - 2026-11-23

### Ditambahkan
- **Autentikasi API key** opsional untuk operasi tulis (POST/PATCH/DELETE).
- **Dukungan Docker**: `Dockerfile` dan `docker-compose.yml` (API + PostgreSQL).
- **Dukungan PostgreSQL** melalui `DATABASE_URL` (driver `psycopg`).
- **Situs dokumentasi statis** di folder `docs/`.
- **Pratinjau** (screenshot) di README.
- 9 test tambahan untuk autentikasi (total 35 test).

## [1.0.0] - 2026-11-23

### Ditambahkan
- REST API untuk catatan dengan FastAPI dan SQLite.
- Endpoint CRUD: `GET/POST /notes`, `GET/PATCH/DELETE /notes/{id}`.
- Endpoint meta: `GET /` dan `GET /health`.
- Pencarian catatan berdasarkan kata kunci (judul dan isi).
- Paginasi dengan `limit` dan `offset`.
- Validasi input dengan Pydantic (judul wajib, panjang dibatasi, trimming).
- Dokumentasi API otomatis di `/docs` dan `/redoc`.
- 26 test otomatis (pytest + TestClient), memakai database in-memory.
- CI GitHub Actions pada Python 3.10–3.12.
- `tasks.py` lintas-platform, `Makefile`, `CONTRIBUTING.md`, `pyproject.toml`.

### Diperbaiki
- Konfigurasi test memakai `StaticPool` agar database in-memory konsisten
  antar koneksi.
- Test pencarian memakai konten berbeda agar benar-benar menguji judul.