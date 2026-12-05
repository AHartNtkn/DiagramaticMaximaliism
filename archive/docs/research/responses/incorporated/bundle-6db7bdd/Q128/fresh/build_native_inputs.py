#!/usr/bin/env python3
"""Write only native finite path-score circuits; derive no response maps or queries."""
from __future__ import annotations

import json
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALUES = ("0", "1", "2+")
EDGES = (
    ("su", "s", "u"),
    ("ut", "u", "t"),
    ("sv", "s", "v"),
    ("vt", "v", "t"),
    ("uv", "u", "v"),
)


def native_operation(identifier, combine):
    return {
        "id": identifier,
        "arguments": ["score", "score"],
        "result": "score",
        "table": [
            {"arguments": [VALUES[a], VALUES[b]], "value": VALUES[combine(a, b)]}
            for a, b in product(range(3), repeat=2)
        ],
    }


def input_ref(identifier):
    return {"input": identifier}


def node_ref(identifier):
    return {"node": identifier}


def node(identifier, operation, left, right):
    return {"id": identifier, "operation": operation, "arguments": [left, right]}


def make(law, expanded=False):
    if law not in ("sum", "maximum"):
        raise ValueError(law)
    along = (lambda a, b: min(2, a + b)) if law == "sum" else max
    if expanded:
        nodes = [
            node("route_sut", "along", input_ref("su"), input_ref("ut")),
            node("route_svt", "along", input_ref("sv"), input_ref("vt")),
            node("prefix_suv", "along", input_ref("su"), input_ref("uv")),
            node("route_suvt", "along", node_ref("prefix_suv"), input_ref("vt")),
            node("best_two", "choose", node_ref("route_sut"), node_ref("route_svt")),
            node("best", "choose", node_ref("best_two"), node_ref("route_suvt")),
        ]
    else:
        nodes = [
            node("via_u_to_v", "along", input_ref("su"), input_ref("uv")),
            node("best_to_v", "choose", input_ref("sv"), node_ref("via_u_to_v")),
            node("via_u_to_t", "along", input_ref("su"), input_ref("ut")),
            node("via_v_to_t", "along", node_ref("best_to_v"), input_ref("vt")),
            node("best", "choose", node_ref("via_u_to_t"), node_ref("via_v_to_t")),
        ]
    return {
        "schema": "q128-04.native-circuit/1",
        "name": "Capped path score: " + law + (", route expansion" if expanded else ", vertex recurrence"),
        "sorts": [{"id": "score", "values": list(VALUES)}],
        "operations": [native_operation("choose", min), native_operation("along", along)],
        "inputs": [
            {"id": identifier, "sort": "score", "value": "1", "editable": True}
            for identifier, _, _ in EDGES
        ],
        "nodes": nodes,
        "output": {"node": "best"},
        "use": {"scope_permission": "uniform_equal_inputs"},
    }


def write_json(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    write_json("capped-paths-base.json", make("sum"))
    write_json("capped-paths-expanded.json", make("sum", expanded=True))
    write_json("capped-paths-minimax.json", make("maximum"))
    write_json("native-network.json", {
        "schema": "q128-04.native-path-network/1",
        "vertices": ["s", "u", "v", "t"],
        "source": "s",
        "destination": "t",
        "edges": [{"id": identifier, "from": start, "to": end} for identifier, start, end in EDGES],
        "category_order": list(VALUES),
        "category_meaning": {"0": "zero", "1": "one", "2+": "at least two"},
        "all_edges_present": True,
    })
    print("Wrote three native circuits and the native directed graph.")


if __name__ == "__main__":
    main()
