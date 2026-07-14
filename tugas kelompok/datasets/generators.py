"""
datasets.generators — pembangkit graf sintetik & stream dinamis.

Semua fungsi mengembalikan ``nx.Graph`` (undirected, unweighted) dengan atribut
node/edge yang siap diekspor ke CSV format baku (lihat ``to_neo4j_csv``).
"""

from __future__ import annotations

import random

import networkx as nx


# --------------------------------------------------------------------------- #
# D3 — Twitter Retweet (sintetik, properti mirip retweet-network)
# --------------------------------------------------------------------------- #
def twitter_retweet(n: int = 100, m_edges: int = 300, seed: int = 7) -> nx.Graph:
    """Graf retweet sintetik: power-law degree, beberapa hub influencer, 2 komunitas.

    Komunitas: 'pro' vs 'kontra' terhadap suatu isu lingkungan. Mayoritas edge
    intra-komunitas (retweet sesama kubu) + sedikit antar-komunitas (mention/debat).
    """
    rng = random.Random(seed)
    half = n // 2
    # dua sub-graf scale-free (BA) sebagai basis dua komunitas
    g_pro = nx.barabasi_albert_graph(half, 2, seed=seed)
    g_kon = nx.barabasi_albert_graph(n - half, 2, seed=seed + 1)

    G = nx.Graph()
    G.add_nodes_from(range(n))
    for u, v in g_pro.edges():
        G.add_edge(u, v)
    for u, v in g_kon.edges():
        G.add_edge(u + half, v + half)

    # tambah edge antar-komunitas hingga mencapai ~m_edges
    while G.number_of_edges() < m_edges:
        a = rng.randrange(0, half)
        b = rng.randrange(half, n)
        G.add_edge(a, b)

    # atribut node
    deg = dict(G.degree())
    max_deg = max(deg.values()) if deg else 1
    prefixes_pro = ["eco", "green", "hijau", "bumi", "iklim", "hutan", "laut", "surya"]
    prefixes_kon = ["skeptik", "industri", "bebas", "kritis", "fakta", "logis", "nalar", "data"]
    for node in G.nodes():
        community = "pro" if node < half else "kontra"
        base = prefixes_pro if community == "pro" else prefixes_kon
        name = "@" + rng.choice(base) + str(node)
        d = deg[node]
        if d >= 0.6 * max_deg:
            role, followers = "influencer", rng.randint(50_000, 200_000)
        elif d >= 0.3 * max_deg:
            role, followers = "aktivis", rng.randint(5_000, 50_000)
        else:
            role, followers = "warga", rng.randint(50, 5_000)
        G.nodes[node].update(
            name=name, label="Person", followers=followers,
            role=role, community=community,
        )
    # atribut edge
    for i, (u, v) in enumerate(G.edges()):
        same = (u < half) == (v < half)
        G.edges[u, v].update(
            type="RETWEET" if same else "MENTION",
            weight=1,
            timestamp=f"2026-03-{1 + (i % 28):02d}T{8 + (i % 12):02d}:{i % 60:02d}:00",
        )
    G.graph["name"] = "twitter_retweet"
    return G


# --------------------------------------------------------------------------- #
# D4 — Co-authorship network
# --------------------------------------------------------------------------- #
def coauthorship(n: int = 30, m_edges: int = 50, seed: int = 11) -> nx.Graph:
    """Jaringan co-authorship kecil: penulis terhubung bila menulis paper bersama."""
    rng = random.Random(seed)
    G = nx.barabasi_albert_graph(n, 2, seed=seed)
    while G.number_of_edges() < m_edges:
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            G.add_edge(a, b)
    first = ["Dian", "Adi", "Rina", "Budi", "Sari", "Yoga", "Nita", "Fajar",
             "Wati", "Eko", "Lia", "Rizky", "Maya", "Tono", "Indah"]
    last = ["Hapsari", "Pratama", "Wijaya", "Santoso", "Putri", "Nugroho",
            "Lestari", "Halim", "Kusuma", "Anggraini"]
    for node in G.nodes():
        G.nodes[node].update(
            name=f"{rng.choice(first)} {rng.choice(last)}",
            label="Author",
            papers=int(G.degree(node)) + rng.randint(1, 5),
            role="peneliti",
            community=f"lab{node % 3}",
        )
    for u, v in G.edges():
        G.edges[u, v].update(type="COAUTHOR", weight=rng.randint(1, 4),
                             timestamp="2025-01-01T00:00:00")
    G.graph["name"] = "coauthor"
    return G


# --------------------------------------------------------------------------- #
# D5/D6 — sintetik scale-free / acak
# --------------------------------------------------------------------------- #
def barabasi_albert(n: int, m: int = 3, seed: int = 42) -> nx.Graph:
    G = nx.barabasi_albert_graph(n, m, seed=seed)
    G.graph["name"] = f"ba_{n}"
    _default_attrs(G, "Node", "ba")
    return G


def erdos_renyi(n: int, p: float = 0.001, seed: int = 42) -> nx.Graph:
    G = nx.gnp_random_graph(n, p, seed=seed)
    # pastikan tidak ada node terisolasi ekstrem (opsional: sambungkan komponen)
    G.graph["name"] = f"er_{n}"
    _default_attrs(G, "Node", "er")
    return G


def _default_attrs(G: nx.Graph, label: str, community_prefix: str) -> None:
    for node in G.nodes():
        G.nodes[node].update(name=f"n{node}", label=label,
                             role="node", community=f"{community_prefix}")
    for u, v in G.edges():
        G.edges[u, v].setdefault("type", "LINK")
        G.edges[u, v].setdefault("weight", 1)
        G.edges[u, v].setdefault("timestamp", "2026-01-01T00:00:00")


# --------------------------------------------------------------------------- #
# D7 — Dynamic edge-turnover stream
# --------------------------------------------------------------------------- #
def dynamic_stream(G: nx.Graph, steps: int = 30, churn_rate: float = 0.05,
                   seed: int = 5) -> list[tuple]:
    """Bangkitkan daftar event (t, op, u, v) yang menghapus & menambah edge.

    Tiap step ~``churn_rate``·M edge di-turnover (hapus lalu tambah pengganti).
    Menjaga jumlah edge relatif stabil. Tidak memodifikasi ``G``.
    """
    rng = random.Random(seed)
    H = G.copy()
    nodes = list(H.nodes())
    m = H.number_of_edges()
    k = max(1, int(round(churn_rate * m)))
    events: list[tuple] = []
    t = 1
    for _ in range(steps):
        # hapus k edge acak
        edges = list(H.edges())
        rng.shuffle(edges)
        removed = 0
        for (u, v) in edges:
            if removed >= k:
                break
            H.remove_edge(u, v)
            events.append((t, "del", u, v))
            t += 1
            removed += 1
        # tambah k edge baru acak (yang belum ada)
        added = 0
        guard = 0
        while added < k and guard < 50 * k:
            guard += 1
            a, b = rng.choice(nodes), rng.choice(nodes)
            if a != b and not H.has_edge(a, b):
                H.add_edge(a, b)
                events.append((t, "add", a, b))
                t += 1
                added += 1
    return events


def dynamic_graph(n: int = 5000, m: int = 3, seed: int = 42) -> nx.Graph:
    """Graf basis untuk eksperimen dinamis (BA scale-free)."""
    G = barabasi_albert(n, m, seed=seed)
    G.graph["name"] = f"dynamic_{n}"
    return G
