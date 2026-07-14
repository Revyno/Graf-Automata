"""Validasi LandmarkCC (H2): korelasi tinggi terhadap ExactCC."""

import networkx as nx

from icc.approx import LandmarkCC
from icc.exact import ExactCC
from icc.metrics import pearson, spearman, topk_overlap


def test_landmark_correlation_high():
    G = nx.barabasi_albert_graph(1000, 3, seed=1)
    exact = ExactCC(G).compute()
    approx = LandmarkCC(G, ratio=0.05).compute()
    r = pearson(approx, exact)
    assert r > 0.95, f"Pearson {r} <= 0.95"


def test_landmark_ranking_preserved():
    G = nx.barabasi_albert_graph(800, 3, seed=2)
    exact = ExactCC(G).compute()
    approx = LandmarkCC(G, ratio=0.08).compute()
    assert spearman(approx, exact) > 0.9
    assert topk_overlap(approx, exact, k=10) >= 0.3


def test_landmark_count_scales_with_ratio():
    G = nx.barabasi_albert_graph(500, 3, seed=3)
    lm = LandmarkCC(G, ratio=0.1)
    assert 40 <= len(lm.landmarks_) <= 60
