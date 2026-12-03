#!/usr/bin/env python3
"""Verify finite auxiliary-object discoveries against their original source tables."""
from __future__ import annotations

import argparse
from collections import Counter, deque
from itertools import combinations, product
import json
from math import prod
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def equal(left, right):
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def labels(values):
    return type(values) is list and all(type(v) is str for v in values) and len(values) == len(set(values))


def validate_spec(spec):
    require(type(spec) is dict and type(spec.get("name")) is str, "Expected a named finite subject")
    common = {"name", "signature"}
    kind = spec.get("signature")
    if kind == "symmetric_irreflexive_relation":
        require(common | {"states", "matrix"} <= set(spec) <= common | {"states", "matrix", "unique_evidence"},
                "Missing or unknown graph fields")
        require(labels(spec["states"]), "Expected distinct source names")
        n, matrix = len(spec["states"]), spec["matrix"]
        require(type(matrix) is list and len(matrix) == n and all(type(row) is list and len(row) == n for row in matrix),
                "Expected a square relation matrix")
        require(all(type(x) in (int, bool) and x in (0, 1) for row in matrix for x in row)
                and all(not matrix[i][i] and all(matrix[i][j] == matrix[j][i] for j in range(n)) for i in range(n)),
                "Expected an irreflexive symmetric Boolean relation")
    elif kind == "finite_relation":
        require(common | {"sorts", "true_tuples"} <= set(spec) <= common | {"sorts", "true_tuples", "unique_evidence"},
                "Missing or unknown relation fields")
        sorts = spec["sorts"]
        require(type(sorts) is list and all(labels(sort) for sort in sorts), "Expected role sorts with distinct names")
        rows = spec["true_tuples"]
        require(type(rows) is list and all(type(row) is list and len(row) == len(sorts) and
                all(type(v) is int and 0 <= v < len(sort) for v, sort in zip(row, sorts)) for row in rows),
                "Tuple outside its source sorts")
        require(len({tuple(row) for row in rows}) == len(rows), "Duplicate true tuple")
    elif kind == "partial_unary_operations":
        require(common | {"states", "commands", "delta"} <= set(spec)
                <= common | {"states", "commands", "delta", "initial", "identify_state", "alphabet"},
                "Missing or unknown transition fields")
        require(labels(spec["states"]) and labels(spec["commands"]), "Expected distinct states and distinct commands")
        n, width = len(spec["states"]), len(spec["commands"])
        require(type(spec["delta"]) is list and len(spec["delta"]) == n and
                all(type(row) is list and len(row) == width and
                    all(v is None or type(v) is int and 0 <= v < n for v in row) for row in spec["delta"]),
                "Invalid partial transition table")
        require(spec.get("alphabet", "pure") in ("pure", "all_boolean"), "Unknown local update alphabet")
        require(type(spec.get("identify_state", True)) is bool, "identify_state must be Boolean")
        if "initial" in spec:
            require(type(spec["initial"]) is int and 0 <= spec["initial"] < n, "Initial state outside subject")
    else:
        raise ValueError("Unsupported finite signature")
    if "unique_evidence" in spec:
        require(type(spec["unique_evidence"]) is bool, "unique_evidence must be Boolean")


def nonempty_subsets(n, minimum=1):
    return [tuple(i for i in range(n) if word & (1 << i))
            for word in range(1, 1 << n) if word.bit_count() >= minimum]


def candidate_key(record):
    if "support" in record:
        return tuple(record["support"])
    if "supports" in record:
        return tuple(map(tuple, record["supports"]))
    return tuple(record["bits"]), tuple(map(tuple, record["effects"]))


def align_catalog(result, independent):
    require(type(result["candidates"]) is list and all(type(c) is dict for c in result["candidates"]),
            "Expected a list of candidate records")
    keys = [candidate_key(c) for c in result["candidates"]]
    require(len(keys) == len(set(keys)), "Duplicate candidate records")
    require(set(keys) == set(independent), "Candidate catalogue is incomplete or unsound")
    for key, record in zip(keys, result["candidates"]):
        require(equal(record, independent[key][0]), "Candidate metadata differs from its semantics")
    return [independent[k][1] for k in keys]


def feasible(family, covers, obligations, exact=False):
    counts = Counter(o for i in family for o in covers[i])
    return (set(counts) == obligations and
            (not exact or all(v == 1 for v in counts.values())))


