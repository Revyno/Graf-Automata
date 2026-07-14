# PRD-1 — Toolkit Python: Incremental Closeness Centrality + Dataset SNA

**Kode Proyek:** `sna-icc-toolkit`
**Versi:** 1.0
**Tanggal:** 12 Juli 2026
**Pemilik:** Revellio — Teknik Informatika ITATS
**Konteks:** Memenuhi requirement Bu Dian poin (1) "Cari lib Python untuk incremental closeness centrality" dan poin (2) "Dataset".
**Relasi dokumen:** Semua artefak keluaran PRD ini **wajib** dikonsumsi oleh **PRD-2 (Modul Praktikum Word)**. Nama file output di sini = nama file yang ditempel di kotak screenshot/tabel modul Word.

---

## 1. Latar Belakang & Masalah

Closeness Centrality (CC) eksak butuh N kali BFS → kompleksitas **O(N·(N+M))**. Pada graf dinamis (edge sering ditambah/dihapus), menghitung ulang dari nol tiap perubahan tidak praktis.

Paper acuan (Sarıyüce, Saule, Kaya, Çatalyürek — *Incremental closeness centrality in distributed memory*, Parallel Computing 47, 2015) menawarkan 3 teknik utama yang akan **diimplementasikan ulang di Python**:

| Teknik | Inti Ide | Efek |
|---|---|---|
| **Level-based Work Filtering** | Teorema 2.1: `cc[s]` tidak berubah jika `\|d(s,u) − d(s,v)\| ≤ 1` | >80% SSSP bisa dilewati |
| **Special-Vertex Utilization (BCD)** | Hanya update simpul dalam biconnected component yang memuat edge (u,v); simpul lain diperbaiki lewat *representative* (articulation vertex) | Menekan jumlah SSSP |
| **Identical Vertices** | Simpul dengan tetangga identik punya CC identik → cukup 1 SSSP per kelas | Menekan jumlah SSSP |

**Masalah utama:** **Tidak ada library Python siap pakai** untuk incremental closeness centrality. Temuan survei:

| Library | Closeness? | Incremental/Dinamis? | Verdict |
|---|---|---|---|
| **NetworkX** | ✅ `nx.closeness_centrality` | ❌ full recompute | Baseline / ground truth |
| **igraph (python-igraph)** | ✅ `Graph.closeness()` (C core) | ❌ full recompute | Baseline cepat |
| **graph-tool** | ✅ | ❌ | Baseline cepat, instalasi berat |
| **cuGraph (RAPIDS)** | ⚠️ | ❌ | Butuh GPU |
| **Neo4j GDS** | ✅ `gds.closeness` | ❌ (harus re-project graph) | Untuk PRD-2 / visualisasi |
| **STREAMER (C++/MPI)** | ✅ | ✅ | Bukan Python, tidak dapat dipakai langsung |

> **Kesimpulan PRD ini:** Karena lib Python incremental CC **tidak tersedia**, kita **membangun sendiri** package bernama **`icc`** (Incremental Closeness Centrality) di atas NetworkX, lalu memvalidasinya terhadap NetworkX sebagai ground truth. Ini justru menjadi **kontribusi/novelty** untuk skripsi/proposal SNA.

---

## 2. Tujuan Produk

| ID | Tujuan | Kriteria Sukses (Terukur) |
|---|---|---|
| G1 | Package Python `icc` yang menghitung CC eksak & incremental | Fungsi `ExactCC`, `IncrementalCC` berjalan tanpa error |
| G2 | Korektnes 100% | Nilai `IncrementalCC` == `nx.closeness_centrality` (toleransi 1e-9) pada ≥100 skenario acak |
| G3 | Speedup terukur | Rata-rata **≥5× lebih cepat** dari full recompute pada graf ≥5.000 simpul, edge-change ≤10% |
| G4 | Landmark approximation | Korelasi Pearson **>0.95** vs eksak dengan L = 5% N |
| G5 | Dataset siap pakai | Minimal 4 dataset (2 riil + 2 sintetik) dalam format `nodes.csv` & `edges.csv` |
| G6 | Output siap tempel ke Word | 6 tabel CSV + 5 gambar PNG dengan penamaan baku (lihat §7) |
| G7 | Export ke Neo4j | Semua dataset punya CSV kompatibel `LOAD CSV` untuk PRD-2 |

