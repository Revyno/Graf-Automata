"""
E3 — Akurasi Landmark Approximation (H2).

LandmarkCC (L = 5%·N) dibandingkan dengan ExactCC pada graf scale-free besar.
Target: Pearson > 0.95 dan MAPE < 5% pada simpul di atas persentil-75.

Output:
    outputs/tables/tabel_3_akurasi_landmark.csv
    outputs/figures/gambar_3_scatter_landmark.png
Kolom tabel: N, L, pearson, spearman, mape_persen, top10_overlap
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datasets.generators import barabasi_albert
from experiments import savefig, table_path
from icc.approx import LandmarkCC
from icc.exact import ExactCC
from icc.metrics import mape, pearson, spearman, topk_overlap


def run(sizes=(2000, 5000), ratio: float = 0.05, seed: int = 42) -> pd.DataFrame:
    rows = []
    scatter_data = None
    for n in sizes:
        G = barabasi_albert(n, 3, seed=seed)
        exact = ExactCC(G).compute()
        lm = LandmarkCC(G, ratio=ratio, seed=seed)
        approx = lm.compute()

        # MAPE hanya pada simpul di atas persentil-75 (influencer yang penting)
        vals = np.array([exact[k] for k in exact])
        thr = np.percentile(vals, 75)
        top = {k: v for k, v in exact.items() if v >= thr}
        approx_top = {k: approx[k] for k in top}

        rows.append({
            "N": n,
            "L": len(lm.landmarks_),
            "pearson": round(pearson(approx, exact), 4),
            "spearman": round(spearman(approx, exact), 4),
            "mape_persen": round(mape(approx_top, top), 2),
            "top10_overlap": round(topk_overlap(approx, exact, 10), 3),
        })
        if n == sizes[-1]:
            scatter_data = (
                np.array([exact[k] for k in exact]),
                np.array([approx[k] for k in exact]),
                n,
            )

    df = pd.DataFrame(rows)
    path = table_path("tabel_3_akurasi_landmark.csv")
    df.to_csv(path, index=False)

    # scatter cc_estimasi vs cc_eksak + garis y=x
    x, y, n = scatter_data
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(x, y, s=6, alpha=0.4)
    lim = [0, max(x.max(), y.max()) * 1.05]
    ax.plot(lim, lim, "r--", lw=1, label="y = x")
    ax.set_xlabel("CC eksak (ExactCC)")
    ax.set_ylabel("CC estimasi (LandmarkCC)")
    r = pearson(dict(enumerate(y)), dict(enumerate(x)))
    ax.set_title(f"Landmark vs Eksak (BA N={n}, Pearson={r:.3f})")
    ax.legend()
    savefig(fig, "gambar_3_scatter_landmark.png")

    best = df.iloc[-1]
    print(f"[E3] N={best['N']} L={best['L']} Pearson={best['pearson']} "
          f"MAPE(top25%)={best['mape_persen']}% -> {path}")
    return df


if __name__ == "__main__":
    run()
