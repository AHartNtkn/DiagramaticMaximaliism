#!/usr/bin/env python3
"""Verify the five-value tree/cycle separation used in the Q24 analysis.

Run with Python 3.10 or newer; no third-party packages are required:

    python q24_verify.py

The four binary tables are graphs of three indicator maps and one
permutation.  The set-valued majority below gives pin bound two on forests.
A planar gadget with one cycle realizes partial Boolean addition, so this
library has no uniform bound on the diagrams allowed in Q24.

This verifies that separation.  It does not decide Q24 for a general library.
"""

from __future__ import annotations

import argparse
import itertools
import json
from functools import lru_cache


Value = str
D: tuple[Value, ...] = ("a", "b", "c", "0", "1")
B: tuple[Value, ...] = ("0", "1")
MAPS: dict[str, dict[Value, Value]] = {
    f"f_{letter}": {x: "1" if x == letter else "0" for x in D}
    for letter in ("a", "b", "c")
}
MAPS["p"] = {"a": "a", "b": "b", "c": "c", "0": "1", "1": "0"}


def q(t: tuple[Value, Value, Value]) -> frozenset[Value]:
    """The majority value, or both Boolean values when all inputs differ."""
    for x in t:
        if t.count(x) >= 2:
            return frozenset((x,))
    return frozenset(B)


def verify_local_supports() -> dict[str, int]:
    triples = tuple(itertools.product(D, repeat=3))
    for t in triples:
        assert q(t), ("empty q value", t)
        for a in D:
            if t.count(a) >= 2:
                assert q(t) == frozenset((a,)), ("NU identity", t, a)

    map_checks = 0
    for name, mapping in MAPS.items():
        for t in triples:
            image = frozenset(mapping[x] for x in q(t))
            target = q(tuple(mapping[x] for x in t))
            assert image == target, (name, t, image, target)
            map_checks += 1

    equality_checks = 0
    for arity in (1, 2, 3):
        equality = tuple((x,) * arity for x in D)
        for t in triples:
            possible = q(t)
            for port in range(arity):
                for value in possible:
                    assert any(
                        row[port] == value
                        and all(entry in possible for entry in row)
                        for row in equality
                    ), ("equality support", arity, t, port, value)
            equality_checks += 1
    return {
        "near_unanimity_input_triples": len(triples),
        "map_image_equalities": map_checks,
        "equality_junction_input_triples": equality_checks,
    }


def verify_gadget() -> tuple[set[tuple[Value, Value, Value]], dict[str, object]]:
    """Eliminate the central value x in the actual cyclic gadget."""
    fa, fb, fc, p = (MAPS[name] for name in ("f_a", "f_b", "f_c", "p"))
    fixed = {x for x in D if p[x] == x}
    assert fixed == {"a", "b", "c"}
    one_hot = {(fa[x], fb[x], fc[x]) for x in fixed}
    assert one_hot == {("1", "0", "0"), ("0", "1", "0"), ("0", "0", "1")}

    # The third branch passes through p, complementing its Boolean value.
    addition = {(fa[x], fb[x], p[fc[x]]) for x in D if p[x] == x}
    assert addition == {("0", "0", "0"), ("1", "0", "1"), ("0", "1", "1")}
    return addition, {
        "fixed_values": sorted(fixed),
        "one_hot_table": sorted(one_hot),
        "partial_addition_table": sorted(addition),
    }


