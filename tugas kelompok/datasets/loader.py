"""
datasets.loader — pemuat dataset seragam.

``load_dataset(name)`` mengembalikan ``(G, meta)`` dengan ``G`` sebuah
``nx.Graph`` (undirected, unweighted untuk perhitungan; atribut tetap disimpan)
dan ``meta`` dict berisi info ringkas (nama, N, M, jenis, deskripsi).

Dataset riil (karate, les_mis) memakai generator bawaan NetworkX. Dataset
sintetik memakai ``datasets.generators``. Semua node relabel ke integer 0..N-1
agar konsisten untuk ekspor CSV & Neo4j.
"""

from __future__ import annotations

import networkx as nx

from . import generators as gen


def _finalize(G: nx.Graph, name: str, kind: str, desc: str):
    G = nx.convert_node_labels_to_integers(G, first_label=0, label_attribute="orig_label")
    # pastikan atribut minimum tersedia untuk ekspor
    for node in G.nodes():
        data = G.nodes[node]
        data.setdefault("name", str(data.get("orig_label", node)))
        data.setdefault("label", "Node")
        data.setdefault("role", "node")
        data.setdefault("community", G.nodes[node].get("club", "na"))
    for u, v in G.edges():
        data = G.edges[u, v]
        data.setdefault("type", "LINK")
        data.setdefault("weight", 1)
        data.setdefault("timestamp", "2026-01-01T00:00:00")
    G.graph["name"] = name
    meta = {
        "name": name,
        "kind": kind,
        "N": G.number_of_nodes(),
        "M": G.number_of_edges(),
        "desc": desc,
    }
    return G, meta


_REAL = {"karate", "les_mis", "twitter_retweet", "coauthor"}


def load_dataset(name: str):
    """Muat dataset berdasarkan nama.

    Nama yang didukung:
      riil/kecil : ``karate``, ``les_mis``, ``coauthor``
      studi kasus: ``twitter_retweet``
      sintetik   : ``ba_<N>`` (mis. ``ba_1000``), ``er_<N>`` (mis. ``er_5000``)
      dinamis    : ``dynamic_<N>`` (mis. ``dynamic_5000``)
    """
    if name == "karate":
        return _finalize(nx.karate_club_graph(), name, "riil",
                         "Zachary Karate Club (D1)")
    if name == "les_mis":
        return _finalize(nx.les_miserables_graph(), name, "riil",
                         "Les Misérables co-appearance (D2)")
    if name == "twitter_retweet":
        return _finalize(gen.twitter_retweet(), name, "sintetik",
                         "Twitter Retweet Isu Lingkungan (D3, studi kasus)")
    if name == "coauthor":
        return _finalize(gen.coauthorship(), name, "sintetik",
                         "Co-authorship network (D4)")
    if name.startswith("ba_"):
        n = int(name.split("_")[1])
        return _finalize(gen.barabasi_albert(n), name, "sintetik",
                         f"Barabási–Albert scale-free N={n} (D5)")
    if name.startswith("er_"):
        n = int(name.split("_")[1])
        return _finalize(gen.erdos_renyi(n), name, "sintetik",
                         f"Erdős–Rényi random N={n} (D6)")
    if name.startswith("dynamic_"):
        n = int(name.split("_")[1])
        return _finalize(gen.dynamic_graph(n), name, "dinamis",
                         f"Dynamic edge-turnover base N={n} (D7)")
    raise ValueError(f"Dataset tidak dikenal: {name!r}. "
                     f"Lihat list_datasets().")


def list_datasets() -> list[str]:
    return ["karate", "les_mis", "twitter_retweet", "coauthor",
            "ba_1000", "ba_5000", "ba_10000",
            "er_1000", "er_5000", "er_10000", "dynamic_5000"]
