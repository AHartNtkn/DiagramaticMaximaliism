#!/usr/bin/env python3
"""Finite audit of the induced-hypercube routing proved in Q39-resolution.md.

Run with Python 3.10+:
    python3 Q39-verify.py

This checks the finite construction; it is not a decision procedure for Q39.
No third-party packages are required.
"""

from itertools import permutations, product
from random import Random


def balanced(bit):
    return (1, 1, 1, 1, 0, 0, 0, 0) if bit == 0 else (0, 0, 0, 0, 1, 1, 1, 1)


def bits(number, width):
    return tuple((number >> j) & 1 for j in reversed(range(width)))


def permutation(cube_word, dimension):
    result = []
    for coordinate in range(dimension):
        pair = [2 * coordinate + 1, 2 * coordinate + 2]
        if (cube_word >> coordinate) & 1:
            pair.reverse()
        result.extend(pair)
    return tuple(result)


def adjacent_permutations(left, right):
    differences = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
    if len(differences) != 2:
        return False
    i, j = differences
    return j == i + 1 and left[i] == right[j] and left[j] == right[i]


def audit_routing(n, edges, colors):
    assert n >= 1 and len(colors) == n
    edges = tuple(sorted(tuple(sorted(edge)) for edge in edges))
    assert len(edges) == len(set(edges))
    neighbors = [[] for _ in range(n)]
    for u, v in edges:
        assert 0 <= u < v < n and colors[u] != colors[v]
        neighbors[u].append(v)
        neighbors[v].append(u)
    for row in neighbors:
        row.sort()
    degree = max(1, max(map(len, neighbors)))
    width = max(1, (n - 1).bit_length())
    dimension = 24 * width + degree + 1
    color_coordinate = degree
    words = [bits(v, width) for v in range(n)]

    def vertex_mask(v):
        mask = colors[v] << color_coordinate
        for i, bit in enumerate(words[v]):
            start = degree + 1 + 24 * i
            for j, value in enumerate(balanced(bit)):
                mask |= value << (start + j)
        return mask

    def edge_mask(u, v):
        mask = 0
        for i, (a, b) in enumerate(zip(words[u], words[v])):
            start = degree + 1 + 24 * i
            for offset, bit in ((8, a), (16, b)):
                for j, value in enumerate(balanced(bit)):
                    mask |= value << (start + offset + j)
        return mask

    base = [vertex_mask(v) for v in range(n)]
    names = {value: ("vertex", v) for v, value in enumerate(base)}
    assert len(names) == n
    expected = {value: set() for value in base}
    longest = 0
    for u, v in edges:
        p = neighbors[u].index(v)
        q = neighbors[v].index(u)
        register = edge_mask(u, v)
        register_coordinates = [j for j in range(dimension) if (register >> j) & 1]
        vertex_difference = base[u] ^ base[v] ^ (1 << color_coordinate)
        changed_vertex_coordinates = [
            j for j in range(dimension) if (vertex_difference >> j) & 1
        ]
        actions = [p] + register_coordinates
        if p != q:
            actions += [p, q]
        actions += changed_vertex_coordinates + [color_coordinate]
        actions += register_coordinates + [q]
        assert len(actions) % 2 == 1
        expected_length = (
            2 * register.bit_count()
            + vertex_difference.bit_count()
            + 2 * (p != q)
            + 3
        )
        assert len(actions) == expected_length
        path = [base[u]]
        for coordinate in actions:
            path.append(path[-1] ^ (1 << coordinate))
        assert path[-1] == base[v]
        longest = max(longest, len(actions))
        for step, value in enumerate(path[1:-1], 1):
            assert value not in names, ("collision", names.get(value), (u, v, step))
            names[value] = ("edge", u, v, step)
            expected[value] = set()
        for left, right in zip(path, path[1:]):
            assert (left ^ right).bit_count() == 1
            expected[left].add(right)
            expected[right].add(left)

    # Enumerating the cube neighbors is independent of the declared edge list.
    for value in names:
        actual = {
            value ^ (1 << coordinate)
            for coordinate in range(dimension)
            if value ^ (1 << coordinate) in names
        }
        assert actual == expected[value], (
            "unintended adjacency or missing edge",
            names[value],
            actual ^ expected[value],
        )
    return len(names), dimension, longest


