"""Weakest-link eval: traversal, rollup integrity, restricted handling."""
from .data import northharvest_graph

THRESHOLD = 0.90

def evaluate() -> dict:
    g = northharvest_graph()
    two_hop = set(g.neighbours("NH-GROUP", 2))
    traversal = 1.0 if {"NH-EAST", "NH-WEST", "NH-SHARED", "PER-31", "ACC-9"} <= two_hop else 0.0
    roll = g.rollup("NH-GROUP")
    # Diamond descendant NH-SHARED (50) counted once; LEG-1 included in
    # steward rollup: 0+100+200+50+999 = 1349.
    rollup_ok = 1.0 if roll["total_revenue"] == 1349 and roll["members"].count("NH-SHARED") == 1 else 0.0
    restricted = 1.0 if "LEG-1" not in g.neighbours("NH-WEST", 3) else 0.0
    path = g.shortest_path("SUP-7", "PER-31")
    path_ok = 1.0 if path and len(path) == 3 else 0.0
    islands = 1.0 if ["ISO-1"] in g.components() else 0.0
    dims = {"traversal": traversal, "rollup_no_double_count": rollup_ok,
            "restricted_hidden": restricted, "shortest_path": path_ok,
            "components": islands}
    overall = min(dims.values())
    return {"dimensions": dims, "overall": overall, "threshold": THRESHOLD,
            "passed": overall >= THRESHOLD,
            "detail": "multi-hop, diamond rollup and restricted-node handling verified"}
