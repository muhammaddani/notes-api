# Dockerfile untuk Notes API
FROM python:3.12-slim

# Jangan tulis .pyc, dan pastikan output log langsung muncul.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Pasang dependensi lebih dulu agar lapisan ini ter-cache.
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Salin kode aplikasi.
COPY app ./app

# Jalankan sebagai pengguna biasa untuk keamanan.
RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000

# Healthcheck bawaan agar orkestrator tahu status container.
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]