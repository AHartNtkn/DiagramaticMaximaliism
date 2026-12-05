#!/usr/bin/env python3
"""Independent native path evaluator and exhaustive source-translation audit.

No compiler, response bank, grouping, scope search, or reader module is imported.
Native answers come from complete directed routes and integer sum/maximum.
"""
from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALUES = ("0", "1", "2+")
INTEGER = {"0": 0, "1": 1, "2+": 2}
INPUT_IDS = ("su", "ut", "sv", "vt", "uv")
CASES = {
    "capped-paths-base.json": "sum",
    "capped-paths-expanded.json": "sum",
    "capped-paths-minimax.json": "maximum",
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(number):
    require(type(number) is int and number >= 0, "nonnegative integer cost required")
    return "0" if number == 0 else "1" if number == 1 else "2+"


def directed_routes(network):
    """Enumerate complete routes from the stated native adjacency relation."""
    vertices = set(network["vertices"])
    adjacency = {v: [] for v in vertices}
    edge_ids = set()
    for edge in network["edges"]:
        require(edge["id"] not in edge_ids, "duplicate native edge ID")
        require(edge["from"] in vertices and edge["to"] in vertices, "unknown vertex")
        edge_ids.add(edge["id"])
        adjacency[edge["from"]].append((edge["id"], edge["to"]))
    routes = []

    def walk(vertex, visited, sequence):
        require(vertex not in visited, "native graph must be acyclic")
        if vertex == network["destination"]:
            routes.append(tuple(sequence))
            return
        for edge, destination in adjacency[vertex]:
            walk(destination, visited | {vertex}, sequence + [edge])

    walk(network["source"], set(), [])
    require(routes, "at least one native route is required")
    return routes


def native_whole(assignment, law="sum", network=None):
    """Read a complete native edge assignment and return its capped route score.

    ``2+`` is evaluated at representative 2. NATIVE-SPEC proves representative
    independence; this audit additionally checks representatives through 5.
    ``law`` must explicitly say "sum" or "maximum".
    """
    require(law in ("sum", "maximum"), "unknown native scoring law")
    network = load("native-network.json") if network is None else network
    ids = {edge["id"] for edge in network["edges"]}
    require(set(assignment) == ids, "complete native edge assignment required")
    require(all(value in INTEGER for value in assignment.values()), "unknown native category")
    aggregate = sum if law == "sum" else max
    scores = [aggregate(INTEGER[assignment[edge]] for edge in route)
              for route in directed_routes(network)]
    return encode(min(scores))


def table_interpret(source, assignment):
    """Separate interpreter of the serialized tables and typed DAG."""
    sorts = {record["id"]: record["values"] for record in source["sorts"]}
    inputs = {record["id"]: record for record in source["inputs"]}
    operations = {record["id"]: record for record in source["operations"]}
    nodes = {record["id"]: record for record in source["nodes"]}
    memo, visiting = {}, set()
    require(set(inputs) == set(assignment), "DAG assignment domain mismatch")
    for key, value in assignment.items():
        require(value in sorts[inputs[key]["sort"]], "DAG assignment type mismatch")

    def reference(ref):
        require(len(ref) == 1, "ambiguous native reference")
        if "input" in ref:
            key = ref["input"]
            return inputs[key]["sort"], assignment[key]
        if "constant" in ref:
            record = ref["constant"]
            require(record["value"] in sorts[record["sort"]], "ill-typed constant")
            return record["sort"], record["value"]
        require("node" in ref, "unknown native reference")
        key = ref["node"]
        if key in memo:
            return memo[key]
        require(key not in visiting, "cyclic native calculation")
        visiting.add(key)
        vertex = nodes[key]
        operation = operations[vertex["operation"]]
        arguments = [reference(arg) for arg in vertex["arguments"]]
        require([sort for sort, _ in arguments] == operation["arguments"], "argument type mismatch")
        lookup = {tuple(row["arguments"]): row["value"] for row in operation["table"]}
        value = lookup[tuple(value for _, value in arguments)]
        require(value in sorts[operation["result"]], "result type mismatch")
        memo[key] = operation["result"], value
        visiting.remove(key)
        return memo[key]

    return reference(source["output"])[1]


def check_native_tables(source, law):
    require(source["sorts"] == [{"id": "score", "values": list(VALUES)}], "native sort translation")
    require([x["id"] for x in source["inputs"]] == list(INPUT_IDS), "native input identity/order")
    require(all(x == {"id": x["id"], "sort": "score", "value": "1", "editable": True}
                for x in source["inputs"]), "initial native record translation")
    require(source["use"] == {"scope_permission": "uniform_equal_inputs"}, "native edit permission")
    require([op["id"] for op in source["operations"]] == ["choose", "along"], "native primitive IDs")
    checks = 0
    for operation in source["operations"]:
        require(operation["arguments"] == ["score", "score"] and operation["result"] == "score",
                "native primitive type")
        table = {tuple(row["arguments"]): row["value"] for row in operation["table"]}
        require(len(operation["table"]) == len(table) == 9, "native table totality/uniqueness")
        require(set(table) == set(product(VALUES, repeat=2)), "native table typed product")
        for a, b in product(VALUES, repeat=2):
            if operation["id"] == "choose":
                expected = encode(min(INTEGER[a], INTEGER[b]))
            elif law == "sum":
                expected = encode(INTEGER[a] + INTEGER[b])
            else:
                expected = encode(max(INTEGER[a], INTEGER[b]))
            require(table[a, b] == expected, "native table entry disagrees with mathematical definition")
            checks += 1
    return checks


def check_identities(law):
    plus = min
    times = (lambda x, y: min(2, x + y)) if law == "sum" else max
    count = 0
    for a in range(3):
        for fact in (plus(a, 2) == a, plus(2, a) == a,
                     times(a, 0) == a, times(0, a) == a,
                     times(a, 2) == 2, times(2, a) == 2,
                     plus(a, a) == a):
            require(fact, "finite identity law")
            count += 1
    for a, b in product(range(3), repeat=2):
        require(plus(a, b) == plus(b, a), "choose commutativity")
        require(times(a, b) == times(b, a), "along commutativity")
        count += 2
    for a, b, c in product(range(3), repeat=3):
        facts = (
            plus(plus(a, b), c) == plus(a, plus(b, c)),
            times(times(a, b), c) == times(a, times(b, c)),
            times(plus(a, b), c) == plus(times(a, c), times(b, c)),
            times(a, plus(b, c)) == plus(times(a, b), times(a, c)),
        )
        require(all(facts), "finite associative or distributive law")
        count += len(facts)
    return count


def main():
    selection = load("selection-commit.json")
    for name, expected_hash in selection["files"].items():
        require(sha(HERE / name) == expected_hash, "changed selection commitment: " + name)
    require(selection["committed_utc"] > selection["compiler_sealed_utc"], "selection order")
    network = load("native-network.json")
    require([(e["id"], e["from"], e["to"]) for e in network["edges"]] == [
        ("su", "s", "u"), ("ut", "u", "t"), ("sv", "s", "v"),
        ("vt", "v", "t"), ("uv", "u", "v")], "original graph adjacency")
    routes = directed_routes(network)
    require(set(routes) == {("su", "ut"), ("sv", "vt"), ("su", "uv", "vt")},
            "independent native route enumeration")
    sources = {name: load(name) for name in CASES}
    cases = {}
    for name, law in CASES.items():
        source = sources[name]
        table_checks = check_native_tables(source, law)
        truth_hash = hashlib.sha256()
        whole_counts = Counter()
        checks = 0
        for row in product(VALUES, repeat=len(INPUT_IDS)):
            assignment = dict(zip(INPUT_IDS, row))
            native = native_whole(assignment, law, network)
            require(table_interpret(source, assignment) == native, "DAG disagrees with complete native routes")
            truth_hash.update(json.dumps([row, native], separators=(",", ":")).encode() + b"\n")
            whole_counts[native] += 1
            checks += 1
        cases[name] = {
            "law": law,
            "source_file_sha256": sha(HERE / name),
            "native_assignments_checked": checks,
            "primitive_rows_checked": table_checks,
            "native_truth_stream_sha256": truth_hash.hexdigest(),
            "whole_category_counts": dict(whole_counts),
            "computation_nodes": len(source["nodes"]),
            "typed_argument_references": sum(len(n["arguments"]) for n in source["nodes"]),
        }
    base = sources["capped-paths-base.json"]
    expanded = sources["capped-paths-expanded.json"]
    minimax = sources["capped-paths-minimax.json"]
    for field in ("sorts", "operations", "inputs", "use"):
        require(base[field] == expanded[field], "presentation changed native bindings or algebra")
    for field in ("sorts", "inputs", "nodes", "output", "use"):
        require(base[field] == minimax[field], "law variant changed unintended native data")
    require(base["operations"][0] == minimax["operations"][0], "choose changed in law variant")
    presentation_checks, changed_law_count = 0, 0
    for row in product(VALUES, repeat=len(INPUT_IDS)):
        assignment = dict(zip(INPUT_IDS, row))
        require(table_interpret(base, assignment) == table_interpret(expanded, assignment),
                "presentation equality failure")
        presentation_checks += 1
        changed_law_count += native_whole(assignment, "sum", network) != native_whole(assignment, "maximum", network)

    # Capping is applied only after route scoring in this independent check.
    # This finite sample supplements, rather than substitutes for, the general
    # quotient proof in NATIVE-SPEC.md.
    realization_checks = 0
    for raw in product(range(6), repeat=len(INPUT_IDS)):
        category_assignment = {edge: encode(cost) for edge, cost in zip(INPUT_IDS, raw)}
        raw_assignment = dict(zip(INPUT_IDS, raw))
        for law, aggregate in (("sum", sum), ("maximum", max)):
            expected = encode(min(aggregate(raw_assignment[edge] for edge in route) for route in routes))
            require(native_whole(category_assignment, law, network) == expected, "quotient representative dependence")
            realization_checks += 1

    mutation_rejections = 0
    for name, source in sources.items():
        for op_index, operation in enumerate(source["operations"]):
            for row_index, row in enumerate(operation["table"]):
                for replacement in VALUES:
                    if replacement == row["value"]:
                        continue
                    changed = copy.deepcopy(source)
                    changed["operations"][op_index]["table"][row_index]["value"] = replacement
                    try:
                        check_native_tables(changed, CASES[name])
                    except AssertionError:
                        mutation_rejections += 1
                    else:
                        raise AssertionError("independent table audit accepted changed native operation")

    result = {
        "schema": "q128-04.independent-native-verification/1",
        "status": "passed",
        "selection_manifest_sha256": sha(HERE / "selection-commit.json"),
        "selection_files_unchanged": True,
        "verifier_sha256": sha(Path(__file__).resolve()),
        "compiler_or_reader_imported": False,
        "query_instances_selected": False,
        "native_routes": [list(route) for route in routes],
        "native_route_count": len(routes),
        "cases": cases,
        "presentation_assignments_checked": presentation_checks,
        "assignments_where_laws_differ": changed_law_count,
        "semiring_identity_assertions": {law: check_identities(law) for law in ("sum", "maximum")},
        "integer_realization_checks": realization_checks,
        "integer_realization_edge_range": [0, 5],
        "quotient_proof": "NATIVE-SPEC.md: capping commutes with minimum, sum and maximum on nonnegative integers",
        "single_primitive_row_mutations_rejected": mutation_rejections,
        "serialized_primitive_rows_across_three_inputs": sum(c["primitive_rows_checked"] for c in cases.values()),
        "source_location_clarification": "The explicit minimax formula is Section 2.4.1, equation (5), PDF page 4; sources.json additionally cites Section 3.1, which explains the sum-to-maximum change as the two endpoints of its interpolation.",
    }
    output = HERE / "native-verification.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