---

## 3. Non-Tujuan (Out of Scope)

- Tidak ada implementasi distributed memory / MPI (STREAMER pakai DataCutter — di luar cakupan).
- Tidak ada graf berbobot & berarah pada iterasi-1 (fokus: **undirected, unweighted**).
- Tidak ada betweenness centrality (kecuali sebagai pembanding via NetworkX).
- Tidak ada GUI/web app. CLI + notebook saja.

---

## 4. Bahasa & Stack Teknologi

| Komponen | Pilihan | Alasan |
|---|---|---|
| **Bahasa** | **Python 3.11+** | Ekosistem SNA terlengkap, wajib per requirement |
| Struktur graf | `networkx >= 3.2` | API graf standar, ground truth CC |
| Numerik | `numpy`, `scipy` | Array distance, sparse matrix (SpMM co-BFS) |
| Akselerasi (opsional) | `numba` (JIT) **atau** `python-igraph` | Percepat BFS loop; igraph untuk baseline cepat |
| Statistik | `scipy.stats` (pearsonr, spearmanr, wilcoxon) | Uji H1 & H2 |
| Tabel & I/O | `pandas` | Export CSV yang ditempel ke Word |
| Grafik | `matplotlib` | PNG untuk kotak gambar di modul Word |
| Neo4j bridge | `neo4j` (official driver) + `graphdatascience` | Jembatan ke PRD-2 |
| Testing | `pytest`, `pytest-benchmark` | Validasi korektnes & benchmark |
| Env | `venv` / `conda`, `requirements.txt` | Reprodusibilitas |

### `requirements.txt`
```
networkx>=3.2
numpy>=1.26
scipy>=1.11
pandas>=2.1
matplotlib>=3.8
python-igraph>=0.11
numba>=0.59
neo4j>=5.20
graphdatascience>=1.10
pytest>=8.0
pytest-benchmark>=4.0
tqdm>=4.66
```

---

## 5. Arsitektur Package

```
sna-icc-toolkit/
├── requirements.txt
├── README.md
├── icc/                          # ← package inti (novelty)
│   ├── __init__.py
│   ├── graph.py                  # wrapper Graph + adjacency CSR
│   ├── exact.py                  # ExactCC  — BFS dari tiap simpul (baseline)
│   ├── incremental.py            # IncrementalCC — level filter + BCD + identical
│   ├── approx.py                 # LandmarkCC — landmark-based approximation
│   ├── filters.py                # level_based_filter(), find_identical_vertices()
│   ├── bcd.py                    # biconnected_decomposition(), representatives()
│   └── metrics.py                # pearson, spearman, MAPE, speedup
├── datasets/
│   ├── loader.py                 # load_dataset(name) -> (G, meta)
│   ├── generators.py             # BA, ER, dynamic edge-turnover
│   ├── to_neo4j_csv.py           # export nodes.csv + edges.csv (LOAD CSV ready)
│   └── raw/                      # dataset mentah
├── experiments/
│   ├── exp1_correctness.py       # H0: incremental == exact
│   ├── exp2_speedup.py           # H1: speedup ≥5x
│   ├── exp3_landmark.py          # H2: Pearson > 0.95
│   ├── exp4_propagation.py       # H4: closeness vs degree (Independent Cascade)
│   └── make_report_assets.py     # ← generator SEMUA output untuk Word (PRD-2)
├── outputs/                      # ← FOLDER YANG DITEMPEL KE WORD
│   ├── tables/*.csv
│   └── figures/*.png
└── tests/
    ├── test_exact.py
    ├── test_incremental.py
    └── test_approx.py
```

