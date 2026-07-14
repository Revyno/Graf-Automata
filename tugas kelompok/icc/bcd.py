"""
icc.bcd — Special-Vertex Utilization (Biconnected Component Decomposition).

Ide (Sarıyüce et al. §4.2): perubahan edge (u, v) hanya "mengaduk" struktur di
dalam *biconnected component* (BCC) yang memuat (u, v). Simpul di luar BCC
tersebut jaraknya ke dunia luar tetap melewati sebuah **articulation vertex**
(representative). Maka:

    far'[x] = far[x] + far'[rep(x)] − far[rep(x)]     untuk x ∉ V_c

sehingga simpul di luar komponen tidak perlu SSSP penuh — cukup dikoreksi lewat
representative-nya.

Kita memanfaatkan ``nx.biconnected_components`` dan ``nx.articulation_points``
(Hopcroft–Tarjan, O(N+M)) — tidak perlu implementasi ulang.
"""

from __future__ import annotations

import networkx as nx


def biconnected_decomposition(G: nx.Graph) -> dict:
    """Π(e) = id komponen biconnected untuk setiap edge e.

    Return dict {frozenset({u, v}): component_id}.
    """
    pi: dict = {}
    for cid, comp_edges in enumerate(nx.biconnected_component_edges(G)):
        for u, v in comp_edges:
            pi[frozenset((u, v))] = cid
    return pi


def articulation_vertices(G: nx.Graph) -> set:
    """Himpunan articulation point (cut vertex)."""
    return set(nx.articulation_points(G))


def component_of_edge(G: nx.Graph, u, v) -> set:
    """Kumpulan simpul pada biconnected component yang memuat edge (u, v).

    Bila (u, v) belum ada di G (kasus insert), pilih BCC yang memuat u atau v
    dan yang akan tergabung; fallback: gabungan BCC yang menyentuh u dan v.
    """
    target = frozenset((u, v))
    for comp in nx.biconnected_components(G):
        # comp adalah himpunan simpul; cek apakah edge (u,v) berada di dalamnya
        if u in comp and v in comp:
            return set(comp)
    # edge belum ada / menjembatani dua komponen: gabungkan komponen di sekitar u & v
    vertices: set = {u, v}
    for comp in nx.biconnected_components(G):
        if u in comp or v in comp:
            vertices |= comp
    return vertices


def representatives(G: nx.Graph, comp_vertices: set) -> dict:
    """Peta setiap simpul x ∉ comp_vertices → articulation vertex terdekat yang
    menjadi "pintu" menuju komponen. Simpul di dalam komponen → None.

    Implementasi praktis: untuk tiap simpul di luar komponen, representative-nya
    adalah articulation vertex pada komponen yang berada di jalur terpendek
    menuju komponen (dihitung via BFS multi-source dari articulation points yang
    bersinggungan dengan komponen).
    """
    arts = articulation_vertices(G) & comp_vertices
    rep: dict = {x: None for x in comp_vertices}
    if not arts:
        # tidak ada pintu keluar: seluruh graf = satu komponen
        for x in G.nodes():
            if x not in comp_vertices:
                rep[x] = None
        return rep
    # BFS multi-source: sumber = articulation vertices milik komponen.
    dist = {a: (0, a) for a in arts}
    frontier = list(arts)
    while frontier:
        nxt = []
        for x in frontier:
            d, src = dist[x]
            for y in G.neighbors(x):
                if y in comp_vertices:
                    continue  # jangan masuk kembali ke komponen
                if y not in dist:
                    dist[y] = (d + 1, src)
                    nxt.append(y)
        frontier = nxt
    for x in G.nodes():
        if x in comp_vertices:
            continue
        rep[x] = dist[x][1] if x in dist else None
    return rep


def fix_outside_component(far: dict, far_new: dict, rep: dict) -> dict:
    """Koreksi far untuk simpul di luar komponen memakai representative-nya.

    far'[x] = far[x] + far'[rep(x)] − far[rep(x)]   untuk x dengan rep(x) ≠ None.
    ``far_new`` harus sudah berisi nilai baru untuk semua representative.
    """
    out = dict(far)
    for x, r in rep.items():
        if r is None or x == r:
            continue
        if r in far_new and r in far:
            out[x] = far[x] + far_new[r] - far[r]
    return out
