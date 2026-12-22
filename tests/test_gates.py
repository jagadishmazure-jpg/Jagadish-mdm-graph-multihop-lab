"""Bypass / reject / absent-path tests: restricted nodes and bad input."""
import pytest
from mdmgraph.core import UnknownNode
from mdmgraph.data import northharvest_graph
from mdmgraph.evals import evaluate

def test_eval_gate_passes():
    assert evaluate()["passed"]

def test_restricted_node_hidden_from_neighbours():
    assert "LEG-1" not in northharvest_graph().neighbours("NH-WEST", 5)

def test_restricted_node_not_traversed_through():
    g = northharvest_graph()
    # LEG-1 is a leaf here; traversal beyond it must still not appear.
    assert "LEG-1" not in g.neighbours("NH-GROUP", 5)

def test_restricted_visible_only_when_explicit():
    g = northharvest_graph()
    assert "LEG-1" in g.neighbours("NH-WEST", 1, include_restricted=True)

def test_unknown_node_rejected_everywhere():
    g = northharvest_graph()
    with pytest.raises(UnknownNode): g.neighbours("NOPE")
    with pytest.raises(UnknownNode): g.shortest_path("NH-EAST", "NOPE")
    with pytest.raises(UnknownNode): g.add_edge("NH-EAST", "NOPE", "owns")
    with pytest.raises(UnknownNode): g.rollup("NOPE")

def test_negative_hops_rejected():
    with pytest.raises(ValueError):
        northharvest_graph().neighbours("NH-EAST", -1)

def test_rollup_never_double_counts_shared_descendant():
    r = northharvest_graph().rollup("NH-GROUP")
    assert len(r["members"]) == len(set(r["members"]))

def test_path_never_routes_through_restricted():
    g = northharvest_graph()
    p = g.shortest_path("NH-GROUP", "LEG-1")
    assert p is not None and p[-1][2] == "LEG-1"  # endpoint allowed
    assert all(hop[0] != "LEG-1" for hop in p)    # never a through-node
