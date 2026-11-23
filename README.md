# Notes API

[![CI](https://github.com/muhammaddani/notes-api/actions/workflows/ci.yml/badge.svg)](https://github.com/muhammaddani/notes-api/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg)](https://fastapi.tiangolo.com/)

REST API sederhana namun lengkap untuk mengelola catatan (notes), dibangun
dengan **FastAPI** dan **SQLite**. Menyediakan operasi CRUD penuh, validasi
input, pencarian, dan dokumentasi API otomatis.

Proyek ini dibuat sebagai contoh kerja backend yang realistis: struktur rapi,
test menyeluruh, dan CI otomatis.

## Fitur

- CRUD penuh: buat, baca, perbarui, hapus catatan
- Validasi input otomatis (judul & isi tidak boleh kosong, panjang dibatasi)
- Pencarian catatan berdasarkan kata kunci
- Daftar dengan paginasi (`limit` / `offset`)
- Penandaan catatan sebagai selesai / belum selesai
- Dokumentasi API otomatis di `/docs` (Swagger UI) dan `/redoc`
- Test menyeluruh dengan `pytest` dan `TestClient`
- Database terpisah untuk test (tidak mengganggu data nyata)
- CI GitHub Actions pada Python 3.10–3.12

## Kebutuhan

- Python 3.10+

## Instalasi

```bash
git clone https://github.com/muhammaddani/notes-api.git
cd notes-api
python tasks.py install
```

Atau manual:

```bash
pip install -r requirements.txt
```

## Menjalankan server

```bash
python tasks.py run
```

Server berjalan di `http://127.0.0.1:8000`. Buka
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) untuk mencoba API
langsung dari browser.

## Contoh penggunaan

```bash
# Buat catatan
curl -X POST http://127.0.0.1:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "Belanja", "content": "Kopi dan teh"}'

# Daftar catatan
curl http://127.0.0.1:8000/notes

# Cari catatan
curl "http://127.0.0.1:8000/notes?search=kopi"

# Tandai selesai
curl -X PATCH http://127.0.0.1:8000/notes/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'

# Hapus
curl -X DELETE http://127.0.0.1:8000/notes/1
```

## Endpoint

| Method | Path          | Keterangan                          |
|--------|---------------|-------------------------------------|
| GET    | `/`           | Info API                            |
| GET    | `/health`     | Cek kesehatan service               |
| GET    | `/notes`      | Daftar catatan (dukung `search`, `limit`, `offset`) |
| POST   | `/notes`      | Buat catatan baru                   |
| GET    | `/notes/{id}` | Ambil satu catatan                  |
| PATCH  | `/notes/{id}` | Perbarui sebagian field             |
| DELETE | `/notes/{id}` | Hapus catatan                       |

## Menjalankan test

```bash
python tasks.py test
```

## Struktur proyek

```
notes-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # aplikasi FastAPI + endpoint
│   ├── models.py        # model SQLAlchemy
│   ├── schemas.py       # skema Pydantic (validasi)
│   ├── database.py      # konfigurasi database
│   └── crud.py          # logika akses data
├── tests/
│   └── test_notes.py    # test endpoint
├── .github/workflows/
│   └── ci.yml           # CI: jalankan test di setiap push
├── tasks.py             # tugas lintas-platform
├── Makefile             # alternatif GNU make
├── requirements.txt
├── pyproject.toml
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Lisensi

MIT — lihat [LICENSE](LICENSE).