#!/usr/bin/env python3
"""Serialize the native ultrametric definition and explicit edit permissions.

This script does not implement projections, charts, factorization, or joins.
"""

from itertools import product
from pathlib import Path
import json


ROOT = Path(__file__).resolve().parent
NAMES = ("d_AB", "d_AC", "d_BC")
VALUES = (1, 2, 3)


def satisfies_three_inequalities(t):
    a, b, c = t
    return a <= max(b, c) and b <= max(a, c) and c <= max(a, b)


def assignment(t):
    return {name: str(value) for name, value in zip(NAMES, t)}


def main():
    legal = tuple(t for t in product(VALUES, repeat=3)
                  if satisfies_three_inequalities(t))
    common = {
        "variables": [{"name": n, "values": [str(x) for x in VALUES]}
                      for n in NAMES],
        "constraints": [{
            "name": "strong triangle inequality on A, B, C",
            "scope": list(NAMES),
            "allowed": [[str(x) for x in t] for t in legal],
        }],
        "focus": assignment((2, 3, 3)),
        "device": {"max_scope": 2, "allow_witness_ids": True},
    }
    replacement = {
        "name": "Three-point ultrametrics: simultaneous replacement",
        **common,
        "variation": {"kind": "valid_replacement", "editable": list(NAMES)},
    }
    steps = {
        "name": "Three-point ultrametrics: one-distance steps",
        **common,
        "variation": {
            "kind": "native_steps",
            "editable": list(NAMES),
            "steps": [
                {"from": assignment(s), "to": assignment(t)}
                for s in legal for t in legal
                if sum(x != y for x, y in zip(s, t)) == 1
            ],
        },
    }
    for filename, source in (
        ("ultrametric-replacement.json", replacement),
        ("ultrametric-steps.json", steps),
    ):
        (ROOT / filename).write_text(json.dumps(source, indent=2) + "\n")


if __name__ == "__main__":
    main()
