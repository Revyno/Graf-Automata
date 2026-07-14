"""Validasi ExactCC terhadap NetworkX sebagai ground truth."""

import networkx as nx
import pytest

from icc.exact import ExactCC, to_networkx_scale


@pytest.mark.parametrize("G", [
    nx.karate_club_graph(),
    nx.les_miserables_graph(),
    nx.barabasi_albert_graph(200, 3, seed=1),
    nx.gnp_random_graph(150, 0.05, seed=2),
])
def test_exact_matches_networkx(G):
    G = nx.convert_node_labels_to_integers(G)
    cc_icc = ExactCC(G).compute()
    cc_nx = nx.closeness_centrality(G, wf_improved=False)
    cc_conv = to_networkx_scale(cc_icc, G)
    for node in G.nodes():
        assert abs(cc_conv[node] - cc_nx[node]) < 1e-9


def test_compute_single_consistent():
    G = nx.karate_club_graph()
    ex = ExactCC(G)
    full = ex.compute()
    for node in list(G.nodes())[:10]:
        assert abs(ex.compute_single(node) - full[node]) < 1e-12


def test_isolated_node_zero():
    G = nx.Graph()
    G.add_node(0)
    G.add_edge(1, 2)
    cc = ExactCC(G).compute()
    assert cc[0] == 0.0


def test_disconnected_graph():
    G = nx.Graph()
    G.add_edges_from([(0, 1), (1, 2), (3, 4)])
    cc = ExactCC(G).compute()
    # nilai terbatas & non-negatif untuk semua node
    assert all(v >= 0 for v in cc.values())