def audit_controls():
    # The cube-to-order translation preserves and reflects adjacency.
    for dimension in range(1, 6):
        orders = [permutation(value, dimension) for value in range(1 << dimension)]
        assert len(set(orders)) == len(orders)
        for x, left in enumerate(orders):
            for y, right in enumerate(orders):
                assert adjacent_permutations(left, right) == ((x ^ y).bit_count() == 1)

    # The stated block-flip example, including its empty word.
    for blocks in range(7):
        states = list(product((0, 1), repeat=blocks))
        for x in states:
            left = tuple(
                handle
                for i, bit in enumerate(x)
                for handle in ((2 * i + 2, 2 * i + 1) if bit else (2 * i + 1, 2 * i + 2))
            )
            for y in states:
                right = tuple(
                    handle
                    for i, bit in enumerate(y)
                    for handle in ((2 * i + 2, 2 * i + 1) if bit else (2 * i + 1, 2 * i + 2))
                )
                assert adjacent_permutations(left, right) == (sum(a != b for a, b in zip(x, y)) == 1)

    # All six orders of three handles form a triangle-free six-cycle.
    orders = list(permutations((1, 2, 3)))
    adjacency = {
        order: {other for other in orders if adjacent_permutations(order, other)}
        for order in orders
    }
    assert all(len(neighbors) == 2 for neighbors in adjacency.values())
    seen, todo = set(), [orders[0]]
    while todo:
        current = todo.pop()
        if current not in seen:
            seen.add(current)
            todo.extend(adjacency[current] - seen)
    assert len(seen) == 6
    assert not any(
        b in adjacency[a] and c in adjacency[b] and a in adjacency[c]
        for a, b, c in permutations(orders, 3)
    )


def main():
    cases = 0
    total_vertices = 0
    maximum_vertices = 0
    maximum_dimension = 0
    maximum_path = 0

    def run(n, edges, colors):
        nonlocal cases, total_vertices, maximum_vertices, maximum_dimension, maximum_path
        vertices, dimension, path = audit_routing(n, edges, colors)
        cases += 1
        total_vertices += vertices
        maximum_vertices = max(maximum_vertices, vertices)
        maximum_dimension = max(maximum_dimension, dimension)
        maximum_path = max(maximum_path, path)

    # Every labelled graph on 1--4 vertices with every proper binary colouring.
    for n in range(1, 5):
        for colors in product((0, 1), repeat=n):
            possible = [(u, v) for u in range(n) for v in range(u + 1, n) if colors[u] != colors[v]]
            for selected in range(1 << len(possible)):
                run(n, [edge for j, edge in enumerate(possible) if selected >> j & 1], colors)
    exhaustive_cases = cases

    # Additional fixed-seed cases include cycles and branching degrees above 2.
    rng = Random(3901)
    for _ in range(120):
        n = rng.randrange(5, 13)
        colors = tuple(rng.randrange(2) for _ in range(n))
        edges = [
            (u, v)
            for u in range(n)
            for v in range(u + 1, n)
            if colors[u] != colors[v] and rng.random() < 0.55
        ]
        run(n, edges, colors)
    run(6, [(u, v) for u in range(3) for v in range(3, 6)], (0, 0, 0, 1, 1, 1))
    audit_controls()
    print(f"PASS: {cases} routing cases ({exhaustive_cases} exhaustive, 121 additional).")
    print(f"Checked {total_vertices} encoded vertices; largest case {maximum_vertices}.")
    print(f"Maximum cube dimension {maximum_dimension}; maximum edge-path length {maximum_path}.")
    print("All images injective; all routes odd; all induced adjacencies exact.")
    print("Cube/order translation, block-flip control, empty word, and six-cycle controls passed.")


if __name__ == "__main__":
    main()
