"""
E1 — Korektnes: IncrementalCC == ExactCC (H0).

Menjalankan ~100 skenario insert/delete acak pada beberapa dataset kecil/menengah
lalu membandingkan hasil incremental dengan full recompute (ExactCC). Selisih
maksimum harus < 1e-9 pada semua skenario.

Output: outputs/tables/tabel_1_validasi_korektnes.csv
Kolom : skenario, N, M, operasi, max_selisih, status
"""

from __future__ import annotations

import math
import random

import networkx as nx
import pandas as pd

from experiments import table_path
from icc.exact import ExactCC
from icc.incremental import IncrementalCC


def _max_diff(a: dict, b: dict) -> float:
    return max(abs(a[k] - b[k]) for k in a)


def run(n_scenarios: int = 100, tol: float = 1e-9, verbose: bool = True) -> pd.DataFrame:
    configs = [
        ("karate", nx.karate_club_graph()),
        ("les_mis", nx.convert_node_labels_to_integers(nx.les_miserables_graph())),
        ("ba_1000", nx.barabasi_albert_graph(1000, 3, seed=1)),
    ]
    rows = []
    per_cfg = max(1, math.ceil(n_scenarios / len(configs)))
    scen = 0
    for cfg_name, G in configs:
        G = nx.convert_node_labels_to_integers(G)
        inc = IncrementalCC(G.copy(), use_identical=True)
        rng = random.Random(hash(cfg_name) & 0xFFFF)
        nodes = list(inc.G.nodes())
        done = 0
        while done < per_cfg:
            scen += 1
            if rng.random() < 0.5:
                u, v = rng.choice(nodes), rng.choice(nodes)
                if u == v or inc.G.has_edge(u, v):
                    continue
                op = "add"
                inc.insert_edge(u, v)
            else:
                edges = list(inc.G.edges())
                if not edges:
                    continue
                u, v = rng.choice(edges)
                op = "del"
                inc.delete_edge(u, v)
            exact = ExactCC(inc.G).compute()
            md = _max_diff(inc.scores(), exact)
            status = "LULUS" if md < tol else "GAGAL"
            rows.append({
                "skenario": scen,
                "N": inc.fg.n,
                "M": inc.G.number_of_edges(),
                "operasi": f"{op}({u},{v})",
                "max_selisih": md,
                "status": status,
            })
            done += 1

    df = pd.DataFrame(rows)
    path = table_path("tabel_1_validasi_korektnes.csv")
    df.to_csv(path, index=False)
    if verbose:
        n_lulus = (df["status"] == "LULUS").sum()
        print(f"[E1] {n_lulus}/{len(df)} skenario LULUS "
              f"(max selisih global = {df['max_selisih'].max():.2e}) -> {path}")
    return df


if __name__ == "__main__":
    run()
