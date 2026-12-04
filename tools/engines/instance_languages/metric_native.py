"""Derive the edge cuts of an unweighted partial-cube metric."""
from collections import deque


def _graph_distances(n, edges):
    adjacency = [[] for _ in range(n)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    result = []
    for source in range(n):
        row = [-1] * n
        row[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if row[v] < 0:
                    row[v] = row[u] + 1
                    queue.append(v)
        result.append(row)
    return result


def certify_metric(distance):
    """Return an exact cut certificate, or raise ``ValueError``.

    The accepted class consists exactly of shortest-path distance matrices
    of finite nonempty connected unweighted partial cubes.  A partial cube
    is a graph admitting a distance-preserving map to a Boolean hypercube.

    Return values:
      n: number of native states, numbered 0 through n-1;
      edges: all unordered native pairs at distance one;
      cuts: distinct canonical cut supports as n-bit integers; a cut and
            its complement have the same canonical support, chosen by min;
      cut_witnesses: ordered endpoint pairs (u,v), in cuts order, such that
                     membership in that cut means D(x,u) < D(x,v);
      base_codes: list indexed by native state, each entry a list of bits
                  indexed in exactly the order used by cuts.

    Every accepted pair x,y satisfies
        distance[x][y] = sum(code[x][i] != code[y][i] for i in cuts).
    """
    if not isinstance(distance, (list, tuple)) or not distance:
        raise ValueError("distance must be a nonempty square matrix")
    n = len(distance)
    for x, row in enumerate(distance):
        if not isinstance(row, (list, tuple)) or len(row) != n:
            raise ValueError(f"row {x} does not have length {n}")
        for y, value in enumerate(row):
            if type(value) is not int:
                raise ValueError(f"distance[{x}][{y}] is not an exact integer")
            if x == y and value != 0:
                raise ValueError(f"distance[{x}][{x}] must be zero")
            if x != y and value <= 0:
                raise ValueError(f"distinct states {x},{y} need positive distance")
    for x in range(n):
        for y in range(x + 1, n):
            if distance[x][y] != distance[y][x]:
                raise ValueError(f"distance is asymmetric at {x},{y}")
    for x in range(n):
        for y in range(n):
            for z in range(n):
                if distance[x][z] > distance[x][y] + distance[y][z]:
                    raise ValueError(f"triangle inequality fails at {x},{y},{z}")

    edges = [(x, y) for x in range(n) for y in range(x + 1, n)
             if distance[x][y] == 1]
    shortest = _graph_distances(n, edges)
    for x in range(n):
        for y in range(n):
            if shortest[x][y] < 0:
                raise ValueError("the graph of distance-one pairs is disconnected")
            if shortest[x][y] != distance[x][y]:
                raise ValueError(
                    f"distance-one graph gives distance {shortest[x][y]} at "
                    f"{x},{y}, but the input gives {distance[x][y]}")

    full = (1 << n) - 1
    witnesses = {}
    for u, v in edges:
        support = 0
        for x in range(n):
            if distance[x][u] == distance[x][v]:
                raise ValueError(
                    f"state {x} is equidistant from edge endpoints {u},{v}; "
                    "the graph is not a partial cube")
            if distance[x][u] < distance[x][v]:
                support |= 1 << x
        if support == 0 or support == full:
            raise ValueError(f"edge {u},{v} gave a constant cut")
        canonical = min(support, full ^ support)
        if canonical not in witnesses:
            witnesses[canonical] = (u, v) if canonical == support else (v, u)
    cuts = sorted(witnesses)
    base_codes = [[(support >> x) & 1 for support in cuts]
                  for x in range(n)]
    for x in range(n):
        for y in range(x + 1, n):
            readback = sum(a != b for a, b in zip(base_codes[x], base_codes[y]))
            if readback != distance[x][y]:
                raise ValueError(
                    f"edge-cut readback gives {readback} at {x},{y}, "
                    f"but the input gives {distance[x][y]}; "
                    "the graph is not a partial cube")
    if len(cuts) > n - 1:
        raise AssertionError("a certified partial cube has at most n-1 cuts")
    return {"n": n, "edges": edges, "cuts": cuts,
            "cut_witnesses": [witnesses[support] for support in cuts],
            "base_codes": base_codes}
