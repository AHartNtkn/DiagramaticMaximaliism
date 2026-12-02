"""Reconstruct both blinded input byte strings in memory, without running either solver.

    python3 -I generate.py

The program compares the reconstruction with its two sibling input files.
"""
import hashlib
import itertools
import json
from pathlib import Path
import random


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()


def specification(n, successor, relation_arity, relation, exponent, seed):
    rng = random.Random(seed)
    original_at = list(range(n))
    rng.shuffle(original_at)
    new_at = {old: new for new, old in enumerate(original_at)}
    names = rng.sample(range(0x1000000), n + 2)
    labels = [f"j{v:06x}" for v in names]
    operation, predicate = labels[n:]
    variable = ["v", 0]
    iterate = variable
    for _ in range(exponent):
        iterate = ["op", operation, iterate]
    tuples = itertools.product(original_at, repeat=relation_arity)
    return {
        "schema": "q101.spec/1",
        "elements": labels[:n],
        "operations": [{"symbol": operation, "arity": 1,
                        "table": [new_at[successor(i)] for i in original_at]}],
        "relations": [{"symbol": predicate, "arity": relation_arity,
                       "table": [int(relation(*t)) for t in tuples]}],
        "equations": [{"variables": 1, "left": iterate, "right": variable}],
    }


def inputs():
    def distance_class(i, j):
        return min((i - j) % 4, (j - i) % 4)

    square = specification(4, lambda x: (x + 1) % 4, 3,
                           lambda x, y, z: distance_class(x, y) == distance_class(z, y),
                           4, 0x4822AC)
    successor = [1, 0, 3, 4, 2]
    coprime_orbits = specification(5, successor.__getitem__, 2,
                                   lambda x, y: (x < 2) != (y < 2),
                                   6, 0x90E0D3)
    return {"h001.spec.json": encode(square), "h002.spec.json": encode(coprime_orbits)}


if __name__ == "__main__":
    for name, content in inputs().items():
        if content != Path(__file__).with_name(name).read_bytes():
            raise SystemExit(f"input mismatch: {name}")
        print(hashlib.sha256(content).hexdigest(), name)
