# justfile -- alternatif ringkas jika kamu memakai `just`
# (https://github.com/casey/just). Pengguna Windows tanpa `just` bisa
# memakai `python tasks.py <tugas>`.

default:
    @just --list

install:
    python -m pip install --upgrade pip
    pip install -r requirements.txt

run:
    python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

serve:
    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

test:
    pytest -v

clean:
    python tasks.py clean