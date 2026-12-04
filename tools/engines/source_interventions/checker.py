#!/usr/bin/env python3
"""Independent transfer-card checker; deliberately does not import producer.

It checks native-to-card compilation, all stored product identities, answers by
native recurrence, route/recurrence evidence, intervention scope, and the final
gates and matrices. Instrumented cost counters are required to be nonnegative and declare
zero post-build source reads; their arithmetic interpretation is specified by
the producer's scalar machine and is not a wall-clock performance certificate.
"""
from __future__ import annotations

import argparse
import copy
import json
from html.parser import HTMLParser
import sys
from pathlib import Path
from typing import Any


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def operations(algebra: str):
    if algebra == "bool":
        return lambda a, b: int(bool(a or b)), lambda a, b: int(bool(a and b))
    return lambda a, b: (a + b) % 3, lambda a, b: (a * b) % 3


def product(a: list[list[int]], b: list[list[int]], algebra: str) -> list[list[int]]:
    add, mul = operations(algebra)
    w = len(a)
    out = []
    for row in a:
        answer_row = []
        for j in range(w):
            total = 0
            for k in range(w):
                total = add(total, mul(row[k], b[k][j]))
            answer_row.append(total)
        out.append(answer_row)
    return out


def leaf(artifact: dict[str, Any], j: int, gates: list[int]) -> list[list[int]]:
    w = artifact["width"]
    _, mul = operations(artifact["algebra"])
    matrix = [[0 for _ in range(w)] for _ in range(w)]
    for p in range(w):
        if p:
            matrix[p][p - 1] = 1
        matrix[p][w - 1] = mul(gates[j], artifact["incoming"][j][p])
    return matrix


def reconstructed_tree(artifact: dict[str, Any], gates: list[int],
                       lo: int, hi: int) -> dict[str, Any]:
    if hi == lo + 1:
        return {"lo": lo, "hi": hi, "matrix": leaf(artifact, lo, gates),
                "left": None, "right": None}
    mid = (lo + hi) // 2
    left = reconstructed_tree(artifact, gates, lo, mid)
    right = reconstructed_tree(artifact, gates, mid, hi)
    return {"lo": lo, "hi": hi,
            "matrix": product(left["matrix"], right["matrix"], artifact["algebra"]),
            "left": left, "right": right}


def validate_tree_shape(node: Any, lo: int, hi: int, w: int, bound: int) -> None:
    """Check types before algebraic equality: in Python True otherwise equals 1."""
    require(isinstance(node, dict)
            and set(node) == {"lo", "hi", "matrix", "left", "right"},
            "invalid tree node schema")
    require(type(node["lo"]) is int and type(node["hi"]) is int
            and node["lo"] == lo and node["hi"] == hi,
            "invalid tree interval or interval scalar type")
    matrix = node["matrix"]
    require(isinstance(matrix, list) and len(matrix) == w,
            "incorrect matrix row count")
    for row in matrix:
        require(isinstance(row, list) and len(row) == w,
                "incorrect matrix column count")
        require(all(type(x) is int and 0 <= x < bound for x in row),
                "matrix entries must be canonical integer scalars")
    if hi == lo + 1:
        require(node["left"] is None and node["right"] is None,
                "a leaf card has children")
    else:
        mid = (lo + hi) // 2
        validate_tree_shape(node["left"], lo, mid, w, bound)
        validate_tree_shape(node["right"], mid, hi, w, bound)


def validate_native(source: Any) -> tuple[str, int, list[str], list[bool], list[list[int]]]:
    """Independently validate the native grammar and derive its coefficient table."""
    require(isinstance(source, dict) and source.get("schema") == "interventions.source/1",
            "incorrect native schema")
    require(not source.keys() - {"schema", "algebra", "width", "labels", "editable", "edges"},
            "unrecognized source field")
    algebra, w, labels = source.get("algebra"), source.get("width"), source.get("labels")
    require(algebra in ("bool", "f3"), "invalid native algebra")
    require(type(w) is int and w > 0, "native width must be a positive integer")
    require(isinstance(labels, list) and bool(labels)
            and all(type(x) is str for x in labels)
            and len(set(labels)) == len(labels), "invalid native labels")
    n = len(labels)
    editable = source.get("editable", [True] * n)
    require(isinstance(editable, list) and len(editable) == n
            and all(type(x) is bool for x in editable), "invalid native intervention mask")
    edges = source.get("edges")
    require(isinstance(edges, list), "native edges must be a list")
    incoming = [[0] * w for _ in range(n)]
    seen = set()
    bound = 2 if algebra == "bool" else 3
    for edge in edges:
        require(isinstance(edge, list) and len(edge) == 3
                and all(type(x) is int for x in edge), "invalid native edge triple")
        i, j, value = edge
        require(0 <= i < j < n and j - i <= w, "native edge violates topological band")
        require((i, j) not in seen, "native edge is duplicated")
        require(0 <= value < bound, "native edge has invalid scalar value")
        seen.add((i, j))
        incoming[j][i - j + w] = value
    return algebra, w, labels, editable, incoming


