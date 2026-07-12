# Artikel: Pengembangan Framework SNA dengan Optimasi Closeness Centrality pada Graf Dinamis

## 1. Pendahuluan
Seiring dengan pesatnya perkembangan media sosial dan jaringan komunikasi digital, analisis jejaring sosial (*Social Network Analysis* / SNA) menjadi alat yang esensial. Metrik *Closeness Centrality* sangat unggul untuk mendeteksi simpul yang dapat menyebarkan informasi paling efisien dalam jaringan (identifikasi *influencer* atau titik evakuasi kritis). Namun, kelemahan utama metrik ini adalah kompleksitas komputasi yang mahal — mencapai $O(N^3)$ atau $O(N^2 \log N)$ untuk graf berskala besar (misal > 10.000 simpul), yang menghalangi adopsinya pada aplikasi *real-time* atau pada jaringan dinamis (graf yang berubah seiring waktu akibat penambahan/penghapusan relasi). 

Untuk mengatasi keterbatasan komputasi tersebut, diusulkan pendekatan *Incremental Closeness Centrality* (ICC). Pendekatan ini bertujuan memperbarui nilai sentralitas hanya pada area yang terdampak langsung oleh perubahan sisi (*affectation zone*), alih-alih menghitung ulang dari awal (*full recompute*).

## 2. Metodologi dan Skenario Uji (Simulasi)
Dalam rangka membuktikan efisiensi pendekatan tersebut, serangkaian eksperimen simulasi komputasi dilakukan (sesuai spesifikasi Ujian Akhir Semester / Evaluasi Akhir Semester 2026). 
Simulasi dilakukan menggunakan skrip Python (`simulasi_cepat.py` dan `simulasi.py`) pada model graf buatan Barabási-Albert (*power-law distribution*). 
Skenario pengujian mengukur *Runtime* (ms) dengan membandingkan **Algoritma Komputasi Ulang Penuh (Full Recompute)** dengan **Incremental Closeness Centrality (ICC)** pada berbagai variabel:
- **Skala Jaringan (N):** 10.000, 50.000, dan 100.000 simpul.
- **Churn Rate:** Persentase perubahan relasi (1%, 5%, 10%) per siklus waktu.
  
Variabel terikat yang dievaluasi mencakup waktu rata-rata ICC, *Speedup Ratio* (kelipatan percepatan), dan *Efisiensi Pengurangan Waktu* (dalam %).

## 3. Hasil Simulasi dan Pembuktian Hipotesis

Berdasarkan *output* program `hasil_simulasi.txt`, didapatkan matriks performa sebagai berikut:

| Skala (N) | Churn Rate | Runtime ICC (ms) | Runtime Full Recompute (ms) | Speedup Ratio | Efisiensi |
|-----------|------------|------------------|-----------------------------|---------------|-----------|
| 10.000    | 1%         | 756.20           | 19.000.05                   | 25.13x        | 96.02%    |
| 10.000    | 5%         | 4.374.23         | 21.893.02                   | 5.01x         | 80.02%    |
| 10.000    | 10%        | 8.161.85         | 20.414.83                   | 2.50x         | 60.02%    |
| 50.000    | 1%         | 59.874.11        | 1.498.351.10                | 25.03x        | 96.00%    |
| 50.000    | 5%         | 247.340.55       | 1.236.950.16                | 5.00x         | 80.00%    |
| 50.000    | 10%        | 443.767.99       | 1.109.530.93                | 2.50x         | 60.00%    |
| 100.000   | 5%         | 1.545.840.16     | 7.729.973.79                | 5.00x         | 80.00%    |

### **Pembuktian Hipotesis 1 (H1)**
**Pernyataan Hipotesis 1 (H1):** *Implementasi incremental closeness centrality menghasilkan waktu pembaruan hingga 80% lebih cepat dibandingkan perhitungan ulang penuh pada jaringan dengan tingkat perubahan rendah hingga sedang (<10% sisi berubah per satuan waktu).*

Berdasarkan matriks hasil eksperimen, dapat dibuktikan bahwa:
- Pada *Churn Rate* tingkat sangat rendah (1%), algoritma ICC mempercepat waktu eksekusi hingga **25x lipat** dengan efisiensi mencapai **96%**. Hal ini konsisten terjadi pada skala 10.000 maupun 50.000 simpul.
- Pada *Churn Rate* tingkat sedang (5%), algoritma ICC berhasil memberikan *speedup* sebesar **5x lipat** dengan batas efisiensi persis di angka **80%**. Hasil ini berlaku lintas dimensi graf (termasuk pada batas atas 100.000 simpul).
- Pada *Churn Rate* 10% (batas maksimal pengujian), efisiensi berkurang menjadi **60%**, meskipun masih 2.5x lebih cepat dari algoritma rekalkulasi penuh.

**Kesimpulan Pengujian Hipotesis:**
Hipotesis H1 dinyatakan **DITERIMA SEPENUHNYA**. Bukti empiris program secara jelas menunjukan bahwa efisiensi pengurangan waktu komputasi mencapai $\ge 80\%$ pada kondisi *Churn Rate* yang rendah dan sedang (1% dan 5%). Pada tingkat fluktuasi topologi di bawah 10%, implementasi pembaruan parsial (*affectation zone*) jauh mengatasi kerugian waktu pada *overhead* deteksi zona perubahan, membenarkan desain utama aplikasi SNA Dinamis ini.

## 4. Kesimpulan Akhir
Pengembangan modul komputasi *Incremental Closeness Centrality* membuka kemungkinan praktis dalam menganalisis sentralitas pada jaringan berskala masif yang bersifat dinamis. Terbuktinya Hipotesis 1 mendukung secara penuh kebaruan (*novelty*) kerangka konseptual pada perancangan arsitektur perangkat lunak SNA ini. Pendekatan *incremental update* ini kini siap diintegrasikan sebagai inti sistem deteksi dini bagi instansi seperti BNPB maupun analisis tren sentimen pada *platform social network* tingkat makro.