def exhaustive_optima(covers, obligations, prices, exact=False):
    """Independent candidate-prefix DP; trace its optimal predecessors to recover all ties."""
    if obligations - set().union(*covers):
        return (None, set()), (None, set())
    positions = {element: i for i, element in enumerate(obligations)}
    masks = [sum(1 << positions[element] for element in support) for support in covers]
    full = (1 << len(obligations)) - 1

    # Once a candidate has been considered, no later candidate can supply
    # an obligation whose last occurrence has passed.
    remaining = [0] * (len(masks) + 1)
    for i in reversed(range(len(masks))):
        remaining[i] = remaining[i + 1] | masks[i]

    def optimum(weights):
        costs = {0: 0}
        history = []
        for i, mask in enumerate(masks):
            rest = remaining[i + 1]
            updated = {state: value for state, value in costs.items() if state | rest == full}
            picks = {}
            for covered, cost in costs.items():
                if exact and covered & mask:
                    continue
                target = covered | mask
                if target | rest != full:
                    continue
                price = cost + weights[i]
                if target not in updated or price < updated[target]:
                    updated[target] = price
                    picks[target] = [covered]
                elif price == updated[target]:
                    picks.setdefault(target, []).append(covered)
            history.append((costs, picks))
            costs = updated
        if full not in costs:
            return None, set()
        families = set()
        stack = [(len(masks), full, costs[full], ())]
        while stack:
            index, target, value, selected = stack.pop()
            if index == 0:
                families.add(selected)
                continue
            before, picks = history[index - 1]
            if before.get(target) == value:
                stack.append((index - 1, target, value, selected))
            for previous in picks.get(target, ()):
                stack.append((index - 1, previous, before[previous], (index - 1,) + selected))
        return costs[full], families

    return optimum([1] * len(covers)), optimum(prices)


def compare_optima(result, expected, covers, obligations, exact=False):
    all_selected = set()
    for field, (value, families) in zip(("minimum_records", "minimum_data_cells"), expected):
        reported = result[field]
        require(type(reported) is dict and set(reported) == {"value", "families"} and
                type(reported["families"]) is list and all(type(f) is list for f in reported["families"]),
                "Invalid optimum record")
        actual = [tuple(f) for f in reported["families"]]
        require(all(f == tuple(sorted(set(f))) and
                    all(type(i) is int and 0 <= i < len(covers) for i in f) for f in actual),
                "Invalid selected family indices")
        require(len(actual) == len(set(actual)), "Repeated optimum family")
        require(equal(reported["value"], value) and set(actual) == families,
                field + " value or complete family list is incorrect")
        require(all(feasible(f, covers, obligations, exact) for f in actual),
                "Selected family does not satisfy its task")
        all_selected.update(actual)
    return all_selected


def graph_catalog(matrix):
    catalog = {}
    for support in nonempty_subsets(len(matrix), 2):
        pairs = set(combinations(support, 2))
        if all(matrix[u][v] for u, v in pairs):
            catalog[support] = ({"support": list(support), "data_cells": 1 + len(support)}, pairs)
    return catalog


def automorphisms(matrix):
    n, answers = len(matrix), []
    degrees = list(map(sum, matrix))
    def extend(p, unused):
        i = len(p)
        if i == n:
            answers.append(tuple(p))
            return
        for j in sorted(unused):
            if degrees[i] == degrees[j] and all(matrix[i][k] == matrix[j][p[k]] for k in range(i)):
                extend(p + [j], unused - {j})
    extend([], set(range(n)))
    return answers


