"""
icc.exact — ExactCC (baseline / ground truth).

Definisi (mengikuti paper Sarıyüce et al. 2015):

    far[u] = Σ_{v ∈ V, d(u,v) ≠ ∞} d(u,v)
    cc[u]  = |V| / far[u]           (cc[u] = 0 bila u terisolasi)

Konversi ke NetworkX
--------------------
``nx.closeness_centrality(G, wf_improved=False)`` memakai skala
``(R) / far`` dengan R = jumlah node terjangkau selain diri sendiri
(untuk graf terhubung R = N-1). Jadi:

    cc_nx[u] = (R_u / |V|) * cc_icc[u]

Untuk graf terhubung: ``cc_nx[u] = ((N-1)/N) * cc_icc[u]``.
Helper :func:`to_networkx_scale` melakukan konversi ini.
"""

from __future__ import annotations

from typing import Any

import networkx as nx
import numpy as np

from .graph import FastGraph


class ExactCC:
    """Hitung closeness centrality eksak lewat BFS dari tiap simpul. O(N·(N+M))."""

    def __init__(self, G: nx.Graph):
        self.fg = FastGraph(G)

    # ------------------------------------------------------------------ #
    def compute(self) -> dict[Any, float]:
        """BFS dari setiap simpul → dict {node: cc}."""
        fg = self.fg
        cc: dict[Any, float] = {}
        for i in range(fg.n):
            dist = fg.bfs_from_index(i)
            cc[fg.nodes[i]] = fg.cc_from_dist(dist)
        return cc

    def compute_with_far(self) -> tuple[dict[Any, float], dict[Any, float]]:
        """Seperti :meth:`compute` tetapi juga mengembalikan dict far (dipakai IncrementalCC)."""
        fg = self.fg
        cc: dict[Any, float] = {}
        far: dict[Any, float] = {}
        for i in range(fg.n):
            dist = fg.bfs_from_index(i)
            f, _r = fg.far_from_dist(dist)
            node = fg.nodes[i]
            far[node] = f
            cc[node] = (fg.n / f) if f > 0 else 0.0
        return cc, far

    def compute_single(self, s) -> float:
        """SSSP tunggal dari s → cc[s]."""
        dist = self.fg.bfs(s)
        return self.fg.cc_from_dist(dist)


def to_networkx_scale(cc_icc: dict, G: nx.Graph) -> dict:
    """Konversi cc gaya-paper (N/far) → skala ``nx.closeness_centrality(wf_improved=False)``.

    cc_nx[u] = (R_u / N) * cc_icc[u]  dengan R_u = jumlah node terjangkau (selain diri).
    """
    fg = FastGraph(G)
    out = {}
    for i in range(fg.n):
        dist = fg.bfs_from_index(i)
        _f, r = fg.far_from_dist(dist)
        node = fg.nodes[i]
        out[node] = (r / fg.n) * cc_icc[node] if fg.n else 0.0
    return out
