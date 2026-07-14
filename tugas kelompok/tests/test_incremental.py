"""Validasi korektnes IncrementalCC == ExactCC (H0 / E1)."""

import random

import networkx as nx
import pytest

from icc.exact import ExactCC
from icc.filters import find_identical_vertices, level_based_filter_nx
from icc.incremental import IncrementalCC


def _max_diff(a: dict, b: dict) -> float:
    return max(abs(a[k] - b[k]) for k in a)


@pytest.mark.parametrize("use_identical", [False, True])
@pytest.mark.parametrize("seed", range(8))
def test_insert_matches_exact(seed, use_identical):
    G = nx.barabasi_albert_graph(120, 3, seed=seed)
    inc = IncrementalCC(G.copy(), use_identical=use_identical)
    rng = random.Random(seed)
    nodes = list(G.nodes())
    ops = 0
    while ops < 10:
        u, v = rng.choice(nodes), rng.choice(nodes)
        if u == v or inc.G.has_edge(u, v):
            continue
        inc.insert_edge(u, v)
        exact = ExactCC(inc.G).compute()
        assert _max_diff(inc.scores(), exact) < 1e-9
        ops += 1


@pytest.mark.parametrize("use_identical", [False, True])
@pytest.mark.parametrize("seed", range(8))
def test_delete_matches_exact(seed, use_identical):
    G = nx.barabasi_albert_graph(120, 3, seed=seed)
    inc = IncrementalCC(G.copy(), use_identical=use_identical)
    rng = random.Random(seed + 100)
    ops = 0
    while ops < 10:
        edges = list(inc.G.edges())
        u, v = rng.choice(edges)
        inc.delete_edge(u, v)
        exact = ExactCC(inc.G).compute()
        assert _max_diff(inc.scores(), exact) < 1e-9
        ops += 1


def test_mixed_stream_matches_exact():
    G = nx.barabasi_albert_graph(80, 2, seed=3)
    inc = IncrementalCC(G.copy(), use_identical=True)
    rng = random.Random(9)
    nodes = list(G.nodes())
    for _ in range(25):
        if rng.random() < 0.5:
            u, v = rng.choice(nodes), rng.choice(nodes)
            if u != v:
                inc.insert_edge(u, v)
        else:
            edges = list(inc.G.edges())
            if edges:
                u, v = rng.choice(edges)
                inc.delete_edge(u, v)
        exact = ExactCC(inc.G).compute()
        assert _max_diff(inc.scores(), exact) < 1e-9


def test_level_filter_soundness():
    """Simpul di LUAR affectation zone benar-benar tidak berubah cc-nya."""
    G = nx.barabasi_albert_graph(100, 3, seed=4)
    before = ExactCC(G).compute()
    u, v = 5, 60
    assert not G.has_edge(u, v)
    affected = level_based_filter_nx(G, u, v)
    H = G.copy()
    H.add_edge(u, v)
    after = ExactCC(H).compute()
    for node in G.nodes():
        if node not in affected and node not in (u, v):
            assert abs(before[node] - after[node]) < 1e-9


def test_identical_vertices_have_equal_cc():
    """Simpul dalam satu kelas identik memiliki cc yang sama persis."""
    G = nx.Graph()
    # dua node dengan open-neighborhood identik: 1 dan 2 sama-sama tetangga {0,3}
    G.add_edges_from([(0, 1), (3, 1), (0, 2), (3, 2), (0, 4), (3, 5)])
    cc = ExactCC(G).compute()
    classes = find_identical_vertices(G)
    assert any({1, 2} <= cls for cls in classes)
    assert abs(cc[1] - cc[2]) < 1e-12
