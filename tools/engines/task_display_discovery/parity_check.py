#!/usr/bin/env python3
"""Independent source-bound checker for interval-XOR certificates.

Usage:
  python parity_check.py task.json certificate.json
  python parity_check.py task.json certificate.json --exhaustive-states

This checker imports no producer code.  Structural verification proves all
word states at every n by XOR-mask equalities.  --exhaustive-states also
checks all 2**n states directly against the independently supplied original
source presentation, every prefix query, and every named raw-bit edit.
Exhaustive negative/optimality certificates must provide one correct cost
triple for every Prüfer code; missing, altered, or extra records are rejected.
The source must declare explicit-unshared-routes.  The route storage budget
and full lexicographic optimum refer to that implementation subclass, not
to arbitrary compressed routing programs.  The dynamic query/write
frontier remains valid for arbitrary exact adaptive interval readers when
no additional routing budget is imposed.
"""

import argparse
from collections import deque
import itertools
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_json(raw):
    def unique_keys(pairs):
        values = {}
        for key, value in pairs:
            if key in values:
                raise ValueError(f"Repeated JSON key {key!r}")
            values[key] = value
        return values

    return json.loads(raw, object_pairs_hook=unique_keys)


def original_task(path):
    raw = Path(path).read_bytes()
    task = parse_json(raw)
    fields = {"schema", "n", "presentation", "query", "edit", "admissible_designs", "budgets", "routing"}
    if not isinstance(task, dict) or set(task) != fields or not isinstance(task["budgets"], dict):
        raise ValueError("Expected a complete prefix-parity task and a budget object")
    require(task.get("schema") in ("prefix-parity/1", "q119-prefix-parity-v1"), "Wrong task schema")
    require(type(task.get("n")) is int and task["n"] > 0, "Invalid n")
    require(task.get("presentation") in ("raw-bits", "cumulative-parities"), "Unknown presentation")
    require(task.get("query") == "read-named-prefix-parity", "Wrong query")
    require(task.get("edit") == "flip-named-raw-bit", "Wrong edit")
    require(task.get("admissible_designs") == "interval-xor", "Wrong design class")
    require(task.get("routing") == "explicit-unshared-routes", "Wrong routing contract")
    budgets = task.get("budgets", {})
    required = {"dynamic_bit_cells", "query_bit_inspections", "edit_bit_writes"}
    require(required <= set(budgets) <= required | {"static_route_entries"}, "Invalid budget names")
    require(all(type(value) is int and value >= 0 for value in budgets.values()), "Invalid budget value")
    return {**task, "schema": "prefix-parity/1"}


def tree_from_code(code, n):
    # Intentionally independent decoding: find the smallest remaining label
    # absent from the remaining code; do not use the producer's degree heap.
    remaining_vertices = set(range(n + 1))
    remaining_code = list(code)
    edges = []
    while remaining_code:
        present = set(remaining_code)
        leaf = min(remaining_vertices - present)
        label = remaining_code.pop(0)
        edges.append((min(leaf, label), max(leaf, label)))
        remaining_vertices.remove(leaf)
    a, b = sorted(remaining_vertices)
    edges.append((a, b))
    return tuple(sorted(edges))


def measured(n, edges):
    require(len(edges) == n and len(set(edges)) == n, "Not n distinct edges")
    require(
        all(type(a) is int and type(b) is int and 0 <= a < b <= n for a, b in edges), "Invalid edge endpoint"
    )
    adjacency = [set() for _ in range(n + 1)]
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    distance = [None] * (n + 1)
    distance[0] = 0
    queue = deque([0])
    while queue:
        current = queue.popleft()
        for other in adjacency[current]:
            if distance[other] is None:
                distance[other] = distance[current] + 1
                queue.append(other)
    require(all(d is not None for d in distance), "Disconnected graph")
    cut_counts = []
    for split in range(1, n + 1):
        left = set(range(split))
        cut_counts.append(sum((a in left) != (b in left) for a, b in edges))
    return (max(distance), max(cut_counts), sum(distance) + sum(cut_counts)), distance, cut_counts