def verify_artifact(artifact: dict[str, Any], source: dict[str, Any] | None = None) -> dict[str, Any]:
    require(isinstance(artifact, dict) and artifact.get("schema") == "interventions.cards/1",
            "incorrect artifact schema")
    algebra, w, labels = artifact.get("algebra"), artifact.get("width"), artifact.get("labels")
    require(algebra in ("bool", "f3"), "incorrect algebra")
    require(type(w) is int and w >= 1, "width must be a positive integer")
    require(isinstance(labels, list) and bool(labels)
            and all(type(x) is str for x in labels)
            and len(set(labels)) == len(labels), "invalid labels")
    n, bound = len(labels), 2 if algebra == "bool" else 3
    incoming = artifact.get("incoming")
    require(isinstance(incoming, list) and len(incoming) == n, "incorrect incoming row count")
    for j, row in enumerate(incoming):
        require(isinstance(row, list) and len(row) == w, f"incorrect incoming row {j}")
        for p, x in enumerate(row):
            require(type(x) is int and 0 <= x < bound, f"invalid coefficient at {j},{p}")
            require(j - w + p >= 0 or x == 0, "coefficient references a negative vertex")
    gates, editable = artifact.get("gates"), artifact.get("editable")
    require(isinstance(gates, list) and len(gates) == n
            and all(type(x) is int and x in (0, 1) for x in gates), "invalid gates")
    require(isinstance(editable, list) and len(editable) == n
            and all(type(x) is bool for x in editable), "invalid editable mask")
    require(all(editable[j] or gates[j] == 1 for j in range(n)), "an immutable gate was changed")
    if n > 1:
        validate_tree_shape(artifact.get("tree"), 1, n, w, bound)
    else:
        require(artifact.get("tree") is None, "one-vertex artifact must have no product tree")
    expected_tree = reconstructed_tree(artifact, gates, 1, n) if n > 1 else None
    require(artifact.get("tree") == expected_tree, "a leaf, tree interval, or product identity is incorrect")
    source_reads = 0
    if source is not None:
        require(all(gates), "native sources start with every gate enabled")
        source_algebra, source_width, source_labels, source_editable, expected = validate_native(source)
        require(source_algebra == algebra and source_width == w and source_labels == labels,
                "native metadata differs from artifact")
        require(source_editable == editable, "native intervention mask differs")
        require(incoming == expected, "retained native coefficients differ from source")
        construction = artifact.get("construction", {})
        require(isinstance(construction, dict), "invalid construction metadata")
        source_reads = 3 + n + 3 * len(source["edges"]) + (n if "editable" in source else 0)
        cost = construction.get("cost")
        require(isinstance(cost, dict) and type(cost.get("source_reads")) is int
                and cost["source_reads"] == source_reads,
                "declared construction source-read count differs")
    return {"ok": True, "vertices": n, "width": w, "algebra": algebra,
            "product_cards": 2 * n - 3 if n > 1 else 0,
            "checker_native_source_reads": source_reads}


def native_values(artifact: dict[str, Any], gates: list[int], a: int, b: int) -> list[int]:
    if a > b:
        return []
    add, mul = operations(artifact["algebra"])
    w = artifact["width"]
    values = [gates[a]]
    for j in range(a + 1, b + 1):
        total = 0
        for i in range(max(a, j - w), j):
            total = add(total, mul(values[i - a], artifact["incoming"][j][i - j + w]))
        values.append(mul(gates[j], total))
    return values


