# minimum-spanning-tree-kruskal

Minimum spanning tree via Kruskal's algorithm, built entirely from
scratch: given a connected, undirected, weighted graph, finds a
subset of edges of minimum total weight that connects every vertex
with no cycles.

## Decisions worth knowing

- **Edges are considered cheapest-first, each one taken unless it
  would close a cycle** - checked via union-find (with path
  compression and union by rank): two vertices are already
  connected exactly when they share the same root, so attempting
  to union them again is the cycle signal.
- **The greedy strategy is provably optimal for this problem** -
  unlike many greedy algorithms, which only find a locally good
  answer. This is verified empirically here too, not just assumed:
  the test suite checks Kruskal's result against an *exhaustive*
  search over every combination of n-1 edges that forms a connected
  subgraph, for many random graphs.
- **A disconnected graph raises `MSTError` rather than returning a
  partial forest** - since "minimum spanning tree" is only
  meaningful when a spanning tree actually exists; silently
  returning the minimum spanning *forest* instead would hide that
  distinction from a caller who didn't check connectivity first.

## Usage

```python
from minimum_spanning_tree_kruskal import minimum_spanning_tree, total_weight

vertices = ["A", "B", "C", "D"]
edges = [("A", "B", 1), ("B", "C", 2), ("C", "D", 3), ("A", "D", 4), ("A", "C", 5)]
tree = minimum_spanning_tree(vertices, edges)
total_weight(tree)  # 6
```

## Tests

`pytest` (6 tests) plus an end-to-end demo: a fiber-cable network-
planning scenario across 6 towns, a classic cycle-graph example,
error handling for disconnected and empty graphs, and 50+ random
connected graphs matched against an exhaustive brute-force search
over every spanning-subgraph combination.

- `test_many_random_connected_graphs_match_an_exhaustive_search` is
  the strongest available correctness check - confirming the
  greedy cheapest-edge-first strategy, gated by union-find cycle
  detection, actually reaches the global optimum rather than a
  merely locally reasonable tree.

## Known limitations

- The exhaustive brute-force cross-check used in testing is
  combinatorial in the number of edges, so it's only run on small
  graphs (up to 6 vertices); the Kruskal implementation itself
  scales to much larger graphs in O(E log E) time (dominated by
  sorting the edges).
- Only undirected graphs are supported; there's no equivalent
  notion of a "minimum spanning arborescence" for directed graphs
  here.