---

## 6. Spesifikasi Fungsional (Modul per Modul)

### 6.1 `icc/exact.py` — ExactCC (baseline)

**Definisi (ikut paper):**
```
far[u] = Σ_{v ∈ V, d(u,v) ≠ ∞} d(u,v)
cc[u]  = |V| / far[u]      (cc[u] = 0 jika u terisolasi)
```

**API:**
```python
class ExactCC:
    def __init__(self, G: nx.Graph): ...
    def compute(self) -> dict[Any, float]:
        """BFS dari setiap simpul. O(N(N+M))."""
    def compute_single(self, s) -> float:
        """SSSP tunggal dari s → cc[s]."""
```
**Acceptance:** `ExactCC(G).compute()` ≈ `nx.closeness_centrality(G, wf_improved=False)` (skala N/far vs (N−1)/far — dokumentasikan konversinya).

---

### 6.2 `icc/filters.py` — Level-Based Work Filtering ⭐ (inti novelty)

**Teorema 2.1 (Sarıyüce et al.):** setelah insert edge (u,v),
`cc[s] tetap ⟺ |d_G(s,u) − d_G(s,v)| ≤ 1`

**API:**
```python
def level_based_filter(G, u, v) -> set:
    """
    1. BFS dari u  -> du
    2. BFS dari v  -> dv
    3. return {s | abs(du[s] - dv[s]) > 1}   # HANYA simpul ini yang perlu SSSP ulang
    Biaya: 2 BFS = O(N+M), jauh lebih murah dari N BFS.
    """

def find_identical_vertices(G) -> list[set]:
    """
    type-I : Γ(u) == Γ(v)
    type-II: {u} ∪ Γ(u) == {v} ∪ Γ(v)
    Hash-based, O(N+M). Simpul dalam satu set punya cc identik.
    """
```
**Acceptance:** pada dataset scale-free (BA), rata-rata `|affectation zone| < 20% × N` — mereplikasi klaim paper (>80% SSSP dihindari).

---

### 6.3 `icc/bcd.py` — Special-Vertex Utilization

```python
def biconnected_decomposition(G) -> dict[edge, int]   # Π(e) = component id
def articulation_vertices(G) -> set
def representatives(G, Vcid, Acid) -> dict            # rep: V -> Vcid ∪ {None}
def fix_outside_component(far, far_new, rep) -> dict
    """far'[x] = far[x] + far'[rep(x)] − far[rep(x)]  untuk x ∉ Vcid"""
```
Boleh memakai `nx.biconnected_components()` dan `nx.articulation_points()` (O(N+M), Hopcroft–Tarjan) — tidak perlu implementasi ulang.

---

### 6.4 `icc/incremental.py` — IncrementalCC ⭐ (deliverable utama)

```python
class IncrementalCC:
    def __init__(self, G: nx.Graph):
        self.cc  = ExactCC(G).compute()   # bootstrap t=0
        self.far = ...
        self._bcd = biconnected_decomposition(G)
        self._identical = find_identical_vertices(G)

    def insert_edge(self, u, v) -> dict:
        """
        1. affected = level_based_filter(G, u, v)
        2. affected ∩= vertices in BCD(u,v)          # special-vertex
        3. affected = 1 representative per identical-set
        4. G.add_edge(u,v); untuk s in affected: cc[s] = SSSP(G, s)
        5. propagate ke identical-set + articulation representatives
        6. return {'updated': len(affected), 'skipped': N - len(affected)}
        """

    def delete_edge(self, u, v) -> dict:   # filter yang sama, arah terbalik
    def stream(self, events: list[tuple]) -> pd.DataFrame:
        """events = [(t, 'add'|'del', u, v), ...] → log per event"""
    def scores(self) -> dict
```

