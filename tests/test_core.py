import pytest
from mdmgraph.core import Graph, Node, UnknownNode
from mdmgraph.data import northharvest_graph, demo

def test_one_hop_neighbours():
    g = northharvest_graph()
    assert set(g.neighbours("NH-GROUP", 1)) == {"NH-EAST", "NH-WEST"}

def test_two_hop_distances():
    d = northharvest_graph().neighbours("NH-GROUP", 2)
    assert d["NH-SHARED"] == 2 and d["PER-31"] == 2

def test_zero_hops_is_empty():
    assert northharvest_graph().neighbours("NH-GROUP", 0) == {}

def test_shortest_path_hops_and_kinds():
    p = northharvest_graph().shortest_path("SUP-7", "PER-31")
    assert len(p) == 3 and p[0][1] == "supplies" and p[-1][2] == "PER-31"

def test_path_to_self_is_empty():
    assert northharvest_graph().shortest_path("NH-EAST", "NH-EAST") == []

def test_unreachable_path_is_none():
    assert northharvest_graph().shortest_path("NH-EAST", "ISO-1") is None

def test_rollup_counts_diamond_descendant_once():
    r = northharvest_graph().rollup("NH-EAST")
    assert r["members"] == ["NH-EAST", "NH-SHARED"]
    assert r["total_revenue"] == 150

def test_descendants_directed_only():
    g = northharvest_graph()
    assert g.descendants("NH-SHARED") == set()
    assert "NH-SHARED" in g.descendants("NH-GROUP")

def test_components_find_island():
    assert ["ISO-1"] in northharvest_graph().components()

def test_no_cycle_in_fixture():
    assert northharvest_graph().has_cycle() is False

def test_cycle_detected():
    g = Graph()
    for k in "ABC": g.add_node(Node(k, "customer", k))
    g.add_edge("A", "B", "parent_of"); g.add_edge("B", "C", "parent_of")
    g.add_edge("C", "A", "parent_of")
    assert g.has_cycle() is True
    assert g.rollup("A")["members"] == ["A", "B", "C"]  # still terminates

def test_duplicate_node_rejected():
    g = northharvest_graph()
    with pytest.raises(ValueError): g.add_node(Node("NH-EAST", "x", "y"))

def test_demo_runs():
    assert "Rollup" in demo()
