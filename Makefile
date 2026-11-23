.PHONY: help install run serve test clean

help:  ## Tampilkan daftar perintah
	@echo "Perintah yang tersedia:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  make %-12s %s\n", $$1, $$2}'

install:  ## Pasang dependensi
	python -m pip install --upgrade pip
	pip install -r requirements.txt

run:  ## Jalankan server pengembangan (auto-reload)
	python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

serve:  ## Jalankan server tanpa auto-reload
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

test:  ## Jalankan seluruh test
	pytest -v

clean:  ## Hapus cache dan database lokal
	python tasks.py clean