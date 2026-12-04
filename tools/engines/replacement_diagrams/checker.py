#!/usr/bin/env python3
"""Independently verify a replacement diagram against its complete input table.

Usage: python3 checker.py TABLE.json DESIGN.json

This checker imports neither the producer nor any fixture generator.  Its
evaluator uses the defining permutations and profiles, never their compiled
rank or cycle caches.  The reader’s rank and cycle caches are checked separately.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path


class CheckError(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise CheckError(message)


def integer(value, lower, upper, label):
    need(type(value) is int and lower <= value < upper,
         f"{label}: expected integer in [{lower},{upper})")


def sequence(value, length, label):
    need(type(value) is list and len(value) == length,
         f"{label}: expected list of length {length}")


def permutation(value, size, label):
    sequence(value, size, label)
    need(all(type(x) is int for x in value) and set(value) == set(range(size)),
         f"{label}: not a permutation")


def inverse(permutation_):
    result = [0] * len(permutation_)
    for i, value in enumerate(permutation_):
        result[value] = i
    return result


def act(permutation_, value, exponent):
    # Independent finite action; the certificate's precomputed caches are not
    # consulted.  An orbit walk reduces arbitrary positive/negative powers.
    orbit = [value]
    nxt = permutation_[value]
    while nxt != value:
        orbit.append(nxt)
        nxt = permutation_[nxt]
    return orbit[exponent % len(orbit)]


def check_cycle_cache(cert, name, permutation_, prefix):
    cycles_name, key_name = name + "_cycles", name + "_key"
    need(cycles_name in cert and key_name in cert, prefix + ": incomplete cycle cache")
    cycles, key = cert[cycles_name], cert[key_name]
    need(type(cycles) is list, prefix + ": cycles must be a list")
    sequence(key, len(permutation_), prefix + "." + key_name)
    seen = set()
    for c, cycle in enumerate(cycles):
        need(type(cycle) is list and len(cycle) > 0, prefix + ": empty/non-list cycle")
        for r, value in enumerate(cycle):
            integer(value, 0, len(permutation_), prefix + ": cycle state")
            need(value not in seen, prefix + ": duplicate cycle state")
            seen.add(value)
            need(permutation_[value] == cycle[(r + 1) % len(cycle)],
                 prefix + ": cycle does not follow its permutation")
            need(key[value] == [c, r] and all(type(v) is int for v in key[value]),
                 prefix + ": incorrect cycle key")
    need(seen == set(range(len(permutation_))), prefix + ": cycle cache omits states")
    return len(permutation_)


def check_certificate(cert, a, b, q, prefix):
    need(type(cert) is dict, prefix + ": certificate must be a dictionary")
    kind = cert.get("kind")
    cache_entries = 0
    if kind == "fold":
        need(a == b, prefix + ": a fold requires equal input cardinalities")
        left, right, profile = cert["left_order"], cert["right_order"], cert["profile"]
        permutation(left, a, prefix + ".left_order")
        permutation(right, b, prefix + ".right_order")
        sequence(profile, a, prefix + ".profile")
        for z in profile:
            integer(z, 0, q, prefix + ": profile output")
        lr, rr = inverse(left), inverse(right)
        for key, expected in (("left_rank", lr), ("right_rank", rr)):
            need(key in cert, prefix + ": missing " + key)
            permutation(cert[key], len(expected), prefix + "." + key)
            need(cert[key] == expected, prefix + ": incorrect " + key)
            cache_entries += len(expected)
        rows = [[profile[min(lr[x], rr[y])] for y in range(b)] for x in range(a)]
    elif kind == "orbit":
        alpha, beta, gamma, profile = (cert[k] for k in ("alpha", "beta", "gamma", "profile"))
        permutation(alpha, a, prefix + ".alpha")
        permutation(beta, b, prefix + ".beta")
        permutation(gamma, q, prefix + ".gamma")
        sequence(profile, b, prefix + ".profile")
        for z in profile:
            integer(z, 0, q, prefix + ": profile output")
        ar = inverse(alpha)
        need("alpha_rank" in cert, prefix + ": missing alpha_rank")
        permutation(cert["alpha_rank"], a, prefix + ".alpha_rank")
        need(cert["alpha_rank"] == ar, prefix + ": incorrect alpha_rank")
        cache_entries += a
        cache_entries += check_cycle_cache(cert, "beta", beta, prefix)
        cache_entries += check_cycle_cache(cert, "gamma", gamma, prefix)
        # General cyclic row action: beta and gamma need not have order
        # dividing a.  Exactly this wrap identity is required.
        for y in range(b):
            need(profile[act(beta, y, a)] == act(gamma, profile[y], a),
                 prefix + ": profile fails the wrap identity")
        rows = [[act(gamma, profile[act(beta, y, -ar[x])], ar[x])
                 for y in range(b)] for x in range(a)]
        alpha_successor = {alpha[i]: alpha[(i + 1) % a] for i in range(a)}
        for x in range(a):
            for y in range(b):
                need(rows[alpha_successor[x]][beta[y]] == gamma[rows[x][y]],
                     prefix + ": local covariance fails")
    elif kind == "table":
        rows = cert["rows"]
        sequence(rows, a, prefix + ".rows")
        for row in rows:
            sequence(row, b, prefix + ": row")
            for z in row:
                integer(z, 0, q, prefix + ": table output")
        rows = [list(row) for row in rows]
    else:
        raise CheckError(prefix + ": unknown certificate kind")
    need({z for row in rows for z in row} == set(range(q)),
         prefix + ": claimed states are not exactly the reachable states")
    return rows, cache_entries


def colours(signatures):
    identifiers = {}
    return [identifiers.setdefault(tuple(signature), len(identifiers)) for signature in signatures]


def same_partition(actual, expected, label):
    need(all(type(x) is int and x >= 0 for x in actual), label + ": invalid class identifier")
    need(set(actual) == set(range(len(set(actual)))), label + ": class identifiers must be contiguous")
    forward, reverse = {}, {}
    for a, e in zip(actual, expected):
        need(a not in forward or forward[a] == e, label + ": incorrectly merged classes")
        need(e not in reverse or reverse[e] == a, label + ": incorrectly split classes")
        forward[a], reverse[e] = e, a


def check(table, design):
    need(type(table) is dict and type(design) is dict, "Input documents must be dictionaries")
    positions = table["positions"]
    need(type(positions) is list and len(positions) >= 2, "At least two input positions are required")
    names, shape = [], []
    for i, position in enumerate(positions):
        need(type(position) is dict, f"Position {i}: expected dictionary")
        name, alphabet = position["name"], position["alphabet"]
        need(type(name) is str, f"Position {i}: key must be a string")
        names.append(name)
        need(type(alphabet) is list and len(alphabet) > 0 and
             all(type(key) is str for key in alphabet), f"Position {i}: invalid opaque alphabet")
        need(len(set(alphabet)) == len(alphabet), f"Position {i}: duplicate alphabet key")
        shape.append(len(alphabet))
    need(len(set(names)) == len(names), "Duplicate position key")
    outputs = table["outputs"]
    need(type(outputs) is list and len(outputs) > 0 and all(type(key) is str for key in outputs),
         "Invalid output alphabet")
    need(len(set(outputs)) == len(outputs), "Duplicate output key")
    values = table["values"]
    sequence(values, math.prod(shape), "Expanded table values")
    for value in values:
        integer(value, 0, len(outputs), "Expanded table output")
    need(type(design.get("version")) is int and design["version"] == 1, "Unsupported design version")
    need(design.get("positions") == positions and design.get("outputs") == outputs,
         "Opaque coordinate dictionaries differ from the input")
    nodes = design["nodes"]
    count = 2 * len(shape) - 1
    sequence(nodes, count, "Tree nodes")
    integer(design["root"], 0, count, "Root pointer")
    need(design["root"] == count - 1, "Root must be the last node in postorder")
    parents, scopes, local_rows = [None] * count, [], [None] * count
    parent_counts = [0] * count
    cache_entries, operation_pairs, witness_states = 0, 0, 0
    for i, node in enumerate(nodes):
        prefix = f"Node {i}"
        need(type(node) is dict, prefix + ": expected dictionary")
        need(type(node.get("id")) is int and node["id"] == i, prefix + ": invalid node identifier")
        need(type(node.get("q")) is int and node["q"] >= 1, prefix + ": invalid state count")
        q = node["q"]
        sequence(node["witness"], q, prefix + ".witness")
        sequence(node["global_map"], q, prefix + ".global_map")
        witness_states += q
        if "leaf" in node:
            need(not any(key in node for key in ("left", "right", "certificate")),
                 prefix + ": ambiguous leaf/join node")
            leaf = node["leaf"]
            integer(leaf, 0, len(shape), prefix + ": input pointer")
            encoding = node["encoding"]
            sequence(encoding, shape[leaf], prefix + ".encoding")
            for state in encoding:
                integer(state, 0, q, prefix + ": encoded state")
            need(set(encoding) == set(range(q)), prefix + ": unreachable leaf state")
            scopes.append(1 << leaf)
            for state, witness in enumerate(node["witness"]):
                integer(witness, 0, shape[leaf], prefix + ": witness input")
                need(encoding[witness] == state, prefix + ": incorrect leaf witness")
        else:
            need("encoding" not in node, prefix + ": join has a leaf encoding")
            left, right = node["left"], node["right"]
            integer(left, 0, i, prefix + ": left pointer")
            integer(right, 0, i, prefix + ": right pointer")
            need(left != right, prefix + ": identical children")
            need(scopes[left] & scopes[right] == 0, prefix + ": children repeat input positions")
            scopes.append(scopes[left] | scopes[right])
            for child, side in ((left, 1), (right, 0)):
                parent_counts[child] += 1
                parents[child] = [i, side]
            a, b = nodes[left]["q"], nodes[right]["q"]
            rows, caches = check_certificate(node["certificate"], a, b, q, prefix)
            local_rows[i] = rows
            cache_entries += caches
            operation_pairs += a * b
            for state, witness in enumerate(node["witness"]):
                sequence(witness, 2, prefix + ": witness pair")
                x, y = witness
                integer(x, 0, a, prefix + ": left witness state")
                integer(y, 0, b, prefix + ": right witness state")
                need(rows[x][y] == state, prefix + ": incorrect join witness")
    need(parent_counts == [1] * (count - 1) + [0], "Pointers do not form one tree")
    need(scopes[-1] == (1 << len(shape)) - 1, "Tree does not cover every input position")
    need("parents" in design, "Missing parent pointers for the reader")
    need(design["parents"] == parents, "Incorrect cached parent pointers")
    for parent in design["parents"]:
        if parent is not None:
            need(type(parent) is list and all(type(x) is int for x in parent),
                 "Malformed cached parent pointer")
    root_output = design["root_output"]
    sequence(root_output, nodes[-1]["q"], "Root output decoding")
    for value in root_output:
        integer(value, 0, len(outputs), "Root output decoding entry")
    # Full semantics audit, with a separate interpreter and no compiled cache.
    for row_number, (assignment, wanted) in enumerate(zip(itertools.product(*(range(s) for s in shape)), values)):
        states = []
        for i, node in enumerate(nodes):
            if "leaf" in node:
                states.append(node["encoding"][assignment[node["leaf"]]])
            else:
                states.append(local_rows[i][states[node["left"]]][states[node["right"]]])
        need(root_output[states[-1]] == wanted, f"Expanded table mismatch at row {row_number}")
    # Exact global equivalence, independently reconstructed top-down.
    expected = [None] * count
    expected[-1] = colours([[value] for value in root_output])
    partition_signature_cells = 0
    for i in reversed(range(count)):
        node = nodes[i]
        same_partition(node["global_map"], expected[i], f"Node {i} permanent partition")
        if "leaf" not in node:
            left, right, rows = node["left"], node["right"], local_rows[i]
            a, b = nodes[left]["q"], nodes[right]["q"]
            expected[left] = colours([[expected[i][rows[x][y]] for y in range(b)] for x in range(a)])
            expected[right] = colours([[expected[i][rows[x][y]] for x in range(a)] for y in range(b)])
            partition_signature_cells += 2 * a * b
    status = design.get("status")
    need(status in ("compact_quotient", "compact_refinement", "exact_fallback"), "Unknown design status")
    if status != "exact_fallback":
        need(type(design.get("width_bound")) is int and design["width_bound"] > 0,
             "Invalid advertised width bound")
        for i, node in enumerate(nodes):
            need(node["q"] <= design["width_bound"], f"Node {i}: compact width bound exceeded")
            need("leaf" in node or node["certificate"]["kind"] != "table",
                 f"Node {i}: raw table in a compact certificate")
            if status == "compact_quotient":
                need(len(set(expected[i])) == node["q"], f"Node {i}: quotient status with refined states")
    return {"ok": True, "independent_checker": True,
            "expanded_table_rows_checked": len(values), "regions_checked": count,
            "local_operation_pairs_checked": operation_pairs,
            "cached_rank_or_cycle_entries_checked": cache_entries,
            "reachable_witness_states_checked": witness_states,
            "permanent_partition_signature_cells_checked": partition_signature_cells,
            "design_json_bytes": len(json.dumps(design, separators=(",", ":")).encode("utf-8"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("design", type=Path)
    args = parser.parse_args()
    try:
        result = check(json.loads(args.table.read_text(encoding="utf-8")),
                       json.loads(args.design.read_text(encoding="utf-8")))
    except (CheckError, KeyError, TypeError, IndexError, OSError, json.JSONDecodeError) as error:
        print(json.dumps({"ok": False, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
