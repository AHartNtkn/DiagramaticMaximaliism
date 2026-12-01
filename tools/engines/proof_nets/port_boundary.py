#!/usr/bin/env python3
"""Finite counterexample to ordinary endpoint joining for general graph rules.

The three DPO rules preserve every vertex and delete one ordinary edge:
1. Two distinct vertices each have an ordinary loop: delete either loop.
2. Two ordinary loops at one vertex: delete one loop.
3. An ordinary non-loop edge: delete it.
An additional marker edge label is untouched by all three rules.
"""
from collections import deque
from itertools import permutations, combinations
import json


def state(vertices, edges):
    if type(vertices) is not int or vertices < 0:
        raise ValueError("invalid vertex count")
    for label, a, b in edges:
        if label not in ("ordinary", "marker") or not (0 <= a < vertices and 0 <= b < vertices):
            raise ValueError("invalid edge")
    return vertices, tuple(sorted(edges))


def successors(graph):
    count, edges = graph
    loops = [i for i, (label, a, b) in enumerate(edges) if label == "ordinary" and a == b]
    for i, (label, a, b) in enumerate(edges):
        if label != "ordinary":
            continue
        if a != b:
            yield {"rule": "delete_nonloop", "edge_index": i}, state(count, edges[:i] + edges[i+1:])
        elif len(loops) >= 2:
            other = next(j for j in loops if j != i)
            rule = "merge_parallel_loops" if edges[other][1] == a else "delete_one_of_two_loops"
            yield {"rule": rule, "edge_index": i, "retained_loop_index": other}, state(count, edges[:i] + edges[i+1:])


def isomorphic(left, right, fix_vertices=False):
    if left[0] != right[0] or len(left[1]) != len(right[1]):
        return False
    maps = [tuple(range(left[0]))] if fix_vertices else permutations(range(left[0]))
    return any(tuple(sorted((label, p[a], p[b]) for label, a, b in left[1])) == right[1] for p in maps)


def normal_forms(graph):
    pending, visited, normal = deque([graph]), {graph}, set()
    while pending:
        g = pending.popleft()
        children = list(successors(g))
        if not children:
            normal.add(g)
        for _, child in children:
            if len(child[1]) != len(g[1]) - 1:
                raise ValueError("rule violates the termination ranking")
            if child not in visited:
                visited.add(child)
                pending.append(child)
    return sorted(normal)


def verify():
    bare = state(2, [("ordinary", 0, 0), ("ordinary", 1, 1)])
    marked = state(2, [*bare[1], ("marker", 0, 0)])
    a, b = normal_forms(bare)
    x, y = normal_forms(marked)
    if not isomorphic(a, b) or isomorphic(a, b, fix_vertices=True):
        raise ValueError("bare critical pair does not have the stated distinction")
    if isomorphic(x, y) or list(successors(x)) or list(successors(y)):
        raise ValueError("marker did not give distinct irreducible graphs")
    # Independent finite sanity check of the general proof for the unmarked
    # signature: every directed simple graph on three named vertices.
    slots = [("ordinary", i, j) for i in range(3) for j in range(3)]
    checked = 0
    for size in range(len(slots) + 1):
        for es in combinations(slots, size):
            forms = normal_forms(state(3, es))
            if not all(isomorphic(forms[0], f) for f in forms):
                raise ValueError("unmarked counterexample contradicts the claimed normal-form classification")
            checked += 1
    return {"ok": True, "base_graphs_checked": checked,
            "bare_peak_joinable_modulo_isomorphism": True,
            "bare_peak_strongly_joinable": False,
            "extended_normal_forms": len(normal_forms(marked)),
            "extended_normal_forms_isomorphic": False,
            "source": marked, "left_normal": x, "right_normal": y}


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
