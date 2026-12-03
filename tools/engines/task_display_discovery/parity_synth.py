#!/usr/bin/env python3
"""Exact finite synthesis for interval-XOR prefix-parity displays.

Usage:
  python parity_synth.py task.json certificate.json
  python parity_synth.py task.json certificate.json --first

The input defines all 2**n binary words, all named prefix reads, and all
named raw-bit flips.  A dynamic cell stores the XOR of a nonempty contiguous
interval.  The required routing contract is explicit-unshared-routes:
every query has its own stored edge-ID path and XORs that path's cells;
every edit has its own stored complete crossing-edge list.  Route entries
are not compressed or reused between request lists.  Updates restore every
cell's specified interval parity.  There is no other persistent
data-dependent state.

An interval (a,b] becomes an edge between prefix indices a,b.  Exact reads
require a connected graph.  A BFS spanning tree preserves every minimum
query distance and weakly decreases every update cut and dynamic storage.
Those three dominance statements hold even for arbitrary exact adaptive
readers.  Route-list-length dominance and the complete lexicographic
optimum additionally use the declared explicit-unshared-routes contract.
Consequently tree enumeration covers all redundant interval summaries
under that contract.  Without a routing budget, the query/write frontier
also holds for the broader arbitrary-adaptive-reader interval class.

Default mode gives an exhaustive optimality/rejection certificate.  --first
checks the prefix, raw, and low-bit hierarchies before exhaustive search.
It returns a feasible candidate as soon as one is found, without an optimality
claim; an unsuccessful --first run still exhausts the finite class.  There
is no fixed upper bound on n.  The algorithm is deliberately exponential:
(n+1)**(n-1) trees and O(n**2) work per tree, excluding output serialization.
The verifier is a separate program and does not import this implementation.
"""

import argparse
import heapq
import itertools
import json
from pathlib import Path


def parse_json(raw):
    def unique_keys(pairs):
        values = {}
        for key, value in pairs:
            if key in values:
                raise ValueError(f"Repeated JSON key {key!r}")
            values[key] = value
        return values

    return json.loads(raw, object_pairs_hook=unique_keys)


def read_task(path):
    data = Path(path).read_bytes()
    task = parse_json(data)
    fields = {"schema", "n", "presentation", "query", "edit", "admissible_designs", "budgets", "routing"}
    if not isinstance(task, dict) or set(task) != fields or not isinstance(task["budgets"], dict):
        raise ValueError("Expected a complete prefix-parity task and a budget object")
    if task.get("schema") not in ("prefix-parity/1", "q119-prefix-parity-v1"):
        raise ValueError("Expected schema prefix-parity/1")
    n = task.get("n")
    if type(n) is not int or n < 1:
        raise ValueError("n must be a positive integer")
    if task.get("presentation") not in ("raw-bits", "cumulative-parities"):
        raise ValueError("Unsupported source presentation")
    if task.get("query") != "read-named-prefix-parity":
        raise ValueError("Unsupported query")
    if task.get("edit") != "flip-named-raw-bit":
        raise ValueError("Unsupported edit")
    if task.get("admissible_designs") != "interval-xor":
        raise ValueError("Unsupported admissible design class")
    if task.get("routing") != "explicit-unshared-routes":
        raise ValueError("Expected routing contract explicit-unshared-routes")
    budgets = task.get("budgets", {})
    required = ("dynamic_bit_cells", "query_bit_inspections", "edit_bit_writes")
    allowed = set(required) | {"static_route_entries"}
    if not set(required) <= set(budgets) or set(budgets) - allowed:
        raise ValueError("Invalid budget fields")
    if any(type(v) is not int or v < 0 for v in budgets.values()):
        raise ValueError("Every budget must be a nonnegative integer")
    return {**task, "schema": "prefix-parity/1"}


def decode_prufer(code, vertices):
    degrees = [1] * vertices
    for label in code:
        degrees[label] += 1
    leaves = [v for v, degree in enumerate(degrees) if degree == 1]
    heapq.heapify(leaves)
    edges = []
    for label in code:
        leaf = heapq.heappop(leaves)
        edges.append(tuple(sorted((leaf, label))))
        degrees[leaf] -= 1
        degrees[label] -= 1
        if degrees[label] == 1:
            heapq.heappush(leaves, label)
    edges.append(tuple(sorted((heapq.heappop(leaves), heapq.heappop(leaves)))))
    return tuple(sorted(edges))