**Log per event (dipakai untuk tabel Word):**
`t, operasi, u, v, jumlah_simpul_terdampak, jumlah_SSSP_dihindari, waktu_incremental_ms, waktu_full_recompute_ms, speedup`

---

### 6.5 `icc/approx.py` — Landmark Approximation

```python
class LandmarkCC:
    def __init__(self, G, ratio=0.05, strategy=(0.7, 0.3)):
        """70% landmark = degree tertinggi, 30% = acak (anti-bias)."""
    def compute(self) -> dict:
        """L kali BFS saja. Estimasi cc_hat[u] dengan faktor koreksi (N-1)/L."""
```
**Acceptance (H2):** `pearsonr(cc_hat, cc_exact).statistic > 0.95` dan `MAPE < 5%` pada simpul di atas persentil-75.

---

### 6.6 `icc/metrics.py`

```python
def pearson(a, b), spearman(a, b), mape(a, b)
def speedup(t_full, t_incr) -> float
def topk_overlap(a, b, k=10) -> float       # kecocokan top-10 influencer
```

---

## 7. Dataset (Requirement Poin 2) 📦

### 7.1 Daftar Dataset Wajib

| # | Nama | Jenis | N | M | Sumber / Cara Dapat | Dipakai di Modul Word |
|---|---|---|---|---|---|---|
| D1 | **Zachary Karate Club** | Riil, kecil | 34 | 78 | `nx.karate_club_graph()` | Pertemuan 1 & 3 (contoh manual) |
| D2 | **Les Misérables** | Riil, kecil | 77 | 254 | `nx.les_miserables_graph()` | Pertemuan 3 (komunitas) |
| D3 | **Twitter Retweet Isu Lingkungan** | Riil/simulatif | 100 | 300 | Dibangkitkan `generators.py` sesuai brief Bu Dian; skema mirip data Twitter | **Pertemuan 4 (Studi Kasus)** ⭐ |
| D4 | **Co-authorship Network** | Riil | 30 | 50 | Generator + label penulis | Pertemuan 3 (Latihan 3) |
| D5 | **Barabási–Albert (sintetik)** | Scale-free | 1K / 5K / 10K | m=3 | `nx.barabasi_albert_graph` | Eksperimen speedup (H1) |
| D6 | **Erdős–Rényi (sintetik)** | Acak | 1K / 5K / 10K | p=0.001 | `nx.erdos_renyi_graph` | Eksperimen speedup (H1) |
| D7 | **Dynamic Edge-Turnover** | Dinamis | 5.000 | ±5%/step | `generators.dynamic_stream()` | Eksperimen incremental (H1) |
| D8 | *(Opsional)* SNAP `ego-Facebook` | Riil besar | 4.039 | 88.234 | snap.stanford.edu/data | Uji skala |

> **Catatan penting:** Twitter API sudah berbayar/dibatasi. **Mitigasi:** D3 dibangkitkan secara sintetik dengan properti statistik mirip retweet-network (power-law degree, beberapa hub influencer, 2 komunitas pro/kontra) — cukup untuk tujuan praktikum dan dapat diganti data riil di kemudian hari tanpa mengubah kode.

### 7.2 Format Baku CSV (WAJIB — dipakai `LOAD CSV` di Word)

**`<dataset>_nodes.csv`**
```csv
id,name,label,followers,role,community
1,@ecoWarrior,Person,15200,influencer,pro
2,@greenPeace_id,Person,88000,organisasi,pro
```

**`<dataset>_edges.csv`**
```csv
source,target,type,weight,timestamp
1,2,RETWEET,1,2026-03-01T08:12:00
2,5,MENTION,1,2026-03-01T09:40:00
```

**`<dataset>_stream.csv`** (khusus graf dinamis)
```csv
t,operation,source,target
1,add,12,45
2,del,7,19
```