def fits(n, metrics, budgets):
    q, u, total = metrics
    return (
        n <= budgets["dynamic_bit_cells"]
        and q <= budgets["query_bit_inspections"]
        and u <= budgets["edit_bit_writes"]
        and ("static_route_entries" not in budgets or total <= budgets["static_route_entries"])
    )


def direct_source_checks(task, rows, queries, edits):
    n = task["n"]
    is_raw = task["presentation"] == "raw-bits"
    checked = 0
    for source_word in range(1 << n):
        source = [(source_word >> i) & 1 for i in range(n)]
        raw = source[:] if is_raw else [source[i] ^ (source[i - 1] if i else 0) for i in range(n)]
        prefixes = []
        accumulator = 0
        for bit in raw:
            accumulator ^= bit
            prefixes.append(accumulator)
        require(is_raw or prefixes == source, "Source round trip failed")
        cells = []
        for row in rows:
            value = 0
            for bit_index, bit in enumerate(raw):
                if row & (1 << bit_index):
                    value ^= bit
            cells.append(value)
        for i, route in enumerate(queries):
            observed = 0
            for cell in route:
                observed ^= cells[cell]
            expected = sum(source[: i + 1]) % 2 if is_raw else source[i]
            require(observed == expected, "Original-source query mismatch")
        for j, route in enumerate(edits):
            edited_source = source[:]
            if is_raw:
                edited_source[j] ^= 1
            else:
                for k in range(j, n):
                    edited_source[k] ^= 1
            edited_raw = (
                edited_source
                if is_raw
                else [edited_source[i] ^ (edited_source[i - 1] if i else 0) for i in range(n)]
            )
            edited_cells = cells[:]
            for cell in route:
                edited_cells[cell] ^= 1
            expected_cells = [sum(edited_raw[k] for k in range(n) if row & (1 << k)) % 2 for row in rows]
            require(edited_cells == expected_cells, "Original-source edit mismatch")
        checked += 1
    return {"states": checked, "queries": n * checked, "edits": n * checked}


