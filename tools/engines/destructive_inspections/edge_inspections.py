"""Choose sufficient edge inspections to retain requested native vertex values."""
from __future__ import annotations

from collections import deque
import itertools
from typing import Any

from retention import (RowBasis, check_certificate, compile_source, graph_source,
                       synthesize, xor_selected)


def validate(spec: dict[str, Any]) -> tuple[int, int, list[int], list[dict[str, Any]]]:
    names = spec["vertices"]
    if not isinstance(names, list) or not names or len(set(names)) != len(names):
        raise ValueError("vertices must be a nonempty list of distinct names")
    if any(not isinstance(x, str) or not x for x in names):
        raise ValueError("vertex names must be nonempty strings")
    n = len(names)
    root = spec["root"]
    targets = spec["targets"]
    if type(root) is not int or not 0 <= root < n:
        raise ValueError("invalid anchor")
    if (not isinstance(targets, list) or len(set(targets)) != len(targets)
            or any(type(x) is not int or not 0 <= x < n for x in targets)):
        raise ValueError("targets must be distinct vertex indices")
    edges = spec["edges"]
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")
    ids = set()
    for edge in edges:
        if not isinstance(edge["id"], str) or not edge["id"] or edge["id"] in ids:
            raise ValueError("edge IDs must be unique nonempty strings")
        ids.add(edge["id"])
        if any(type(edge[k]) is not int or not 0 <= edge[k] < n for k in ("u", "v")):
            raise ValueError("invalid endpoint")
        if edge["u"] == edge["v"]:
            raise ValueError("this graph format excludes self loops")
        if type(edge["cost"]) is not int or edge["cost"] <= 0:
            raise ValueError("acquisition weights must be positive integers")
    return n, root, targets, edges


def rooted_paths(n: int, edges: list[dict[str, Any]], selected: list[int],
                 root: int) -> dict[int, list[int]]:
    adjacent: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for index in selected:
        edge = edges[index]
        adjacent[edge["u"]].append((edge["v"], index))
        adjacent[edge["v"]].append((edge["u"], index))
    paths: dict[int, list[int]] = {root: []}
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for v, index in adjacent[u]:
            if v not in paths:
                paths[v] = paths[u] + [index]
                queue.append(v)
    return paths


def minimum_tree(n: int, edges: list[dict[str, Any]], vertices: set[int]) -> list[int]:
    parent = list(range(n))

    def find(v: int) -> int:
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    selected = []
    for index in sorted(range(len(edges)), key=lambda i: (edges[i]["cost"], i)):
        edge = edges[index]
        u, v = edge["u"], edge["v"]
        if u not in vertices or v not in vertices:
            continue
        a, b = find(u), find(v)
        if a != b:
            parent[a] = b
            selected.append(index)
    return sorted(selected)


def choose_edges(n: int, edges: list[dict[str, Any]], root: int,
                 targets: list[int]) -> tuple[list[int] | None, str]:
    available_paths = rooted_paths(n, edges, list(range(len(edges))), root)
    if any(t not in available_paths for t in targets):
        return None, "unanchored_native_component"
    terminals = set(targets) | {root}
    if terminals == {root}:
        return [], "no_relative_value_needed"
    reachable = set(available_paths)
    if terminals == reachable:
        return minimum_tree(n, edges, reachable), "minimum_spanning_tree"
    native_indices = [i for i, e in enumerate(edges) if e["u"] in reachable]
    if len(native_indices) == len(reachable) - 1:
        union = sorted({i for t in targets for i in available_paths[t]})
        return union, "unique_tree_terminal_paths"
    # Exact, finite optimizer for the general terminal-connection objective.
    # The polynomial claims in the report do not include this case.
    best = native_indices
    best_cost = sum(edges[i]["cost"] for i in best)
    for bits in range(1 << len(native_indices)):
        chosen = [native_indices[j] for j in range(len(native_indices)) if bits >> j & 1]
        cost = sum(edges[i]["cost"] for i in chosen)
        if cost >= best_cost:
            continue
        paths = rooted_paths(n, edges, chosen, root)
        if all(t in paths for t in targets):
            best, best_cost = chosen, cost
    return sorted(best), "exact_terminal_subgraph_enumeration"


def construct(spec: dict[str, Any]) -> dict[str, Any]:
    n, root, targets, edges = validate(spec)
    source = graph_source(n, [(e["u"], e["v"]) for e in edges], root,
                          targets, spec.get("title", "weighted graph"))
    selected, method = choose_edges(n, edges, root, targets)
    if selected is None:
        certificate = synthesize(source)
        if certificate["status"] != "impossible":
            raise AssertionError("graph and matrix obstruction disagree")
        return {"status": "impossible", "method": method, "source": source,
                "certificate": certificate}
    compiled = compile_source(source)
    a = list(compiled.sensor_rows)
    b = list(compiled.release_rows)
    t = list(compiled.target_rows)
    paths = rooted_paths(n, edges, selected, root)
    records = []
    if set(targets) == set(range(n)):
        # Raw tree values attain the retained-bit bound and use one update
        # per retained cell after the executor's explicit initialization.
        records = [{"row": a[i], "sensor_coefficients": 1 << i} for i in selected]
        record_kind = "raw_tree_edges"
    else:
        # One accumulator for each requested coordinate other than the anchor.
        for target in targets:
            if target == root:
                continue
            coefficients = sum(1 << i for i in paths[target])
            records.append({"row": xor_selected(a, coefficients),
                            "sensor_coefficients": coefficients})
        record_kind = "terminal_path_parities"
    rows = [r["row"] for r in records]
    basis = RowBasis(rows + b)
    decoder = [basis.express(row) for row in t]
    acquisition = sorted({i for r in records for i in range(len(a))
                          if r["sensor_coefficients"] >> i & 1})
    certificate = {"status": "possible", "n": n,
        "sensor_gates": list(compiled.probes), "sensor_rows": a,
        "release_rows": b, "target_rows": t, "records": records,
        "acquisition": acquisition, "decoder_coefficients": decoder,
        "retained_bits": len(targets) - int(root in targets),
        "acquisition_count": len(acquisition), "release_count": 1,
        "acquisition_optimality": "minimum weighted terminal connection"}
    check_certificate(source, certificate)
    return {"status": "possible", "method": method, "source": source,
            "certificate": certificate, "record_kind": record_kind,
            "selected_edge_ids": [edges[i]["id"] for i in acquisition],
            "acquisition_cost": sum(edges[i]["cost"] for i in acquisition),
            "retained_bits": len(records),
            "accumulator_updates": sum(r["sensor_coefficients"].bit_count() for r in records),
            "initialization_writes": len(records),
            "terminal_paths": {str(v): [edges[i]["id"] for i in paths[v]] for v in targets}}
