"""Minimum spanning tree via Kruskal's algorithm, built from
scratch: given a connected, undirected, weighted graph, finds a
subset of edges of minimum total weight that connects every vertex
with no cycles - by greedily considering edges from lightest to
heaviest, taking each one that doesn't close a cycle (checked via
union-find with path compression and union by rank)."""

from __future__ import annotations

__all__ = ["MSTError", "minimum_spanning_tree", "total_weight"]


class _DisjointSet:
    """Union-find with path compression and union by rank, used to
    detect cheaply whether adding an edge would close a cycle: two
    vertices are already connected exactly when they share the
    same root."""

    def __init__(self, vertices) -> None:
        self._parent = {v: v for v in vertices}
        self._rank = {v: 0 for v in vertices}

    def find(self, vertex):
        root = vertex
        while self._parent[root] != root:
            root = self._parent[root]
        # Path compression: point every visited node straight at
        # the root, so future finds along this path are O(1).
        while self._parent[vertex] != root:
            self._parent[vertex], vertex = root, self._parent[vertex]
        return root

    def union(self, a, b) -> bool:
        """Merges the sets containing `a` and `b`. Returns False
        (without merging) if they were already in the same set -
        that's exactly the signal that this edge would close a
        cycle."""
        root_a, root_b = self.find(a), self.find(b)
        if root_a == root_b:
            return False

        if self._rank[root_a] < self._rank[root_b]:
            root_a, root_b = root_b, root_a
        self._parent[root_b] = root_a
        if self._rank[root_a] == self._rank[root_b]:
            self._rank[root_a] += 1

        return True


class MSTError(ValueError):
    pass


def minimum_spanning_tree(
    vertices: list, edges: list[tuple[object, object, float]]
) -> list[tuple[object, object, float]]:
    """Returns the edges of a minimum spanning tree of the graph
    given by `vertices` and `edges` (each a (u, v, weight) triple),
    via Kruskal's algorithm: sort all edges by weight ascending,
    then take each edge whose two endpoints are not already
    connected (via union-find), until every vertex is connected.
    Raises MSTError if the graph is disconnected (no spanning tree
    exists) or `vertices` is empty."""
    if not vertices:
        raise MSTError("there must be at least one vertex")

    disjoint_set = _DisjointSet(vertices)
    tree_edges: list[tuple[object, object, float]] = []

    for u, v, weight in sorted(edges, key=lambda edge: edge[2]):
        if disjoint_set.union(u, v):
            tree_edges.append((u, v, weight))
            if len(tree_edges) == len(vertices) - 1:
                break

    if len(tree_edges) != len(vertices) - 1:
        raise MSTError("the graph is not connected; no spanning tree exists")

    return tree_edges


def total_weight(edges: list[tuple[object, object, float]]) -> float:
    """The sum of weights of a list of (u, v, weight) edges - a
    small convenience for reporting an MST's total cost."""
    return sum(weight for _, _, weight in edges)
