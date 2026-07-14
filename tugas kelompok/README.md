# sna-icc-toolkit — Incremental Closeness Centrality (PRD-1)

Toolkit Python yang **membangun sendiri** library *Incremental Closeness
Centrality* (ICC) di atas NetworkX, karena tidak ada library Python siap-pakai
untuk closeness centrality incremental (lihat PRD-1 §1). Ini implementasi ulang
tiga teknik dari paper **Sarıyüce, Saule, Kaya & Çatalyürek**, *Incremental
closeness centrality in distributed memory* (Parallel Computing 47, 2015):

| Teknik | Modul | Efek |
|---|---|---|
| **Level-Based Work Filtering** (Teorema 2.1) | `icc/filters.py` | >80% SSSP dilewati |
| **Special-Vertex Utilization (BCD)** | `icc/bcd.py` | menekan jumlah SSSP |
| **Identical Vertices** | `icc/filters.py` | 1 SSSP per kelas |

Semua hasil divalidasi terhadap `networkx` sebagai **ground truth**.

---

## Reproduksi 1 perintah

### Opsi A — Docker (disarankan)

```bash
# Jalankan tests + generate SEMUA aset laporan ke ./outputs
docker compose up --build toolkit
```

Selesai — periksa folder `outputs/` (tabel CSV + gambar PNG + console log).

Untuk mengaktifkan perbandingan Neo4j GDS (Eksperimen E6 / tabel_6):

```bash
docker compose up -d neo4j                 # nyalakan Neo4j + APOC + GDS
docker compose run --rm toolkit \
    python experiments/make_report_assets.py --all
```

### Opsi B — Python lokal

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -q                                    # ≥15 test, harus hijau
python experiments/make_report_assets.py --all   # generate outputs/
```

Mode cepat (ukuran graf lebih kecil, selesai < 1 menit):

```bash
python experiments/make_report_assets.py --fast --skip-gds
```

---

## Struktur

```
sna-icc-toolkit/
├── icc/                    # package inti (novelty)
│   ├── graph.py            # FastGraph + BFS ber-indeks integer
│   ├── exact.py            # ExactCC (baseline / ground truth)
│   ├── filters.py          # level_based_filter, find_identical_vertices
│   ├── bcd.py              # biconnected decomposition + representatives
│   ├── incremental.py      # IncrementalCC  ← deliverable utama
│   ├── approx.py           # LandmarkCC (approximation)
│   ├── metrics.py          # pearson/spearman/mape/speedup/wilcoxon/...
│   └── cli.py              # antarmuka CLI (python -m icc.cli ...)
├── datasets/
│   ├── loader.py           # load_dataset(name) -> (G, meta)
│   ├── generators.py       # BA, ER, twitter_retweet (D3), coauthor, dynamic
│   └── to_neo4j_csv.py     # export nodes/edges/stream CSV (LOAD CSV ready)
├── experiments/
│   ├── exp1_correctness.py # E1 (H0) korektnes == exact
│   ├── exp2_speedup.py     # E2 (H1) speedup + E4 (H3) efisiensi filter + evolusi CC
│   ├── exp3_landmark.py    # E3 (H2) akurasi landmark
│   ├── exp4_propagation.py # E5 (H4) Independent Cascade + top-10 + viz D3
│   └── make_report_assets.py  # generator SEMUA output untuk Word
├── outputs/                # ← FOLDER YANG DITEMPEL KE WORD (dibuat otomatis)
│   ├── tables/*.csv        # tabel_1 ... tabel_7
│   ├── figures/*.png       # gambar_1 ... gambar_6
│   ├── neo4j_import/*.csv  # LOAD CSV-ready
│   └── console_log.txt
├── tests/                  # pytest (test_exact / test_incremental / test_approx)
├── Dockerfile · docker-compose.yml · requirements.txt
```

---

## Contoh CLI

```bash
python -m icc.cli datasets                                  # daftar dataset
python -m icc.cli exact       --dataset twitter_retweet     # CC eksak + top-10
python -m icc.cli incremental --dataset dynamic_5000 --steps 15 --churn 0.05
python -m icc.cli approx      --dataset ba_5000 --ratio 0.05
python -m icc.cli export-neo4j --dataset twitter_retweet --out outputs/neo4j_import
```

---

## Definisi Closeness & konversi NetworkX

Mengikuti paper:

```
far[u] = Σ_{v: d(u,v)≠∞} d(u,v)
cc[u]  = |V| / far[u]           (0 bila u terisolasi)
```

`nx.closeness_centrality(G, wf_improved=False)` memakai skala `R/far`
(R = jumlah node terjangkau selain diri). Konversi:

```
cc_nx[u] = (R_u / |V|) · cc_icc[u]      → untuk graf terhubung: ((N−1)/N)·cc_icc[u]
```

Helper: `icc.exact.to_networkx_scale(cc, G)`. Neo4j GDS memakai skala yang sama
dengan NetworkX, sehingga `tabel_6` membandingkan `cc_python` (skala nx) vs GDS.

---

## Dataset

| Nama loader | Ket. |
|---|---|
| `karate` | Zachary Karate Club (D1) |
| `les_mis` | Les Misérables (D2) |
| `twitter_retweet` | Retweet isu lingkungan sintetik, 2 komunitas (D3) ⭐ |
| `coauthor` | Co-authorship (D4) |
| `ba_1000` / `ba_5000` / `ba_10000` | Barabási–Albert (D5) |
| `er_1000` / `er_5000` / `er_10000` | Erdős–Rényi (D6) |
| `dynamic_5000` | basis graf dinamis (D7) |

> Catatan: D3 dibangkitkan sintetik (Twitter API berbayar). Propertinya mirip
> retweet-network riil (degree power-law, hub influencer, komunitas pro/kontra)
> dan dapat diganti data riil tanpa mengubah kode.

---

## Kontrak output (interface ke PRD-2)

`make_report_assets.py` menghasilkan **tepat** nama file berikut di `outputs/`:

Tabel: `tabel_1_validasi_korektnes.csv` … `tabel_7_top10_influencer.csv`
Gambar: `gambar_1_visualisasi_graf_d3.png` … `gambar_6_evolusi_cc.png`
Lainnya: `console_log.txt`, `neo4j_import/*.csv`, `neo4j_import/*_load.cypher`

Lihat PRD-1 §9 untuk pemetaan tiap file ke slot di modul Word.