def check_graph(spec, result):
    matrix, n = spec["matrix"], len(spec["states"])
    require(len(matrix) == n and all(len(row) == n for row in matrix), "Non-square graph table")
    require(all(matrix[u][u] == 0 for u in range(n)) and
            all(matrix[u][v] in (0, 1) and matrix[u][v] == matrix[v][u]
                for u in range(n) for v in range(n)), "Invalid undirected graph")
    edges = {(u, v) for u in range(n) for v in range(u + 1, n) if matrix[u][v]}
    require(equal(result["obligations"], [list(e) for e in sorted(edges)]), "Graph obligations differ")
    catalog = graph_catalog(matrix)
    covers = align_catalog(result, catalog)
    prices = [c["data_cells"] for c in result["candidates"]]
    exact = spec.get("unique_evidence", False)
    require(equal(result["task"], {"boolean_query_all_pairs": True, "diagonal_answer": False,
            "quotient_requires_full_relation_factorization": True, "unique_evidence": exact}),
            "Graph task metadata differs")
    expected = None
    if edges:
        omega = max(map(len, catalog))
        capacity = omega * (omega - 1) // 2
        lower_h = (len(edges) + capacity - 1) // capacity
        lower_i = (2 * len(edges) + omega - 2) // (omega - 1)
        if lower_h * capacity == len(edges):
            largest = [i for i, c in enumerate(result["candidates"]) if len(c["support"]) == omega]
            families = {f for f in combinations(largest, lower_h) if feasible(f, covers, edges, exact)}
            if families and all(sum(prices[i] for i in f) == lower_h + lower_i for f in families):
                # H >= lower_h and I >= lower_i. Equality of H+I forces both
                # equalities, so every data optimum is enumerated here.
                expected = (lower_h, families), (lower_h + lower_i, families)
    if expected is None:
        expected = exhaustive_optima(covers, edges, prices, exact)
    selected = compare_optima(result, expected, covers, edges, exact)
    for family in selected:
        supports = [set(result["candidates"][i]["support"]) for i in family]
        for u, v in product(range(n), repeat=2):
            witnesses = sum(u in c and v in c for c in supports) if u != v else 0
            require(bool(witnesses) == bool(matrix[u][v]), "Decoded graph differs, including its diagonal")
            if exact and matrix[u][v]:
                require(witnesses == 1, "Positive graph judgment has multiple witnesses")
    blocks = []
    unseen = set(range(n))
    while unseen:
        u = min(unseen)
        block = sorted(v for v in unseen if matrix[u] == matrix[v])
        blocks.append(block)
        unseen.difference_update(block)
    quotient = result["quotient"]
    require(set(quotient) == {"blocks", "matrix", "inequality_decoder"} and equal(quotient["blocks"], blocks), "Graph quotient is not the coarsest exact quotient")
    qm = [[matrix[b[0]][c[0]] for c in blocks] for b in blocks]
    require(equal(quotient["matrix"], qm) and quotient["inequality_decoder"] is
            all(qm[i][j] == int(i != j) for i, j in product(range(len(blocks)), repeat=2)),
            "Quotient decoder differs")
    require(equal(result["baselines"], {"dense_answer_cells": n * (n - 1) // 2,
            "tuple_records": len(edges), "tuple_data_cells": 3 * len(edges)}), "Graph baseline differs")
    p = tuple(reversed(range(n)))
    permuted = [[matrix[p[u]][p[v]] for v in range(n)] for u in range(n)]
    require(set(graph_catalog(permuted)) == {tuple(sorted(p[u] for u in c)) for c in catalog},
            "Candidate construction fails source relabelling")
    return 0


def check_relation(spec, result):
    sizes = list(map(len, spec["sorts"]))
    positives = set(map(tuple, spec["true_tuples"]))
    universe = set(product(*(range(n) for n in sizes)))
    require(positives <= universe, "Relation tuple outside its sorts")
    require(equal(result["obligations"], [list(t) for t in sorted(positives)]), "Tensor obligations differ")
    catalog = {}
    for supports in product(*(nonempty_subsets(n) for n in sizes)):
        tuples = set(product(*supports))
        if tuples <= positives:
            catalog[supports] = ({"supports": [list(s) for s in supports],
                                  "data_cells": 1 + sum(map(len, supports))}, tuples)
    covers = align_catalog(result, catalog)
    prices = [c["data_cells"] for c in result["candidates"]]
    exact = spec.get("unique_evidence", False)
    selected = compare_optima(result, exhaustive_optima(covers, positives, prices, exact),
                              covers, positives, exact)
    for family in selected:
        for t in universe:
            witnesses = sum(t in covers[i] for i in family)
            require(bool(witnesses) == (t in positives), "Tensor decoder differs")
            require(not exact or t not in positives or witnesses == 1, "Tensor witness is ambiguous")
    require(equal(result["baselines"], {"dense_answer_cells": prod(sizes), "tuple_records": len(positives),
            "tuple_data_cells": (1 + len(sizes)) * len(positives)}), "Tensor baseline differs")
    return 0


def same_behavior(delta, left, right):
    todo, seen = deque([(left, right)]), set()
    while todo:
        pair = todo.popleft()
        if pair in seen:
            continue
        seen.add(pair)
        for u, v in zip(delta[pair[0]], delta[pair[1]]):
            if (u is None) != (v is None):
                return False
            if u is not None:
                todo.append((u, v))
    return True


def check_obligations(rows, expected, message):
    require(type(rows) is list and len(rows) == len(expected) and
            all(type(row) is list and len(row) == 3 and type(row[0]) is str and
                type(row[1]) is int and type(row[2]) is int for row in rows)
            and set(map(tuple, rows)) == expected, message)