def interval_cover(lo: int, hi: int, qlo: int, qhi: int) -> list[list[int]]:
    if qhi <= lo or hi <= qlo:
        return []
    if qlo <= lo and hi <= qhi:
        return [[lo, hi]]
    mid = (lo + hi) // 2
    return interval_cover(lo, mid, qlo, qhi) + interval_cover(mid, hi, qlo, qhi)


def ancestor_intervals(lo: int, hi: int, j: int) -> list[list[int]]:
    if hi == lo + 1:
        return [[lo, hi]]
    mid = (lo + hi) // 2
    lower = ancestor_intervals(lo, mid, j) if j < mid else ancestor_intervals(mid, hi, j)
    return lower + [[lo, hi]]


def requested_operation(operation: Any, n: int, *, record=False) -> dict[str, Any]:
    require(isinstance(operation, dict), "workload operation must be a dictionary")
    if operation.get("op") == "set":
        require(record or set(operation) == {"op", "vertex", "value"}, "wrong fields for set")
        j, value = operation.get("vertex"), operation.get("value")
        require(type(j) is int and 0 <= j < n, "workload set has an invalid vertex")
        require(type(value) is int and value in (0, 1), "workload set has an invalid gate value")
        return {"op": "set", "vertex": j, "value": value}
    if operation.get("op") == "query":
        require(record or not operation.keys() - {"op", "from", "to", "evidence"}, "wrong fields for query")
        a, b = operation.get("from"), operation.get("to")
        evidence = operation.get("evidence", False)
        require(type(a) is int and type(b) is int and 0 <= a < n and 0 <= b < n,
                "workload query has invalid endpoints")
        require(type(evidence) is bool, "workload query has an invalid evidence flag")
        return {"op": "query", "from": a, "to": b, "evidence": evidence}
    raise ValueError("unknown workload operation")


def validate_interval_list(value: Any, description: str) -> None:
    require(isinstance(value, list)
            and all(isinstance(pair, list) and len(pair) == 2
                    and all(type(x) is int for x in pair) for pair in value),
            description)


