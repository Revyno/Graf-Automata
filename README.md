# Repositori Graf dan Otomata

Repositori ini berisi kumpulan tugas, praktikum, dan proyek akhir untuk mata kuliah **Graf dan Otomata**. Folder-folder di dalam repositori ini terbagi berdasarkan minggu perkuliahan, tugas kelompok, dan proyek Ujian Akhir Semester (UAS).

Berikut adalah panduan lengkap mengenai struktur folder, cara instalasi, dan cara menjalankan setiap program.

---

## 📂 Struktur Direktori

### 1. `week 1/` (Tugas C++)
Folder ini berisi implementasi dasar struktur data graf dan automata menggunakan bahasa pemrograman C++.
- **Isi File:** `tugas1_graf_automata.cpp`, `tugas1_soal_a.cpp` s.d. `tugas1_soal_d.cpp`.
- **Persyaratan:** Compiler C++ (seperti `g++` atau MinGW).
- **Cara Menjalankan:**
  1. Buka terminal/Command Prompt dan arahkan ke folder `week 1`.
  2. Compile file C++ yang ingin dijalankan:
     ```bash
     g++ tugas1_soal_a.cpp -o tugas1_soal_a
     ```
  3. Jalankan hasil kompilasinya:
     - **Windows:** `.\tugas1_soal_a.exe`
     - **Mac/Linux:** `./tugas1_soal_a`

### 2. `week 2/` (Tugas Python)
Berisi script awal eksplorasi graf menggunakan Python.
- **Isi File:** `tugas2.py`
- **Cara Menjalankan:**
  1. Arahkan terminal ke folder `week 2`.
  2. Jalankan perintah: `python tugas2.py`

### 3. `tugas kelompok/` (Proyek Utama Python & Docker)
Folder ini berisi proyek toolkit *Incremental Closeness Centrality* (ICC) dari scratch, eksperimen jejaring sosial, dan pembuatan aset pelaporan otomatis.
- **Kebutuhan:** Python 3.8+ atau Docker Desktop.
- **Cara Menjalankan via Docker (Paling Praktis):**
  1. Pastikan Docker Desktop berjalan.
  2. Buka terminal dan masuk ke folder `tugas kelompok`: `cd "tugas kelompok"`
  3. Jalankan:
     ```bash
     docker compose up --build toolkit
     ```
  4. Hasil berupa tabel (CSV) dan grafik (PNG) akan otomatis masuk ke folder `tugas kelompok/outputs/`.
- **Cara Menjalankan via Python Lokal:**
  1. Masuk ke folder `tugas kelompok`.
  2. Buat *Virtual Environment*: `python -m venv .venv`
  3. Aktifkan venv: `.\.venv\Scripts\activate` (Windows)
  4. Install library: `pip install -r requirements.txt`
  5. Eksekusi program utama: `python experiments/make_report_assets.py --all`

### 4. `uas/` (Proyek Neo4j Jaringan Komputer)
Folder ini berisi skenario manajemen infrastruktur *Jaringan Komputer* menggunakan Graph Database Neo4j dan interaksi script Python ke database Neo4j.
- **Isi File:** `docker-compose.yml`, `neo4j_jaringan_komputer.py`.
- **Cara Menjalankan:**
  1. Buka terminal, masuk ke direktori `uas`.
  2. Nyalakan server database Neo4j menggunakan Docker Compose:
     ```bash
     docker compose up -d
     ```
     *(Server Neo4j akan berjalan di latar belakang pada localhost:7474)*
  3. Jalankan script Python-nya (pastikan sudah install *library* Neo4j untuk Python):
     ```bash
     pip install neo4j
     python neo4j_jaringan_komputer.py
     ```

### 5. `uas 2/` (Proyek Simulasi Graf & Cypher Neo4j)
Proyek eksperimen lanjutan yang berhubungan dengan kueri Cypher Neo4j, pengembangan Framework SNA, serta simulasi logika Python.
- **Isi File:** 
  - `simulasi.py` dan `simulasi_cepat.py` (Script Python)
  - `artikel_cypher4.md` dan `pengembangan_framework_sna.md` (Dokumentasi/Artikel).
  - `hasil_simulasi.txt` (Log hasil eksekusi).
- **Cara Menjalankan Simulasi:**
  1. Masuk ke terminal dan arahkan ke direktori `uas 2`.
  2. Untuk menjalankan simulasi secara utuh:
     ```bash
     python simulasi.py
     ```
  3. Untuk menjalankan versi simulasi cepat:
     ```bash
     python simulasi_cepat.py
     ```

---

## 🛠 Instalasi General Lingkungan (Global)

Jika Anda ingin menjalankan seluruh skrip Python secara lokal tanpa repot bolak-balik menginstall dependensi, disarankan:

1. Unduh dan Install **Python 3.10+**.
2. Unduh dan Install **Docker Desktop** (Sangat membantu untuk proyek `uas` dan `tugas kelompok`).
3. Di terminal/command prompt utama (root folder proyek), Anda bisa mengatur satu *Virtual Environment* secara global, walau sangat disarankan membuat *Virtual Environment* terpisah per folder proyek yang cukup besar (misalnya di folder `tugas kelompok`).