def verify_disk_embedding() -> dict[str, int]:
    """Check an explicit rotation system with all three terminals on one face.

    J0,J1,J2 are ternary equality junctions.  Every F or P vertex is a
    binary library relation.  Two distinct wires join J0 to P_loop.
    """
    edges = (
        ("J0", "P_loop"), ("J0", "P_loop"), ("J0", "J1"),
        ("J1", "F_a"), ("F_a", "T_u"), ("J1", "J2"),
        ("J2", "F_b"), ("F_b", "T_v"), ("J2", "F_c"),
        ("F_c", "P_out"), ("P_out", "T_z"),
    )
    rotation = {
        "J0": (0, 1, 2), "P_loop": (0, 1), "J1": (2, 3, 5),
        "F_a": (3, 4), "T_u": (4,), "J2": (5, 6, 8),
        "F_b": (6, 7), "T_v": (7,), "F_c": (8, 9),
        "P_out": (9, 10), "T_z": (10,),
    }
    terminals = {"T_u", "T_v", "T_z"}
    for vertex, cyclic_edges in rotation.items():
        incident = {i for i, endpoints in enumerate(edges) if vertex in endpoints}
        assert set(cyclic_edges) == incident and len(cyclic_edges) == len(incident)
        expected_degree = 1 if vertex in terminals else (3 if vertex.startswith("J") else 2)
        assert len(cyclic_edges) == expected_degree

    reached = {"J0"}
    while True:
        enlarged = reached | {
            endpoint for edge in edges if reached.intersection(edge) for endpoint in edge
        }
        if enlarged == reached:
            break
        reached = enlarged
    assert reached == set(rotation)

    unseen = {(vertex, i) for i, edge in enumerate(edges) for vertex in edge}
    faces: list[list[tuple[str, int]]] = []
    while unseen:
        start = min(unseen)
        dart = start
        face: list[tuple[str, int]] = []
        while True:
            assert dart in unseen
            unseen.remove(dart)
            face.append(dart)
            vertex, edge_index = dart
            left, right = edges[edge_index]
            other = right if vertex == left else left
            around = rotation[other]
            dart = (other, around[(around.index(edge_index) + 1) % len(around)])
            if dart == start:
                break
        faces.append(face)
    assert len(rotation) - len(edges) + len(faces) == 2
    assert any(terminals <= {vertex for vertex, _ in face} for face in faces)
    return {"vertices": len(rotation), "wires": len(edges), "faces": len(faces)}


def verify_conflict_trees(
    addition: set[tuple[Value, Value, Value]], max_leaves: int
) -> list[dict[str, int]]:
    @lru_cache(maxsize=None)
    def relation(leaves: int) -> frozenset[tuple[Value, ...]]:
        # Each tuple lists all leaf inputs, followed by the root output.
        if leaves == 1:
            # This is the Boolean state space passed to a parent P gate.
            # We report actual composed gadgets only for leaves >= 2;
            # an unrestricted bare equality wire would also allow a,b,c.
            return frozenset((x, x) for x in B)
        left = leaves // 2
        return frozenset(
            lrow[:-1] + rrow[:-1] + (output,)
            for lrow in relation(left)
            for rrow in relation(leaves - left)
            for x, y, output in addition
            if lrow[-1] == x and rrow[-1] == y
        )

    result = []
    for leaves in range(2, max_leaves + 1):
        rows = relation(leaves)
        expected = {
            inputs + (str(sum(map(int, inputs))),)
            for inputs in itertools.product(B, repeat=leaves)
            if sum(map(int, inputs)) <= 1
        }
        assert set(rows) == expected
        assert rows, ("initially unsatisfiable diagram", leaves)
        pins = ("0",) * leaves + ("1",)
        full = (1 << len(pins)) - 1
        for selected in range(full + 1):
            feasible = any(
                all(not (selected >> i & 1) or row[i] == pins[i] for i in range(len(pins)))
                for row in rows
            )
            assert feasible == (selected != full), (leaves, selected, feasible)
        result.append({"inputs": leaves, "feasible_rows": len(rows), "minimal_conflict": len(pins)})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-leaves", type=int, default=8)
    args = parser.parse_args()
    if args.max_leaves < 2:
        parser.error("--max-leaves must be at least two")
    local = verify_local_supports()
    addition, tables = verify_gadget()
    embedding = verify_disk_embedding()
    conflicts = verify_conflict_trees(addition, args.max_leaves)
    print(json.dumps({"verified": True, "local": local, "gadget": tables,
                      "disk_embedding": embedding, "conflict_trees": conflicts}, indent=2))


if __name__ == "__main__":
    main()