### 7.3 `datasets/to_neo4j_csv.py`
Menulis CSV ke `outputs/neo4j_import/` yang langsung bisa dipakai query di modul Word:
```cypher
LOAD CSV WITH HEADERS FROM 'file:///twitter_nodes.csv' AS row
MERGE (p:Person {id: toInteger(row.id)})
SET p.name = row.name, p.followers = toInteger(row.followers), p.role = row.role;
```

---

## 8. Eksperimen & Hipotesis (untuk BAB Analisis di Word)

| Exp | Hipotesis | Prosedur | Output |
|---|---|---|---|
| **E1** | H0: `IncrementalCC == ExactCC` | 100 skenario insert/delete acak pada D1, D2, D5(1K) | `tabel_1_validasi_korektnes.csv` |
| **E2** | H1: speedup ≥5× | 30 kali stream pada D7 dengan change-rate 2%, 5%, 10%; uji **Wilcoxon** α=0.05 | `tabel_2_speedup.csv`, `gambar_2_boxplot_speedup.png` |
| **E3** | H2: Pearson >0.95 | LandmarkCC (L=5%N) vs ExactCC pada D5(10K) | `tabel_3_akurasi_landmark.csv`, `gambar_3_scatter_landmark.png` |
| **E4** | H3: filter menghemat SSSP | Ukur rasio `|affectation zone| / N` per insert di D5, D6 | `tabel_4_efisiensi_filter.csv`, `gambar_4_histogram_filter.png` |
| **E5** | H4: closeness > degree untuk propagasi | Independent Cascade (p=0.3, 10 iterasi) dari top-closeness vs top-degree di D3; uji **Mann–Whitney** | `tabel_5_propagasi.csv`, `gambar_5_kurva_propagasi.png` |
| **E6** | Konsistensi Python ↔ Neo4j GDS | Bandingkan `icc.ExactCC` vs `gds.closeness.stream` di D3 | `tabel_6_perbandingan_gds.csv` |

---

## 9. 🔗 KONTRAK OUTPUT (Interface ke PRD-2) — **BAGIAN PALING PENTING**

Script `experiments/make_report_assets.py` **harus** menghasilkan file dengan **nama persis** berikut. PRD-2 sudah menyediakan slot/kotak untuk masing-masing.

### 9.1 Tabel (CSV → di-paste sebagai tabel Word)

| File | Kolom | Ditempel di Modul Word |
|---|---|---|
| `tabel_1_validasi_korektnes.csv` | `skenario, N, M, operasi, max_selisih, status` | Lampiran A.1 |
| `tabel_2_speedup.csv` | `change_rate, t_full_ms, t_incr_ms, speedup, sssp_dihindari_persen` | Lampiran A.2 |
| `tabel_3_akurasi_landmark.csv` | `N, L, pearson, spearman, mape_persen, top10_overlap` | Lampiran A.3 |
| `tabel_4_efisiensi_filter.csv` | `dataset, N, rata_affectation_zone, persen_sssp_dihindari` | Lampiran A.4 |
| `tabel_5_propagasi.csv` | `sumber, metrik, langkah_ke_90_persen, coverage_5_langkah` | Pertemuan 4 §4.4 |
| `tabel_6_perbandingan_gds.csv` | `node, cc_python, cc_neo4j_gds, selisih` | Pertemuan 3 §3.1.3 |
| `tabel_7_top10_influencer.csv` | `rank, username, degree, closeness, betweenness, community` | **Pertemuan 4 §4.4.1** ⭐ |

### 9.2 Gambar (PNG 300 dpi, ukuran ≤ 15 cm lebar → muat kolom Word)

| File | Isi | Kotak di Modul Word |
|---|---|---|
| `gambar_1_visualisasi_graf_d3.png` | Graf D3 diwarnai per komunitas, ukuran node ∝ closeness | Pertemuan 4 §4.3.1 |
| `gambar_2_boxplot_speedup.png` | Box-plot incremental vs full recompute | Lampiran B |
| `gambar_3_scatter_landmark.png` | Scatter cc_estimasi vs cc_eksak + garis y=x | Lampiran B |
| `gambar_4_histogram_filter.png` | Histogram ukuran affectation zone | Lampiran B |
| `gambar_5_kurva_propagasi.png` | Kurva coverage vs langkah (closeness vs degree) | Pertemuan 4 §4.4.2 |
| `gambar_6_evolusi_cc.png` | Evolusi CC 4 simpul teratas sepanjang stream (meniru Fig.13 paper) | Pertemuan 4 §4.5 |