def check_witness(task, witness, exhaustive):
    n = task["n"]
    require(
        isinstance(witness, dict)
        and set(witness)
        == {
            "edges",
            "row_masks",
            "query_routes",
            "edit_routes",
            "resources",
            "loading",
            "source_sustaining_bit_inspections",
            "source_sustaining_bit_writes",
        },
        "Unexpected display-witness fields",
    )
    edges = tuple(tuple(edge) for edge in witness["edges"])
    metrics, distance, cuts = measured(n, edges)
    rows = witness["row_masks"]
    require(
        all(type(mask) is int for mask in rows) and rows == [(1 << b) - (1 << a) for a, b in edges],
        "Wrong interval row",
    )
    queries, edits = witness["query_routes"], witness["edit_routes"]
    require(len(queries) == n and len(edits) == n, "Missing operation route")
    for i, route in enumerate(queries, start=1):
        require(len(route) == len(set(route)), "Repeated query cell")
        require(all(type(e) is int and 0 <= e < n for e in route), "Invalid query cell")
        coefficient = 0
        vertex = 0
        for e in route:
            a, b = edges[e]
            require(vertex in (a, b), "Query route breaks the displayed path")
            vertex = b if vertex == a else a
            coefficient ^= rows[e]
        require(vertex == i, "Query path ends at the wrong prefix")
        require(coefficient == (1 << i) - 1, "Query does not compute source prefix")
        require(len(route) == distance[i], "Query route is not shortest")
    for j, route in enumerate(edits):
        require(all(type(e) is int and 0 <= e < n for e in route), "Invalid edit address")
        require(len(route) == len(set(route)), "Repeated edit cell")
        require(
            sorted(route) == [e for e, row in enumerate(rows) if row & (1 << j)],
            "Edit does not implement original raw-bit flip",
        )
    q, u, total = metrics
    require(fits(n, metrics, task["budgets"]), "Witness exceeds a budget")
    address_word_bits = max(n, total).bit_length()
    expected_resources = {
        "dynamic_bit_cells": n,
        "query_bit_inspections": q,
        "query_xor_operations": q - 1,
        "query_static_address_inspections": q + 2,
        "edit_bit_inspections": u,
        "edit_bit_writes": u,
        "edit_xor_operations": u,
        "edit_static_address_inspections": u + 2,
        "static_route_entries": total,
        "static_directory_words": 4 * n,
        "static_endpoint_words": 2 * n,
        "address_word_bits": address_word_bits,
        "static_bits": (6 * n + total) * address_word_bits,
        "operation_working_address_words": 5,
        "operation_working_parity_bits": 2,
    }
    require(witness["resources"] == expected_resources, "Incorrect resource accounting")
    degree_zero = sum(a == 0 for a, _ in edges)
    if task["presentation"] == "raw-bits":
        expected_loading = {
            "source_bit_inspections": n,
            "temporary_bit_writes": n,
            "temporary_bit_inspections": 2 * n - degree_zero,
            "temporary_prefix_bits": n,
            "working_bits_beyond_prefix_array": 2,
            "xor_operations": 2 * n - 1 - degree_zero,
            "persistent_bit_writes": n,
        }
        sustaining = [1] * n
    else:
        expected_loading = {
            "source_bit_inspections": 2 * n - degree_zero,
            "temporary_bit_writes": 0,
            "temporary_bit_inspections": 0,
            "temporary_prefix_bits": 0,
            "working_bits_beyond_prefix_array": 2,
            "xor_operations": n - degree_zero,
            "persistent_bit_writes": n,
        }
        sustaining = list(range(n, 0, -1))
    expected_loading["static_word_writes"] = 6 * n + total
    expected_loading["static_endpoint_word_inspections"] = 2 * n
    expected_loading["working_address_words"] = 5
    require(witness["loading"] == expected_loading, "Incorrect loading counts")
    require(
        witness["source_sustaining_bit_inspections"] == sustaining
        and witness["source_sustaining_bit_writes"] == sustaining,
        "Incorrect source sustaining counts",
    )
    direct = direct_source_checks(task, rows, queries, edits) if exhaustive else None
    return metrics, edges, direct


