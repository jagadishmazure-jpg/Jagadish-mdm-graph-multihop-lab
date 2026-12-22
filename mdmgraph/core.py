"""Entity graph: relationships as first-class master data.

Nodes are golden entities (customer, site, contact, account, product);
edges are typed relationships. Questions MDM must answer:
  k-hop neighbours - who/what is connected within N steps?
  shortest path    - how is A related to B, hop by hop?
  rollup           - total revenue under a parent, counting every
                     descendant once even in a diamond hierarchy
  components       - which entities form disconnected islands?
Traversal is breadth-first with a visited set: cycles cannot loop
forever and shared descendants cannot double-count.
"""
from __future__ import annotations
from collections import deque
from dataclasses import dataclass, field

class UnknownNode(Exception): pass

@dataclass
class Node:
    key: str
    kind: str
    name: str
    revenue: float = 0.0
    restricted: bool = False    # e.g. legal-hold entity

@dataclass(frozen=True)
class Edge:
    src: str
    dst: str
    kind: str                   # owns / employs / supplies / located_at / parent_of

class Graph:
    def __init__(self):
        self.nodes = {}
        self.edges = []
        self._adj = {}

    def add_node(self, node: Node):
        if node.key in self.nodes:
            raise ValueError(f"duplicate node {node.key}")
        self.nodes[node.key] = node
        self._adj.setdefault(node.key, [])
        return node

    def add_edge(self, src, dst, kind):
        for k in (src, dst):
            if k not in self.nodes:
                raise UnknownNode(k)
        e = Edge(src, dst, kind)
        self.edges.append(e)
        self._adj[src].append((dst, kind))
        self._adj[dst].append((src, kind))   # relationships traverse both ways
        return e

    def _require(self, key):
        if key not in self.nodes:
            raise UnknownNode(key)

    def neighbours(self, key, hops=1, include_restricted=False) -> dict:
        """{node_key: distance} within `hops`, excluding the start.
        Restricted nodes are neither returned nor traversed through
        unless explicitly included."""
        self._require(key)
        if hops < 0:
            raise ValueError("hops cannot be negative")
        dist = {key: 0}
        queue = deque([key])
        while queue:
            cur = queue.popleft()
            if dist[cur] == hops:
                continue
            for nxt, _kind in self._adj[cur]:
                if nxt in dist:
                    continue
                if self.nodes[nxt].restricted and not include_restricted:
                    continue
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
        del dist[key]
        return dist

    def shortest_path(self, a, b, include_restricted=False):
        """List of (from, edge_kind, to) hops, [] if same node,
        None if unreachable. Restricted nodes block the path."""
        self._require(a); self._require(b)
        if a == b:
            return []
        prev = {a: None}
        queue = deque([a])
        while queue:
            cur = queue.popleft()
            for nxt, kind in self._adj[cur]:
                if nxt in prev:
                    continue
                if self.nodes[nxt].restricted and not include_restricted and nxt != b:
                    continue
                prev[nxt] = (cur, kind)
                if nxt == b:
                    path, node = [], b
                    while prev[node] is not None:
                        frm, k = prev[node]
                        path.append((frm, k, node)); node = frm
                    return list(reversed(path))
                queue.append(nxt)
        return None

    def descendants(self, key, kind="parent_of") -> set:
        """Directed closure over one edge kind (hierarchy)."""
        self._require(key)
        seen, stack = set(), [key]
        while stack:
            cur = stack.pop()
            for e in self.edges:
                if e.src == cur and e.kind == kind and e.dst not in seen:
                    seen.add(e.dst); stack.append(e.dst)
        return seen

    def rollup(self, key, kind="parent_of") -> dict:
        """Revenue of key + all descendants, each counted once."""
        members = self.descendants(key, kind) | {key}
        return {"root": key, "members": sorted(members),
                "total_revenue": round(sum(self.nodes[m].revenue for m in members), 2)}

    def components(self) -> list:
        seen, out = set(), []
        for key in self.nodes:
            if key in seen:
                continue
            comp = set(self.neighbours(key, hops=10**6, include_restricted=True)) | {key}
            seen |= comp
            out.append(sorted(comp))
        return sorted(out)

    def has_cycle(self, kind="parent_of") -> bool:
        """Directed cycle check over hierarchy edges (iterative DFS)."""
        WHITE, GREY, BLACK = 0, 1, 2
        colour = {k: WHITE for k in self.nodes}
        for start in self.nodes:
            if colour[start] != WHITE:
                continue
            stack = [(start, iter([e.dst for e in self.edges
                                    if e.src == start and e.kind == kind]))]
            colour[start] = GREY
            while stack:
                node, it = stack[-1]
                advanced = False
                for nxt in it:
                    if colour[nxt] == GREY:
                        return True
                    if colour[nxt] == WHITE:
                        colour[nxt] = GREY
                        stack.append((nxt, iter([e.dst for e in self.edges
                                                  if e.src == nxt and e.kind == kind])))
                        advanced = True
                        break
                if not advanced:
                    colour[node] = BLACK
                    stack.pop()
        return False
