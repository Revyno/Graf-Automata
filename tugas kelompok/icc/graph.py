"""
icc.graph — Wrapper graf + adjacency CSR + BFS cepat.

Semua algoritma di package ini bekerja pada representasi *integer-indexed*
adjacency list (list-of-list). Ini membuat BFS di Python murni jauh lebih cepat
daripada mengakses ``networkx`` per-node, sekaligus tetap kompatibel dengan
``networkx`` sebagai ground truth (lihat ``icc.exact``).

Konvensi jarak:
    d(s, v) = panjang shortest path (jumlah edge) pada graf tak-berbobot.
    Node yang tidak terjangkau memiliki jarak ``INF`` ( == -1 pada array int ).
"""

from __future__ import annotations

from collections import deque
from typing import Any, Hashable

import networkx as nx
import numpy as np

INF = -1  # penanda "tak terjangkau" pada array distance bertipe int


class FastGraph:
    """Adjacency list ber-indeks integer di atas sebuah ``nx.Graph``.

    Menyimpan pemetaan node asli <-> indeks integer sehingga hasil BFS dapat
    dikembalikan dalam ruang node asli. Struktur bersifat *mutable*: ``add_edge``
    dan ``remove_edge`` menjaga adjacency tetap sinkron dengan ``nx.Graph``
    yang mendasari, agar dipakai IncrementalCC pada graf dinamis.
    """

    def __init__(self, G: nx.Graph):
        self.G = G
        self._reindex()

    # ------------------------------------------------------------------ #
    # Konstruksi & sinkronisasi indeks
    # ------------------------------------------------------------------ #
    def _reindex(self) -> None:
        self.nodes: list[Hashable] = list(self.G.nodes())
        self.n: int = len(self.nodes)
        self.idx: dict[Any, int] = {node: i for i, node in enumerate(self.nodes)}
        self.adj: list[list[int]] = [[] for _ in range(self.n)]
        for u, v in self.G.edges():
            iu, iv = self.idx[u], self.idx[v]
            if iu == iv:
                continue  # abaikan self-loop untuk closeness
            self.adj[iu].append(iv)
            self.adj[iv].append(iu)

    def add_edge(self, u, v) -> bool:
        """Tambah edge (u, v). Node baru otomatis di-reindex. True jika benar-benar baru."""
        new_node = (u not in self.idx) or (v not in self.idx)
        already = self.G.has_edge(u, v)
        self.G.add_edge(u, v)
        if new_node:
            self._reindex()
            return not already
        if not already and u != v:
            iu, iv = self.idx[u], self.idx[v]
            self.adj[iu].append(iv)
            self.adj[iv].append(iu)
        return not already

    def remove_edge(self, u, v) -> bool:
        """Hapus edge (u, v). True jika edge memang ada sebelumnya."""
        if not self.G.has_edge(u, v):
            return False
        self.G.remove_edge(u, v)
        iu, iv = self.idx[u], self.idx[v]
        # buang satu kemunculan pada masing-masing adjacency
        try:
            self.adj[iu].remove(iv)
            self.adj[iv].remove(iu)
        except ValueError:
            self._reindex()
        return True

    # ------------------------------------------------------------------ #
    # BFS
    # ------------------------------------------------------------------ #
    def bfs_from_index(self, src: int) -> np.ndarray:
        """SSSP (BFS) dari indeks ``src``. Return array int jarak; INF bila tak terjangkau."""
        dist = np.full(self.n, INF, dtype=np.int32)
        dist[src] = 0
        adj = self.adj
        dq = deque((src,))
        while dq:
            x = dq.popleft()
            dx1 = dist[x] + 1
            for y in adj[x]:
                if dist[y] == INF:
                    dist[y] = dx1
                    dq.append(y)
        return dist

    def bfs(self, node) -> np.ndarray:
        """BFS dari node asli. Return array jarak ber-indeks integer."""
        return self.bfs_from_index(self.idx[node])

    # ------------------------------------------------------------------ #
    # Closeness helpers (berbasis far)
    # ------------------------------------------------------------------ #
    def far_from_dist(self, dist: np.ndarray) -> tuple[int, int]:
        """Kembalikan (far, jumlah_node_terjangkau_selain_diri) dari array jarak."""
        reachable = dist > 0  # jarak 0 = diri sendiri, INF(-1) = tak terjangkau
        far = int(dist[reachable].sum())
        r = int(reachable.sum())
        return far, r

    def cc_from_dist(self, dist: np.ndarray) -> float:
        """cc = |V| / far  (konvensi paper Sarıyüce et al.). 0 bila terisolasi."""
        far, _r = self.far_from_dist(dist)
        if far == 0:
            return 0.0
        return self.n / far


def to_int_adj(G: nx.Graph) -> tuple[list[list[int]], list, dict]:
    """Helper ringkas: (adjacency, nodes, idx) untuk kode yang tak butuh FastGraph penuh."""
    fg = FastGraph(G)
    return fg.adj, fg.nodes, fg.idx
