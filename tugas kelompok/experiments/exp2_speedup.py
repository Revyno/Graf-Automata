"""
E2 — Speedup incremental vs full recompute (H1) + E4 efisiensi filter.

E2 (H1): pada graf dinamis, untuk change-rate 2%, 5%, 10% dijalankan stream
berbatch; tiap batch (k = rate·M edge) diproses incremental lalu dibandingkan
dengan satu kali full recompute. Speedup rata-rata ditargetkan ≥5× dan diuji
signifikansinya dengan Wilcoxon signed-rank (α=0.05).

E4 (H3): rasio |affectation zone| / N per insert diukur pada dataset scale-free
(BA) dan acak (ER) untuk membuktikan filter menghemat >80% SSSP pada BA.

Output:
    outputs/tables/tabel_2_speedup.csv
    outputs/tables/tabel_4_efisiensi_filter.csv
    outputs/figures/gambar_2_boxplot_speedup.png
    outputs/figures/gambar_4_histogram_filter.png
    outputs/figures/gambar_6_evolusi_cc.png
"""

from __future__ import annotations

import random
import time

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datasets.generators import barabasi_albert, erdos_renyi
from experiments import figure_path, savefig, table_path
from icc.exact import ExactCC
from icc.filters import level_based_filter_nx
from icc.incremental import IncrementalCC
from icc.metrics import wilcoxon


# --------------------------------------------------------------------------- #
def _churn_once(G, rng, nodes):
    """Satu edge-turnover di tempat (hapus 1 edge, tambah 1 edge baru)."""
    edges = list(G.edges())
    u, v = rng.choice(edges)
    G.remove_edge(u, v)
    while True:
        a, b = rng.choice(nodes), rng.choice(nodes)
        if a != b and not G.has_edge(a, b):
            G.add_edge(a, b)
            return


def run_speedup(n: int = 2000, events: int = 16,
                change_rates=(0.02, 0.05, 0.10), seed: int = 42):
    """Ukur speedup **per event** incremental vs full recompute (H1 / G3).

    Perbandingan yang adil: untuk menjaga skor tetap mutakhir, pendekatan statis
    harus *full recompute setiap kali* satu edge berubah. Maka tiap edge-event
    dibandingkan: waktu 1 update incremental vs waktu 1 full recompute. Nilai
    ``change_rate`` menentukan seberapa jauh graf sudah "melayang" (pre-churn)
    sebelum pengukuran — merepresentasikan rezim dinamis edge-change ≤10%.
    """
    base = barabasi_albert(n, 3, seed=seed)
    summary_rows = []
    raw = {}  # rate -> array speedup per event (untuk boxplot & Wilcoxon)
    for rate in change_rates:
        G = base.copy()
        rng = random.Random(seed + int(rate * 1000))
        nodes = list(G.nodes())
        # pre-churn: acak-kan 'rate' fraksi edge → graf yang sudah berubah
        for _ in range(int(rate * G.number_of_edges())):
            _churn_once(G, rng, nodes)

        inc = IncrementalCC(G.copy())
        incr_ms, full_ms, avoided_frac = [], [], []
        for i in range(events):
            # satu edge-event (selang-seling del/add agar M stabil)
            if i % 2 == 0:
                du, dv = rng.choice(list(inc.G.edges()))
                t0 = time.perf_counter()
                r = inc.delete_edge(du, dv)
                t_incr = time.perf_counter() - t0
            else:
                while True:
                    a, b = rng.choice(nodes), rng.choice(nodes)
                    if a != b and not inc.G.has_edge(a, b):
                        break
                t0 = time.perf_counter()
                r = inc.insert_edge(a, b)
                t_incr = time.perf_counter() - t0
            # baseline: satu full recompute untuk event ini
            t1 = time.perf_counter()
            ExactCC(inc.G).compute()
            t_full = time.perf_counter() - t1

            incr_ms.append(t_incr * 1000)
            full_ms.append(t_full * 1000)
            avoided_frac.append((inc.fg.n - r["sssp"]) / inc.fg.n)

        incr_ms = np.array(incr_ms)
        full_ms = np.array(full_ms)
        speedups = full_ms / incr_ms
        raw[rate] = speedups
        _stat, pval = wilcoxon(full_ms.tolist(), incr_ms.tolist())
        summary_rows.append({
            "change_rate": f"{int(rate*100)}%",
            "t_full_ms": round(full_ms.mean(), 2),
            "t_incr_ms": round(incr_ms.mean(), 2),
            "speedup": round(speedups.mean(), 2),
            "sssp_dihindari_persen": round(100 * np.mean(avoided_frac), 1),
            "wilcoxon_p": f"{pval:.2e}",
        })

    df = pd.DataFrame(summary_rows)
    path = table_path("tabel_2_speedup.csv")
    df.to_csv(path, index=False)

    # boxplot
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.boxplot([raw[r] for r in change_rates],
               tick_labels=[f"{int(r*100)}%" for r in change_rates],
               showmeans=True)
    ax.axhline(5, color="red", ls="--", lw=1, label="target 5×")
    ax.set_xlabel("Change rate per step")
    ax.set_ylabel("Speedup (full / incremental)")
    ax.set_title(f"Speedup Incremental vs Full Recompute (BA N={n})")
    ax.legend()
    savefig(fig, "gambar_2_boxplot_speedup.png")
    print(f"[E2] speedup rata-rata: "
          + ", ".join(f"{row['change_rate']}={row['speedup']}x" for _, row in df.iterrows())
          + f" -> {path}")
    return df, raw


