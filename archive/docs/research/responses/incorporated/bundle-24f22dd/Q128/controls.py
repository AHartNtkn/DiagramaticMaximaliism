#!/usr/bin/env python3
"""Native controls for the frozen generic constraint-family construction.

These are checks of boundary cases and scope, not the fresh-subject experiment.
No expected chart family or physical convention is supplied in the input JSON.
"""
from __future__ import annotations

from copy import deepcopy
from itertools import product
import json
from pathlib import Path


def binary_source(name, names, constraints, width=2, witnesses=False):
    return {"name": name, "variables": [{"name": v, "values": ["0", "1"]} for v in names],
            "constraints": constraints, "focus": dict.fromkeys(names, "0"),
            "variation": {"kind": "valid_replacement", "editable": list(names)},
            "device": {"max_scope": width, "allow_witness_ids": witnesses}}


def equality(a, b):
    return {"name": a + " equals " + b, "scope": [a, b], "allowed": [["0", "0"], ["1", "1"]]}


def sources():
    independent = binary_source("Independent switches", ["a", "b"], [])
    factors = binary_source("Two independently synchronized pairs", list("abcd"), [equality("a", "b"), equality("c", "d")])
    coupled = deepcopy(factors)
    coupled["name"] = "One synchronization law added"
    coupled["constraints"].append(equality("b", "c"))
    parity = binary_source("Even native sum", list("xyz"), [{"name": "sum is even", "scope": list("xyz"),
                           "allowed": [list(row) for row in product(("0", "1"), repeat=3) if sum(map(int, row)) % 2 == 0]}])
    lifted = deepcopy(parity)
    lifted["device"]["allow_witness_ids"] = True
    widened = deepcopy(parity)
    widened["device"]["max_scope"] = 3
    empty = {"name": "Nullary product", "variables": [], "constraints": [], "focus": {},
             "variation": {"kind": "valid_replacement", "editable": []},
             "device": {"max_scope": 1, "allow_witness_ids": False}}
    singleton = {"name": "One native value", "variables": [{"name": "field", "values": ["only"]}],
                 "constraints": [{"name": "true", "scope": [], "allowed": [[]]}], "focus": {"field": "only"},
                 "variation": {"kind": "valid_replacement", "editable": ["field"]},
                 "device": {"max_scope": 1, "allow_witness_ids": False}}
    def route(edges):
        return {"name": "Directed permissions with the same reachable values", "variables": [{"name": "stage", "values": ["origin", "middle", "target"]}],
                "constraints": [], "focus": {"stage": "origin"},
                "variation": {"kind": "native_steps", "editable": ["stage"],
                              "steps": [{"from": {"stage": a}, "to": {"stage": b}} for a, b in edges]},
                "device": {"max_scope": 1, "allow_witness_ids": False}}
    return {"independent": independent, "product-pairs": factors, "coupled-pairs": coupled,
            "parity-blocked": parity, "parity-lifted": lifted, "parity-widened": widened,
            "nullary": empty, "singleton": singleton,
            "route-a": route([("origin", "middle"), ("middle", "target")]),
            "route-b": route([("origin", "target"), ("target", "middle")])}


def main():
    root = Path(__file__).resolve().parent / "controls"
    root.mkdir(parents=True, exist_ok=True)
    for name, source in sources().items():
        (root / (name + ".json")).write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": len(sources()), "directory": str(root)}))


if __name__ == "__main__":
    main()
