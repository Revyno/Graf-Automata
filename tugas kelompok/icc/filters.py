"""
icc.filters — Level-Based Work Filtering (inti novelty) + Identical Vertices.

Teorema 2.1 (Sarıyüce et al. 2015)
----------------------------------
Untuk perubahan edge (u, v), closeness ``cc[s]`` **tidak berubah** bila

    | d_H(s, u) − d_H(s, v) | ≤ 1

dengan H = graf pada kondisi **tanpa edge (u, v)**:
  * insert : H = graf sekarang (sebelum edge ditambah)
  * delete : H = graf sesudah edge dihapus

Maka himpunan "affectation zone" = { s : |d(s,u) − d(s,v)| > 1 }. Hanya simpul
inilah yang perlu SSSP ulang; sisanya di-skip (klaim paper: >80% SSSP dihindari
pada graf scale-free).
"""

from __future__ import annotations

import networkx as nx
import numpy as np

from .graph import INF, FastGraph


def _affected_from_dists(fg: FastGraph, du: np.ndarray, dv: np.ndarray) -> set:
    """Terapkan Teorema 2.1 pada dua array jarak (dari u dan dari v)."""
    affected = set()
    nodes = fg.nodes
    for i in range(fg.n):
        a, b = du[i], dv[i]
        a_inf, b_inf = (a == INF), (b == INF)
        if a_inf and b_inf:
            continue  # s di komponen lain → tak terdampak
        if a_inf ^ b_inf:
            affected.add(nodes[i])  # satu terjangkau, satu tidak → pasti terdampak
            continue
        if abs(int(a) - int(b)) > 1:
            affected.add(nodes[i])
    return affected


def level_based_filter(fg: FastGraph, u, v) -> set:
    """Affectation zone untuk perubahan edge (u, v) pada kondisi graf ``fg`` saat ini.

    Biaya: 2 BFS = O(N+M), jauh lebih murah dari N BFS. ``fg`` harus dalam
    kondisi *tanpa* edge (u, v) — pemanggil (IncrementalCC) yang menjamin ini.
    """
    du = fg.bfs(u)
    dv = fg.bfs(v)
    return _affected_from_dists(fg, du, dv)


def level_based_filter_nx(G: nx.Graph, u, v) -> set:
    """Versi berbasis ``nx.Graph`` langsung (untuk penggunaan ad-hoc / testing)."""
    return level_based_filter(FastGraph(G), u, v)


def find_identical_vertices(G: nx.Graph) -> list[set]:
    """Kelompokkan simpul dengan tetangga identik (cc mereka pasti sama).

    * type-I  : Γ(u) == Γ(v)              (open neighborhood sama, u,v tak bertetangga)
    * type-II : {u} ∪ Γ(u) == {v} ∪ Γ(v)  (closed neighborhood sama, u,v bertetangga)

    Berbasis hash, O(N+M). Hanya kelas berukuran ≥ 2 yang dikembalikan.
    """
    type1: dict[frozenset, list] = {}
    type2: dict[frozenset, list] = {}
    for node in G.nodes():
        nbrs = set(G.neighbors(node))
        nbrs.discard(node)
        open_key = frozenset(nbrs)
        closed_key = frozenset(nbrs | {node})
        type1.setdefault(open_key, []).append(node)
        type2.setdefault(closed_key, []).append(node)

    classes: list[set] = []
    seen_pairs = set()
    for bucket in list(type1.values()) + list(type2.values()):
        if len(bucket) < 2:
            continue
        key = frozenset(bucket)
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        classes.append(set(bucket))
    return classes


def identical_class_map(G: nx.Graph) -> dict:
    """Peta node → representative (node dengan id terkecil di kelasnya).

    Node yang tidak punya kembaran menjadi representative dirinya sendiri.
    Dipakai IncrementalCC untuk men-dedup SSSP dalam affectation zone.
    """
    rep = {node: node for node in G.nodes()}
    for cls in find_identical_vertices(G):
        r = min(cls, key=lambda x: (str(type(x)), str(x)))
        for node in cls:
            rep[node] = r
    return rep