def verify_transcript(artifact: dict[str, Any], transcript: dict[str, Any],
                      expected_workload: list[dict[str, Any]], final_artifact: dict[str, Any]) -> dict[str, Any]:
    verify_artifact(artifact)
    require(isinstance(transcript, dict) and transcript.get("schema") == "interventions.operations/1",
            "incorrect transcript schema")
    records = transcript.get("records")
    require(isinstance(records, list), "transcript records must be a list")
    gates = list(artifact["gates"])
    n, w = len(gates), artifact["width"]
    require(isinstance(expected_workload, list), "workload must be a list")
    require(len(records) == len(expected_workload), "transcript length differs from workload")
    expected_requests = [requested_operation(operation, n) for operation in expected_workload]
    counts = {"sets": 0, "queries": 0, "paths": 0, "recurrence_traces": 0}
    counter_names = {"scalar_reads", "scalar_writes", "adds", "muls", "card_reads",
                     "card_writes", "address_steps", "source_reads", "output_items"}
    for number, record in enumerate(records):
        require(isinstance(record, dict), f"record {number} is not a dictionary")
        require(requested_operation(record, n, record=True) == expected_requests[number],
                f"record {number} differs from expected operation, arguments, or evidence contract")
        cost = record.get("cost")
        require(isinstance(cost, dict) and set(cost) == counter_names
                and all(type(x) is int and x >= 0 for x in cost.values()),
                f"record {number} has malformed costs")
        require(cost["source_reads"] == 0, f"record {number} declares post-build source access")
        if record.get("op") == "set":
            j, value = record.get("vertex"), record.get("value")
            require(type(j) is int and 0 <= j < n, f"record {number} has an invalid vertex")
            require(type(value) is int and value in (0, 1), f"record {number} has an invalid gate value")
            require(artifact["editable"][j], f"record {number} changes an immutable vertex")
            old = gates[j]
            require(type(record.get("old")) is int and record["old"] == old
                    and type(record.get("changed")) is bool
                    and record["changed"] == (old != value), f"record {number} has an incorrect prior gate")
            intervals = ancestor_intervals(1, n, j) if j > 0 and old != value else []
            validate_interval_list(record.get("changed_intervals"),
                                   f"record {number} has incorrectly typed changed intervals")
            require(record.get("changed_intervals") == intervals,
                    f"record {number} changed the wrong card intervals")
            gates[j] = value
            counts["sets"] += 1
        elif record.get("op") == "query":
            a, b, evidence = record.get("from"), record.get("to"), record.get("evidence")
            require(type(a) is int and type(b) is int and 0 <= a < n and 0 <= b < n,
                    f"record {number} has invalid query endpoints")
            require(type(evidence) is bool, f"record {number} has invalid evidence flag")
            for part in ("query_cost", "evidence_cost"):
                pcost = record.get(part)
                require(isinstance(pcost, dict) and set(pcost) == counter_names
                        and all(type(x) is int and x >= 0 for x in pcost.values()),
                        f"record {number} has malformed {part}")
            require(all(record["query_cost"][key] + record["evidence_cost"][key] == cost[key]
                        for key in counter_names), f"record {number} cost split does not add up")
            values = native_values(artifact, gates, a, b)
            answer = values[-1] if values else 0
            require(type(record.get("answer")) is int and record["answer"] == answer,
                    f"record {number} has an incorrect answer")
            cover = interval_cover(1, n, a + 1, b + 1) if a < b else []
            validate_interval_list(record.get("range_cards"),
                                   f"record {number} has incorrectly typed range intervals")
            require(record.get("range_cards") == cover, f"record {number} has an incorrect range cover")
            if evidence and artifact["algebra"] == "bool" and answer:
                path = record.get("path")
                require(isinstance(path, list) and bool(path)
                        and all(type(x) is int and 0 <= x < n for x in path)
                        and path[0] == a and path[-1] == b,
                        f"record {number} has an invalid route endpoint")
                require(all(gates[j] for j in path), f"record {number} uses a disabled vertex")
                for i, j in zip(path, path[1:]):
                    require(0 < j - i <= w and artifact["incoming"][j][i - j + w] == 1,
                            f"record {number} uses a missing native edge")
                counts["paths"] += 1
            elif evidence:
                expected_trace = ({"kind": "topological-order", "from": a, "to": b} if a > b
                                  else {"kind": "native-recurrence", "from": a, "to": b,
                                        "values": values})
                trace = record.get("trace")
                require(isinstance(trace, dict) and set(trace) == set(expected_trace)
                        and type(trace.get("from")) is int and type(trace.get("to")) is int,
                        f"record {number} has an incorrectly typed native certificate")
                if a <= b:
                    bound = 2 if artifact["algebra"] == "bool" else 3
                    require(isinstance(trace.get("values"), list)
                            and all(type(x) is int and 0 <= x < bound for x in trace["values"]),
                            f"record {number} has incorrectly typed recurrence scalars")
                require(trace == expected_trace,
                        f"record {number} has an incorrect native recurrence certificate")
                counts["recurrence_traces"] += 1
            counts["queries"] += 1
        else:
            raise ValueError(f"record {number} has an unknown operation")
    final = copy.deepcopy(artifact)
    final["gates"] = gates
    final["tree"] = reconstructed_tree(final, gates, 1, n) if n > 1 else None
    verify_artifact(final_artifact)
    require(final_artifact == final, "final artifact differs from the source and workload")
    return {"ok": True, "records": len(records), **counts,
            "post_build_source_reads_declared": 0,
            "workload_bound": True}


class EmbeddedCards(HTMLParser):
    """Read the actual initial data presented by the offline viewer."""
    def __init__(self):
        super().__init__()
        self.active = False
        self.cards = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.active = dict(attrs).get("id") == "source-cards"

    def handle_data(self, data):
        if self.active:
            self.cards.append(json.loads(data))

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False


def check_directory(source, workload, directory):
    def load(name):
        return json.loads((directory / name).read_text(encoding="utf-8"))
    initial = load("cards.json")
    viewer = EmbeddedCards()
    viewer.feed((directory / "diagram.html").read_text(encoding="utf-8"))
    viewer.close()
    require(len(viewer.cards) == 1, "viewer must contain one initial card set")
    verify_artifact(viewer.cards[0], source)
    require(viewer.cards[0] == initial, "displayed cards differ from the checked initial state")
    return {"cards": verify_artifact(initial, source),
            "operations": verify_transcript(initial, load("transcript.json"), workload, load("final.json"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("workload", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = check_directory(json.loads(args.source.read_text()), json.loads(args.workload.read_text()),
                                 args.directory)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(f"Check failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
