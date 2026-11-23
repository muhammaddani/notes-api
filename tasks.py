#!/usr/bin/env python3
"""Tugas pengembangan lintas-platform untuk Notes API.

Dipakai agar perintah umum bisa dijalankan di Windows, Linux, dan macOS
tanpa perlu `make`.

Contoh:
    python tasks.py         # tampilkan daftar tugas
    python tasks.py run     # jalankan server
    python tasks.py test    # jalankan test
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _run(cmd: list[str]) -> int:
    print("$", " ".join(cmd))
    return subprocess.call(cmd, cwd=ROOT)


def install() -> int:
    """Pasang dependensi."""
    code = _run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    if code:
        return code
    return _run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])


def run() -> int:
    """Jalankan server pengembangan (uvicorn dengan auto-reload)."""
    return _run(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000"]
    )


def serve() -> int:
    """Jalankan server produksi-style (tanpa auto-reload)."""
    return _run(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
    )


def test() -> int:
    """Jalankan seluruh test."""
    return _run([sys.executable, "-m", "pytest", "-v"])


def clean() -> int:
    """Hapus artefak cache dan database lokal."""
    for target in [".pytest_cache", "__pycache__", "app/__pycache__", "tests/__pycache__"]:
        shutil.rmtree(ROOT / target, ignore_errors=True)
    for pyc in ROOT.rglob("*.pyc"):
        pyc.unlink(missing_ok=True)
    for db in ROOT.glob("*.db"):
        db.unlink(missing_ok=True)
    print("Bersih.")
    return 0


TASKS = {
    "install": (install, "Pasang dependensi"),
    "run": (run, "Jalankan server pengembangan (auto-reload)"),
    "serve": (serve, "Jalankan server tanpa auto-reload"),
    "test": (test, "Jalankan seluruh test"),
    "clean": (clean, "Hapus cache dan database lokal"),
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help", "help"}:
        print("Tugas yang tersedia:\n")
        for name, (_, desc) in TASKS.items():
            print(f"  python tasks.py {name:<8} {desc}")
        return 0

    name = sys.argv[1]
    if name not in TASKS:
        print(f"Tugas tidak dikenal: {name}", file=sys.stderr)
        return 1
    return TASKS[name][0]()


if __name__ == "__main__":
    raise SystemExit(main())