def verify(task_path, certificate_path, exhaustive=False):
    task = original_task(task_path)
    certificate = parse_json(Path(certificate_path).read_bytes())
    require(isinstance(certificate, dict), "Expected a prefix-parity certificate")

    # Python considers bool an int; accounting, addresses and cost evidence are integer fields.
    def validate_scalars(value):
        if isinstance(value, dict):
            for item in value.values():
                validate_scalars(item)
        elif isinstance(value, list):
            for item in value:
                validate_scalars(item)
        else:
            require(type(value) in (str, int), "Unexpected certificate scalar")

    validate_scalars({name: value for name, value in certificate.items() if name != "optimal"})
    require(
        certificate.get("schema") == "prefix-parity-certificate/1",
        "Wrong certificate schema",
    )
    require(certificate.get("task") == task, "Display is for a different parity task or budget")
    n = task["n"]
    require(certificate.get("n") == n, "Wrong source n")
    require(
        certificate.get("objective")
        == [
            "minimax_query_edit",
            "query_plus_edit",
            "query",
            "edit",
            "static_route_entries",
            "lexicographic_edges",
        ],
        "Wrong declared objective",
    )
    status, proof = certificate.get("status"), certificate.get("proof")
    require(status in ("accepted", "rejected"), "Invalid status")
    common = {"schema", "task", "n", "objective", "status", "proof"}
    fields = {
        "information-counting": {"argument", "required_dynamic_bits"},
        "witness-only": {"optimal", "witness"},
        "exhaustive-prufer": {"optimal", "tree_count", "tree_cost_records", "query_edit_pareto_frontier"},
    }
    require(proof in fields, "Unknown proof kind")
    expected = common | fields[proof]
    if proof == "exhaustive-prufer" and status == "accepted":
        expected.add("witness")
    if proof == "witness-only" and "examined_tree_count" in certificate:
        expected.add("examined_tree_count")
    require(set(certificate) == expected, "Certificate fields disagree with its proof and status")
    witness_metrics = witness_edges = direct = None
    if status == "accepted":
        witness_metrics, witness_edges, direct = check_witness(task, certificate["witness"], exhaustive)
    if proof == "information-counting":
        require(
            status == "rejected" and task["budgets"]["dynamic_bit_cells"] < n,
            "Invalid information-counting rejection",
        )
        require(
            certificate["argument"] == "All prefix answers distinguish all 2**n raw words.",
            "Incorrect counting argument",
        )
        require(certificate.get("required_dynamic_bits") == n, "Wrong memory lower bound")
    elif proof == "witness-only":
        if "examined_tree_count" in certificate:
            neighbors = [set() for _ in range(n + 1)]
            for a, b in witness_edges:
                neighbors[a].add(b)
                neighbors[b].add(a)
            rank = 0
            for _ in range(n - 1):
                leaf = next(i for i, xs in enumerate(neighbors) if len(xs) == 1)
                parent = neighbors[leaf].pop()
                neighbors[parent].remove(leaf)
                rank = rank * (n + 1) + parent
            require(
                certificate["examined_tree_count"] == rank + 1,
                "Reported tree index differs from its Prüfer code",
            )
        require(
            status == "accepted" and certificate.get("optimal") is False,
            "Witness-only proof cannot certify rejection or optimality",
        )
    elif proof == "exhaustive-prufer":
        count = (n + 1) ** (n - 1)
        records = certificate.get("tree_cost_records", [])
        require(
            certificate.get("tree_count") == count and len(records) == count,
            "Incomplete exhaustive certificate",
        )
        all_pairs = set()
        best_key = None
        for index, code in enumerate(itertools.product(range(n + 1), repeat=n - 1)):
            edges = tree_from_code(code, n)
            metrics, _, _ = measured(n, edges)
            require(records[index] == list(metrics), "False exhaustive cost record")
            q, u, total = metrics
            all_pairs.add((q, u))
            if fits(n, metrics, task["budgets"]):
                key = (max(q, u), q + u, q, u, total, edges)
                if best_key is None or key < best_key:
                    best_key = key
        frontier = sorted(
            [
                list(pair)
                for pair in all_pairs
                if not any(
                    other != pair and other[0] <= pair[0] and other[1] <= pair[1] for other in all_pairs
                )
            ]
        )
        require(certificate.get("query_edit_pareto_frontier") == frontier, "Incorrect Pareto frontier")
        if status == "rejected":
            require(certificate.get("optimal") is False, "A rejection cannot report an optimum")
            require(best_key is None, "A qualifying tree exists")
        else:
            q, u, total = witness_metrics
            require(
                certificate.get("optimal") is True
                and (max(q, u), q + u, q, u, total, witness_edges) == best_key,
                "Witness does not attain the declared exact objective",
            )
    else:
        raise ValueError("Unknown proof kind")
    result = {"verified": True, "status": status, "proof": proof, "n": n}
    if witness_metrics is not None:
        result["query_edit_static"] = list(witness_metrics)
    if direct is not None:
        result["direct_original_semantics"] = direct
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("certificate")
    parser.add_argument("--exhaustive-states", action="store_true")
    args = parser.parse_args()
    try:
        result = verify(args.task, args.certificate, exhaustive=args.exhaustive_states)
    except (ValueError, KeyError, IndexError, TypeError) as error:
        print(json.dumps({"verified": False, "error": str(error)}, sort_keys=True))
        raise SystemExit(1)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