# --------------------------------------------------------------------------- #
def run_filter_efficiency(n: int = 2000, n_inserts: int = 60, seed: int = 7):
    """Ukur rasio affectation zone / N per insert pada BA vs ER (E4)."""
    datasets = {
        "BA (scale-free)": barabasi_albert(n, 3, seed=seed),
        "ER (acak)": erdos_renyi(n, p=3.0 / n, seed=seed),
    }
    rows = []
    zones_by_ds = {}
    for label, G in datasets.items():
        rng = random.Random(seed)
        nodes = list(G.nodes())
        zones = []
        tries = 0
        while len(zones) < n_inserts and tries < n_inserts * 20:
            tries += 1
            u, v = rng.choice(nodes), rng.choice(nodes)
            if u == v or G.has_edge(u, v):
                continue
            z = len(level_based_filter_nx(G, u, v))
            zones.append(z)
        zones = np.array(zones, dtype=float)
        zones_by_ds[label] = zones / n
        rows.append({
            "dataset": label,
            "N": n,
            "rata_affectation_zone": round(zones.mean(), 1),
            "persen_sssp_dihindari": round(100 * (1 - zones.mean() / n), 1),
        })

    df = pd.DataFrame(rows)
    path = table_path("tabel_4_efisiensi_filter.csv")
    df.to_csv(path, index=False)

    fig, ax = plt.subplots(figsize=(5.5, 4))
    for label, frac in zones_by_ds.items():
        ax.hist(frac * 100, bins=20, alpha=0.6, label=label)
    ax.set_xlabel("Ukuran affectation zone (% dari N)")
    ax.set_ylabel("Frekuensi insert")
    ax.set_title("Distribusi Affectation Zone (level-based filter)")
    ax.legend()
    savefig(fig, "gambar_4_histogram_filter.png")
    print(f"[E4] rata affectation zone: "
          + ", ".join(f"{r['dataset']}={r['persen_sssp_dihindari']}% dihindari"
                      for _, r in df.iterrows())
          + f" -> {path}")
    return df


# --------------------------------------------------------------------------- #
def run_cc_evolution(n: int = 400, n_events: int = 40, seed: int = 3):
    """Rekam evolusi cc 4 simpul teratas sepanjang stream (meniru Fig.13 paper)."""
    G = barabasi_albert(n, 3, seed=seed)
    inc = IncrementalCC(G.copy())
    base_cc = inc.scores()
    top4 = sorted(base_cc, key=base_cc.get, reverse=True)[:4]
    rng = random.Random(seed)
    nodes = list(G.nodes())
    history = {node: [base_cc[node]] for node in top4}
    for _ in range(n_events):
        if rng.random() < 0.5:
            u, v = rng.choice(nodes), rng.choice(nodes)
            if u != v and not inc.G.has_edge(u, v):
                inc.insert_edge(u, v)
        else:
            edges = list(inc.G.edges())
            u, v = rng.choice(edges)
            inc.delete_edge(u, v)
        for node in top4:
            history[node].append(inc.scores()[node])

    fig, ax = plt.subplots(figsize=(6, 4))
    for node in top4:
        ax.plot(history[node], marker=".", ms=4, label=f"node {node}")
    ax.set_xlabel("Langkah stream (event)")
    ax.set_ylabel("Closeness centrality")
    ax.set_title(f"Evolusi CC 4 Simpul Teratas (BA N={n})")
    ax.legend(fontsize=8)
    savefig(fig, "gambar_6_evolusi_cc.png")
    print(f"[E2] evolusi CC top-4 -> {figure_path('gambar_6_evolusi_cc.png')}")


def run():
    df2, _raw = run_speedup()
    df4 = run_filter_efficiency()
    run_cc_evolution()
    return {"speedup": df2, "filter": df4}


if __name__ == "__main__":
    run()
