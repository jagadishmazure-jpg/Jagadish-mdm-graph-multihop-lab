"""Fictional NorthHarvest entity graph (diamond hierarchy included)."""
from .core import Graph, Node

def northharvest_graph() -> Graph:
    g = Graph()
    for n in [Node("NH-GROUP", "customer", "Harvest Group", 0),
              Node("NH-EAST", "customer", "Harvest East", 100),
              Node("NH-WEST", "customer", "Harvest West", 200),
              Node("NH-SHARED", "site", "Shared Cold Store", 50),
              Node("PER-31", "contact", "Marta Ellison"),
              Node("ACC-9", "account", "Main account"),
              Node("SUP-7", "supplier", "Orchard View Farms"),
              Node("LEG-1", "customer", "Legacy entity (legal hold)", 999, restricted=True),
              Node("ISO-1", "customer", "Isolated prospect", 10)]:
        g.add_node(n)
    g.add_edge("NH-GROUP", "NH-EAST", "parent_of")
    g.add_edge("NH-GROUP", "NH-WEST", "parent_of")
    g.add_edge("NH-EAST", "NH-SHARED", "parent_of")   # diamond: shared
    g.add_edge("NH-WEST", "NH-SHARED", "parent_of")   # descendant
    g.add_edge("NH-EAST", "PER-31", "employs")
    g.add_edge("NH-EAST", "ACC-9", "owns")
    g.add_edge("SUP-7", "NH-SHARED", "supplies")
    g.add_edge("NH-WEST", "LEG-1", "parent_of")
    return g

def demo() -> str:
    g = northharvest_graph()
    lines = ["NorthHarvest entity graph", "=" * 44,
             f"2-hop neighbours of NH-GROUP: {sorted(g.neighbours('NH-GROUP', 2))}",
             f"Path SUP-7 -> PER-31: {g.shortest_path('SUP-7', 'PER-31')}",
             f"Rollup NH-GROUP: {g.rollup('NH-GROUP')}",
             f"Components: {g.components()}",
             f"Hierarchy cycle? {g.has_cycle()}",
             "Note: LEG-1 (restricted) is invisible to traversal by default; "
             "rollup is a steward function and includes it — see README limits."]
    return "\n".join(lines)