def check_transition(spec, result):
    delta, n, a_count = spec["delta"], len(spec["states"]), len(spec["commands"])
    require(len(delta) == n and all(len(row) == a_count for row in delta) and
            all(t is None or isinstance(t, int) and 0 <= t < n for row in delta for t in row),
            "Invalid transition table")
    equivalent = {(s, t) for s, t in product(range(n), repeat=2) if same_behavior(delta, s, t)}
    groups, unseen = [], set(range(n))
    while unseen:
        group = sorted(t for t in unseen if (min(unseen), t) in equivalent)
        groups.append(group)
        unseen.difference_update(group)
    require(equal(result["behavioral_quotient"], groups), "Behavioral quotient differs")
    identify = spec.get("identify_state", True)
    require(equal(result["task_quotient"], [[s] for s in range(n)] if identify else groups),
            "Task quotient fails state-identification requirement")
    obligations = {("separate", s, t) for s, t in combinations(range(n), 2)
                   if identify or (s, t) not in equivalent}
    obligations |= {("block", s, a) for s in range(n) for a in range(a_count) if delta[s][a] is None}
    check_obligations(result["obligations"], obligations, "Transition obligations differ")
    alphabet_name = spec.get("alphabet", "pure")
    require(alphabet_name in ("pure", "all_boolean"), "Unknown local-map alphabet")
    alphabet = ((0, 1), (None, 0), (1, None)) if alphabet_name == "pure" else tuple(product((None, 0, 1), repeat=2))
    catalog, valid_count = {}, 0
    for effects in product(alphabet, repeat=a_count):
        for word in range(1 << n):
            bits = tuple((word >> s) & 1 for s in range(n))
            if any(t is not None and effects[a][bits[s]] != bits[t]
                   for s in range(n) for a, t in enumerate(delta[s])):
                continue
            valid_count += 1
            covered = {o for o in obligations if (bits[o[1]] != bits[o[2]] if o[0] == "separate"
                       else effects[o[2]][bits[o[1]]] is None)}
            if covered:
                nontrivial = sum(op != (0, 1) for op in effects)
                catalog[(bits, effects)] = ({"bits": list(bits), "effects": [list(op) for op in effects],
                    "state_incidences": sum(bits), "command_incidences": nontrivial,
                    "data_cells": 1 + sum(bits) + 2 * nontrivial}, covered)
    covers = align_catalog(result, catalog)
    require(equal(result["valid_probe_count"], valid_count), "Valid probe count differs")
    uncovered = obligations - set().union(*covers)
    check_obligations(result["uncovered"], uncovered, "Uncovered-obligation certificate differs")
    prices = [c["data_cells"] for c in result["candidates"]]
    selected = compare_optima(result, exhaustive_optima(covers, obligations, prices), covers, obligations)
    visited_total = 0
    for family in selected:
        records = [result["candidates"][i] for i in family]
        markings = [tuple(r["bits"][s] for r in records) for s in range(n)]
        if identify:
            require(len(set(markings)) == n, "Selected state map is not injective")
        else:
            require(all(markings[s] != markings[t] or (s, t) in equivalent
                        for s, t in product(range(n), repeat=2)), "Behaviorally distinct states identified")
        for start in range(n):
            queue, visited = deque([(start, markings[start])]), set()
            while queue:
                state, marking = queue.popleft()
                if (state, marking) in visited:
                    continue
                visited.add((state, marking))
                require(marking == markings[state], "A valid execution leaves the state-map image")
                for a, target in enumerate(delta[state]):
                    after = tuple(r["effects"][a][bit] for r, bit in zip(records, marking))
                    blockers = [i for i, bit in enumerate(after) if bit is None]
                    if target is None:
                        require(blockers, "Extra transition enabled; first blocked step lacks a witness")
                    else:
                        require(not blockers and after == markings[target], "Transition is blocked or updates incorrectly")
                        queue.append((target, after))
            require(len(visited) <= n * (1 << len(records)), "Finite product state bound violated")
            visited_total += len(visited)
    transitions = sum(t is not None for row in delta for t in row)
    require(equal(result["baselines"], {"dense_answer_cells": n * a_count,
            "transition_tuple_records": transitions, "transition_tuple_data_cells": 4 * transitions}),
            "Transition baseline differs")
    return visited_total


def verify(spec, result):
    validate_spec(spec)
    require(type(result) is dict and equal(result.get("source"), spec) and result.get("name") == spec["name"],
            "Certificate is not bound to this subject")
    kind = spec["signature"]
    fields = {"name", "source", "obligations", "candidates", "minimum_records", "minimum_data_cells", "baselines"}
    if kind == "symmetric_irreflexive_relation":
        fields.update(("quotient", "task"))
    if kind == "partial_unary_operations":
        fields.update(("valid_probe_count", "uncovered", "behavioral_quotient", "task_quotient"))
    require(set(result) == fields, "Missing or unsupported result fields")
    methods = {"partial_unary_operations": check_transition, "symmetric_irreflexive_relation": check_graph,
               "finite_relation": check_relation}
    try:
        visited = methods[kind](spec, result)
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("Malformed structural certificate: " + str(error)) from error
    return {"verified": True, "minimum_records": result["minimum_records"]["value"],
            "minimum_data_cells": result["minimum_data_cells"]["value"], "visited_product_states": visited}


def main():
    from display_json import read
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        specs, results = read(args.input), read(args.output)
        if isinstance(specs, list):
            require(type(results) is list and len(results) == len(specs), "Source and result counts differ")
            report = [verify(spec, result) for spec, result in zip(specs, results)]
        else:
            report = verify(specs, results)
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
