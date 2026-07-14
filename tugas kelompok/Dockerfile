# sna-icc-toolkit — image untuk menjalankan seluruh pipeline (tests + report assets)
FROM python:3.11-slim

# Bahasa/locale agar output Bahasa Indonesia (UTF-8) rapi
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLBACKEND=Agg \
    LANG=C.UTF-8

WORKDIR /app

# Dependensi sistem minimal (matplotlib butuh libgomp untuk beberapa backend numerik)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install dependensi Python lebih dulu (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin kode
COPY . .

# Default: jalankan pytest lalu generate semua aset laporan.
# (E6/GDS otomatis dilewati dengan anggun bila Neo4j belum siap.)
CMD ["bash", "-lc", "python -m pytest -q && python experiments/make_report_assets.py --all"]