### 9.3 Cuplikan Output Terminal (di-paste ke kotak kode Word)

`make_report_assets.py` juga menulis `outputs/console_log.txt` berisi output terformat, contoh:
```
=== IncrementalCC — Stream Log (dataset: twitter_retweet, N=100, M=300) ===
 t  op   edge      terdampak  dihindari   t_incr(ms)  t_full(ms)  speedup
 1  add  (12,45)          18         82        3.41       21.07     6.18x
 2  add  (7,33)            9         91        1.88       20.94    11.14x
 3  del  (2,19)           24         76        4.62       21.33     4.62x
-----------------------------------------------------------------------
 Rata-rata speedup: 7.31x   |   SSSP dihindari: 83.0%
```

---

## 10. CLI

```bash
python -m icc.cli exact      --dataset twitter_retweet
python -m icc.cli incremental --dataset dynamic_5k --stream stream.csv
python -m icc.cli approx     --dataset ba_10k --ratio 0.05
python -m icc.cli export-neo4j --dataset twitter_retweet --out outputs/neo4j_import/
python experiments/make_report_assets.py --all      # ← generate SEMUA aset untuk Word
```

---

## 11. Rencana Kerja

| Fase | Durasi | Deliverable |
|---|---|---|
| F1 — Setup + `ExactCC` + loader dataset | 3 hari | `icc/exact.py`, `datasets/` |
| F2 — `filters.py` + `bcd.py` | 4 hari | Level filter tervalidasi |
| F3 — `IncrementalCC` | 5 hari | Insert/delete + stream |
| F4 — `LandmarkCC` + `metrics.py` | 3 hari | Approx + statistik |
| F5 — Eksperimen E1–E6 | 4 hari | Semua tabel & gambar |
| F6 — `make_report_assets.py` + export Neo4j | 2 hari | `outputs/` lengkap |
| F7 — Tempel ke Word (PRD-2) | 3 hari | Modul final |

---

## 12. Risiko & Mitigasi

| Risiko | Mitigasi |
|---|---|
| Python murni terlalu lambat untuk N ≥ 10K | Pakai `numba @njit` pada BFS; atau delegasikan BFS ke `python-igraph` (C core) |
| Delete-edge dapat memecah komponen (CC jadi 0) | Cek konektivitas komponen sebelum update; fallback full recompute jika komponen pecah |
| Affectation zone terlalu besar (graf padat) | Heuristik: jika `K > 0.3N` → langsung full recompute (dokumentasikan sebagai *fallback*) |
| Dataset Twitter riil tak tersedia (API berbayar) | D3 sintetik berproperti statistik serupa (sudah jadi rencana utama) |
| Neo4j GDS beda formula (`(N−1)/far` vs `N/far`) | Normalisasi ke skala yang sama di `metrics.py`; dokumentasikan di §3.1.3 modul |

---

## 13. Definition of Done

- [ ] `pytest` hijau semua (≥15 test).
- [ ] E1 lolos: selisih max < 1e-9 di 100 skenario.
- [ ] E2 lolos: rata-rata speedup ≥ 5×, p-value Wilcoxon < 0.05.
- [ ] E3 lolos: Pearson > 0.95.
- [ ] 7 tabel CSV + 6 gambar PNG ada di `outputs/` dengan **nama persis** sesuai §9.
- [ ] `outputs/neo4j_import/*.csv` siap dipakai `LOAD CSV` di PRD-2.
- [ ] `README.md` berisi cara reproduksi 1 perintah.