def routes(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for edge_id, (a, b) in enumerate(edges):
        adjacency[a].append((b, edge_id))
        adjacency[b].append((a, edge_id))
    parent = [None] * (n + 1)
    parent[0] = (0, None)
    queue = [0]
    for vertex in queue:
        for target, edge_id in adjacency[vertex]:
            if parent[target] is None:
                parent[target] = (vertex, edge_id)
                queue.append(target)
    query_routes = []
    for i in range(1, n + 1):
        route = []
        vertex = i
        while vertex:
            vertex, edge_id = parent[vertex]
            route.append(edge_id)
        query_routes.append(list(reversed(route)))
    edit_routes = [[] for _ in range(n)]
    for edge, (a, b) in enumerate(edges):
        for position in range(a, b):
            edit_routes[position].append(edge)
    return query_routes, edit_routes


def costs(n, edges):
    query_routes, edit_routes = routes(n, edges)
    q = max(map(len, query_routes))
    u = max(map(len, edit_routes))
    total_routes = sum(map(len, query_routes)) + sum(map(len, edit_routes))
    return q, u, total_routes


def admissible(n, metrics, budgets):
    q, u, total_routes = metrics
    return (
        n <= budgets["dynamic_bit_cells"]
        and q <= budgets["query_bit_inspections"]
        and u <= budgets["edit_bit_writes"]
        and total_routes <= budgets.get("static_route_entries", total_routes)
    )


def objective(metrics, edges):
    q, u, total_routes = metrics
    return (max(q, u), q + u, q, u, total_routes, edges)


def witness(task, edges):
    n = task["n"]
    queries, edits = routes(n, edges)
    q, u, total_routes = costs(n, edges)
    degree_zero = sum(a == 0 for a, _ in edges)
    # Offsets are into separately named arrays: dynamic bits, query
    # directory, edit directory, edge endpoints, and combined route IDs.
    # Each array has at most total_routes entries; a directory uses 2*n.
    address_word_bits = max(n, total_routes).bit_length()
    resources = {
        "dynamic_bit_cells": n,
        "query_bit_inspections": q,
        "query_xor_operations": q - 1,
        "query_static_address_inspections": q + 2,
        "edit_bit_inspections": u,
        "edit_bit_writes": u,
        "edit_xor_operations": u,
        "edit_static_address_inspections": u + 2,
        "static_route_entries": total_routes,
        "static_directory_words": 4 * n,
        "static_endpoint_words": 2 * n,
        "address_word_bits": address_word_bits,
        "static_bits": (6 * n + total_routes) * address_word_bits,
        "operation_working_address_words": 5,
        "operation_working_parity_bits": 2,
    }
    if task["presentation"] == "raw-bits":
        loading = {
            "source_bit_inspections": n,
            "temporary_bit_writes": n,
            "temporary_bit_inspections": 2 * n - degree_zero,
            "temporary_prefix_bits": n,
            "working_bits_beyond_prefix_array": 2,
            "xor_operations": 2 * n - 1 - degree_zero,
            "persistent_bit_writes": n,
        }
    else:
        loading = {
            "source_bit_inspections": 2 * n - degree_zero,
            "temporary_bit_writes": 0,
            "temporary_bit_inspections": 0,
            "temporary_prefix_bits": 0,
            "working_bits_beyond_prefix_array": 2,
            "xor_operations": n - degree_zero,
            "persistent_bit_writes": n,
        }
    loading["static_word_writes"] = 6 * n + total_routes
    loading["static_endpoint_word_inspections"] = 2 * n
    loading["working_address_words"] = 5
    return {
        "edges": [list(edge) for edge in edges],
        "row_masks": [(1 << b) - (1 << a) for a, b in edges],
        "query_routes": queries,
        "edit_routes": edits,
        "resources": resources,
        "loading": loading,
        "source_sustaining_bit_inspections": (
            [1] * n if task["presentation"] == "raw-bits" else list(range(n, 0, -1))
        ),
        "source_sustaining_bit_writes": (
            [1] * n if task["presentation"] == "raw-bits" else list(range(n, 0, -1))
        ),
    }


def synthesize(task, first=False):
    n = task["n"]
    budgets = task["budgets"]
    result = {
        "schema": "prefix-parity-certificate/1",
        "task": task,
        "n": n,
        "objective": [
            "minimax_query_edit",
            "query_plus_edit",
            "query",
            "edit",
            "static_route_entries",
            "lexicographic_edges",
        ],
    }
    if budgets["dynamic_bit_cells"] < n:
        result.update(
            status="rejected",
            proof="information-counting",
            required_dynamic_bits=n,
            argument="All prefix answers distinguish all 2**n raw words.",
        )
        return result
    if first:
        candidates = []
        # Path and star have the same route-list length. Avoid constructing their
        # potentially quadratic lists when the supplied budget already rules them out.
        endpoint_entries = n + n * (n + 1) // 2
        if admissible(n, (1, n, endpoint_entries), budgets):
            candidates.append(tuple((0, j) for j in range(1, n + 1)))
        if admissible(n, (n, 1, endpoint_entries), budgets):
            candidates.append(tuple((j - 1, j) for j in range(1, n + 1)))
        candidates.append(tuple(sorted((j - (j & -j), j) for j in range(1, n + 1))))
        for edges in candidates:
            if admissible(n, costs(n, edges), budgets):
                result.update(
                    status="accepted", proof="witness-only", optimal=False, witness=witness(task, edges)
                )
                return result
    records = []
    all_pairs = set()
    best = None
    best_key = None
    for code in itertools.product(range(n + 1), repeat=n - 1):
        edges = decode_prufer(code, n + 1)
        metrics = costs(n, edges)
        records.append(list(metrics))
        all_pairs.add(metrics[:2])
        if admissible(n, metrics, budgets):
            key = objective(metrics, edges)
            if best_key is None or key < best_key:
                best, best_key = edges, key
            if first:
                result.update(
                    status="accepted", proof="witness-only", optimal=False, witness=witness(task, edges)
                )
                return result
    frontier = sorted(
        [
            list(pair)
            for pair in all_pairs
            if not any(other != pair and other[0] <= pair[0] and other[1] <= pair[1] for other in all_pairs)
        ]
    )
    result.update(
        proof="exhaustive-prufer",
        optimal=best is not None,
        tree_count=len(records),
        tree_cost_records=records,
        query_edit_pareto_frontier=frontier,
    )
    if best is None:
        result["status"] = "rejected"
    else:
        result.update(status="accepted", witness=witness(task, best))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("certificate")
    parser.add_argument("--first", action="store_true")
    args = parser.parse_args()
    task = read_task(args.task)
    certificate = synthesize(task, first=args.first)
    Path(args.certificate).write_text(json.dumps(certificate, indent=2) + "\n")
    summary = {
        key: certificate[key]
        for key in ("status", "proof", "tree_count", "examined_tree_count", "query_edit_pareto_frontier")
        if key in certificate
    }
    if "witness" in certificate:
        summary["edges"] = certificate["witness"]["edges"]
        summary["resources"] = certificate["witness"]["resources"]
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
