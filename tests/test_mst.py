import random
from itertools import combinations

import pytest

from minimum_spanning_tree_kruskal import MSTError, minimum_spanning_tree, total_weight


def _is_connected(vertices: list, edges: list[tuple]) -> bool:
    if not vertices:
        return True
    adjacency = {v: [] for v in vertices}
    for u, v, _ in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    seen = {vertices[0]}
    stack = [vertices[0]]
    while stack:
        current = stack.pop()
        for neighbor in adjacency[current]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    return len(seen) == len(vertices)


def _brute_force_mst_weight(vertices: list, edges: list[tuple]):
    n = len(vertices)
    best = None
    for combo in combinations(range(len(edges)), n - 1):
        chosen = [edges[i] for i in combo]
        if _is_connected(vertices, chosen):
            weight = sum(edge[2] for edge in chosen)
            if best is None or weight < best:
                best = weight
    return best


class TestKnownExample:
    def test_a_simple_cycle_graph(self):
        vertices = ["A", "B", "C", "D"]
        edges = [
            ("A", "B", 1), ("B", "C", 2), ("C", "D", 3),
            ("A", "D", 4), ("A", "C", 5),
        ]
        tree = minimum_spanning_tree(vertices, edges)
        assert total_weight(tree) == 6
        assert len(tree) == len(vertices) - 1

    def test_the_cheapest_edges_are_the_ones_chosen(self):
        vertices = ["A", "B", "C", "D"]
        edges = [
            ("A", "B", 1), ("B", "C", 2), ("C", "D", 3),
            ("A", "D", 4), ("A", "C", 5),
        ]
        tree = minimum_spanning_tree(vertices, edges)
        chosen_pairs = {frozenset((u, v)) for u, v, _ in tree}
        assert frozenset(("A", "D")) not in chosen_pairs
        assert frozenset(("A", "C")) not in chosen_pairs


class TestErrorCases:
    def test_an_empty_vertex_list_is_rejected(self):
        with pytest.raises(MSTError):
            minimum_spanning_tree([], [])

    def test_a_disconnected_graph_is_rejected(self):
        with pytest.raises(MSTError):
            minimum_spanning_tree(["A", "B", "C"], [("A", "B", 1)])

    def test_a_single_vertex_with_no_edges_has_an_empty_spanning_tree(self):
        assert minimum_spanning_tree(["A"], []) == []


class TestRandomStressAgainstExhaustiveBruteForce:
    def test_many_random_connected_graphs_match_an_exhaustive_search(self):
        """The core correctness property: the total weight Kruskal's
        algorithm produces must match the true minimum found by
        exhaustively checking every combination of n-1 edges that
        forms a connected (spanning) subgraph - confirming the
        greedy cheapest-edge-first strategy, gated by union-find
        cycle detection, actually reaches the global optimum rather
        than a merely locally reasonable tree."""
        rng = random.Random(1)
        checked = 0
        while checked < 60:
            n = rng.randint(2, 6)
            vertices = list(range(n))
            all_pairs = list(combinations(vertices, 2))
            rng.shuffle(all_pairs)
            num_edges = rng.randint(n - 1, len(all_pairs))
            edges = [(u, v, rng.randint(1, 20)) for u, v in all_pairs[:num_edges]]
            if not _is_connected(vertices, edges):
                continue
            expected = _brute_force_mst_weight(vertices, edges)
            assert total_weight(minimum_spanning_tree(vertices, edges)) == expected
            checked += 1
