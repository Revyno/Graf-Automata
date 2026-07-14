"""
E5 — Propagasi: closeness vs degree sebagai seed (H4).

Simulasi Independent Cascade (p=0.3) dari seed top-closeness vs seed top-degree
pada dataset D3 (twitter_retweet). Hipotesis: seed berdasarkan closeness
menyebar lebih luas/cepat. Uji beda dengan Mann–Whitney U.

Sekaligus menghasilkan aset studi kasus Pertemuan 4:
    outputs/tables/tabel_5_propagasi.csv       (sumber, metrik, langkah_ke_90_persen, coverage_5_langkah)
    outputs/tables/tabel_7_top10_influencer.csv (rank, username, degree, closeness, betweenness, community)
    outputs/figures/gambar_5_kurva_propagasi.png
    outputs/figures/gambar_1_visualisasi_graf_d3.png
"""

from __future__ import annotations

import random

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

from datasets.loader import load_dataset
from experiments import savefig, table_path
from icc.exact import ExactCC
from icc.metrics import mannwhitney


# --------------------------------------------------------------------------- #
def independent_cascade(G: nx.Graph, seeds, p: float = 0.3, max_steps: int = 15,
                        rng: random.Random | None = None):
    """Satu trial IC. Return list coverage (fraksi node aktif) per langkah."""
    rng = rng or random.Random()
    active = set(seeds)
    newly = set(seeds)
    n = G.number_of_nodes()
    coverage = [len(active) / n]
    for _ in range(max_steps):
        nxt = set()
        for u in newly:
            for v in G.neighbors(u):
                if v not in active and rng.random() < p:
                    nxt.add(v)
        if not nxt:
            coverage.append(len(active) / n)
            # isi sisa langkah dengan nilai stabil
            while len(coverage) < max_steps + 1:
                coverage.append(len(active) / n)
            break
        active |= nxt
        newly = nxt
        coverage.append(len(active) / n)
    return coverage


def _steps_to_90(curve) -> int:
    final = curve[-1]
    target = 0.9 * final
    for i, c in enumerate(curve):
        if c >= target:
            return i
    return len(curve) - 1


# --------------------------------------------------------------------------- #
def run(p: float = 0.3, trials: int = 60, max_steps: int = 15,
        k_seeds: int = 5, seed: int = 2):
    G, meta = load_dataset("twitter_retweet")
    cc = ExactCC(G).compute()
    deg = dict(G.degree())
    btw = nx.betweenness_centrality(G)

    # gunakan seed-SET top-k (bukan 1 node) agar closeness vs degree berbeda,
    # sebab hub degree-tertinggi kerap juga closeness-tertinggi
    seeds_cc = sorted(cc, key=cc.get, reverse=True)[:k_seeds]
    seeds_deg = sorted(deg, key=deg.get, reverse=True)[:k_seeds]

    # Monte-Carlo IC untuk kedua seed-set
    curves_cc, curves_deg = [], []
    final_cc, final_deg = [], []
    for t in range(trials):
        rng = random.Random(seed * 1000 + t)
        c1 = independent_cascade(G, seeds_cc, p, max_steps, rng)
        rng = random.Random(seed * 1000 + t)  # RNG identik → perbandingan adil
        c2 = independent_cascade(G, seeds_deg, p, max_steps, rng)
        curves_cc.append(c1)
        curves_deg.append(c2)
        final_cc.append(c1[-1])
        final_deg.append(c2[-1])

    mean_cc = np.mean(curves_cc, axis=0)
    mean_deg = np.mean(curves_deg, axis=0)
    _stat, pval = mannwhitney(final_cc, final_deg)

    rows = [
        {"sumber": f"top{k_seeds}_closeness", "metrik": "closeness",
         "langkah_ke_90_persen": _steps_to_90(mean_cc),
         "coverage_5_langkah": round(float(mean_cc[min(5, len(mean_cc)-1)]), 3)},
        {"sumber": f"top{k_seeds}_degree", "metrik": "degree",
         "langkah_ke_90_persen": _steps_to_90(mean_deg),
         "coverage_5_langkah": round(float(mean_deg[min(5, len(mean_deg)-1)]), 3)},
    ]
    df = pd.DataFrame(rows)
    path = table_path("tabel_5_propagasi.csv")
    df.to_csv(path, index=False)

    # kurva coverage
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(mean_cc, marker="o", ms=4, label=f"seed closeness (top-{k_seeds})")
    ax.plot(mean_deg, marker="s", ms=4, label=f"seed degree (top-{k_seeds})")
    ax.set_xlabel("Langkah propagasi")
    ax.set_ylabel("Coverage (fraksi node aktif)")
    ax.set_title(f"Independent Cascade p={p} (Mann–Whitney p={pval:.3f})")
    ax.legend(fontsize=8)
    savefig(fig, "gambar_5_kurva_propagasi.png")

    # tabel 7 — top-10 influencer
    top10 = _top10_table(G, cc, deg, btw)
    top10_path = table_path("tabel_7_top10_influencer.csv")
    top10.to_csv(top10_path, index=False)

    # gambar 1 — visualisasi graf D3
    _draw_graph(G, cc)

    print(f"[E5] seed closeness cov5={rows[0]['coverage_5_langkah']} vs "
          f"degree cov5={rows[1]['coverage_5_langkah']} "
          f"(Mann-Whitney p={pval:.3f}) -> {path}")
    print(f"[E5] tabel top-10 influencer -> {top10_path}")
    return {"propagasi": df, "top10": top10, "mannwhitney_p": pval}


def _top10_table(G, cc, deg, btw) -> pd.DataFrame:
    order = sorted(G.nodes(), key=lambda x: cc[x], reverse=True)[:10]
    rows = []
    for rank, node in enumerate(order, 1):
        rows.append({
            "rank": rank,
            "username": G.nodes[node].get("name", node),
            "degree": deg[node],
            "closeness": round(cc[node], 6),
            "betweenness": round(btw[node], 6),
            "community": G.nodes[node].get("community", "na"),
        })
    return pd.DataFrame(rows)


def _draw_graph(G, cc):
    fig, ax = plt.subplots(figsize=(7, 6))
    pos = nx.spring_layout(G, seed=42, k=0.3)
    communities = [G.nodes[n].get("community", "na") for n in G.nodes()]
    palette = {"pro": "#2E8B57", "kontra": "#C0504D"}
    colors = [palette.get(c, "#888888") for c in communities]
    sizes = [50 + 4000 * cc[n] for n in G.nodes()]
    nx.draw_networkx_edges(G, pos, alpha=0.15, ax=ax)
    nx.draw_networkx_nodes(G, pos, node_color=colors, node_size=sizes,
                           alpha=0.85, ax=ax)
    # label untuk 5 node dengan closeness tertinggi
    top5 = sorted(G.nodes(), key=lambda x: cc[x], reverse=True)[:5]
    labels = {n: G.nodes[n].get("name", n) for n in top5}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=7, ax=ax)
    ax.set_title("Graf D3 Twitter Retweet\n(warna = komunitas, ukuran ∝ closeness)")
    ax.axis("off")
    from matplotlib.patches import Patch
    legend = [Patch(color=palette["pro"], label="pro"),
              Patch(color=palette["kontra"], label="kontra")]
    ax.legend(handles=legend, loc="upper right", fontsize=8)
    savefig(fig, "gambar_1_visualisasi_graf_d3.png")


if __name__ == "__main__":
    run()
