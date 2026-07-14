"""
icc.approx — LandmarkCC (approximation berbasis landmark).

Alih-alih N kali BFS, cukup L kali BFS dari sekumpulan *landmark* lalu
diekstrapolasi:

    far_hat[u] ≈ (N / L) · Σ_{ℓ ∈ L} d(u, ℓ)
    cc_hat[u]  = N / far_hat[u]

Strategi pemilihan landmark (anti-bias): 70% simpul ber-degree tertinggi +
30% acak. Ini menyeimbangkan cakupan hub vs area pinggiran graf.
"""

from __future__ import annotations

import random
from typing import Any

import networkx as nx
import numpy as np

from .graph import FastGraph


class LandmarkCC:
    def __init__(self, G: nx.Graph, ratio: float = 0.05,
                 strategy: tuple[float, float] = (0.7, 0.3), seed: int | None = 42):
        self.fg = FastGraph(G)
        self.ratio = ratio
        self.strategy = strategy
        self.seed = seed
        self.landmarks_ = self._pick_landmarks()

    def _pick_landmarks(self) -> list[int]:
        fg = self.fg
        n = fg.n
        L = max(1, int(round(self.ratio * n)))
        L = min(L, n)
        deg = np.array([len(a) for a in fg.adj])
        top_frac, rand_frac = self.strategy
        n_top = int(round(top_frac * L))
        n_rand = L - n_top
        order = np.argsort(-deg)  # degree tertinggi lebih dulu
        top = list(order[:n_top])
        rng = random.Random(self.seed)
        remaining = [i for i in range(n) if i not in set(top)]
        rng.shuffle(remaining)
        rand = remaining[:n_rand]
        return list(dict.fromkeys(top + rand))  # unik, jaga urutan

    def compute(self) -> dict[Any, float]:
        """L kali BFS → estimasi cc_hat untuk semua simpul."""
        fg = self.fg
        n = fg.n
        sum_d = np.zeros(n, dtype=np.float64)
        cnt = np.zeros(n, dtype=np.int64)  # berapa landmark yang menjangkau simpul
        for lm in self.landmarks_:
            dist = fg.bfs_from_index(lm)
            reach = dist >= 0  # termasuk diri sendiri (0)
            sum_d[reach] += dist[reach]
            cnt[reach] += 1

        cc_hat: dict[Any, float] = {}
        for i in range(n):
            if cnt[i] <= 1 or sum_d[i] <= 0:
                cc_hat[fg.nodes[i]] = 0.0
                continue
            # rata-rata jarak ke landmark, diekstrapolasi ke seluruh N simpul
            avg = sum_d[i] / cnt[i]
            far_hat = avg * (n - 1)
            cc_hat[fg.nodes[i]] = (n / far_hat) if far_hat > 0 else 0.0
        return cc_hat
