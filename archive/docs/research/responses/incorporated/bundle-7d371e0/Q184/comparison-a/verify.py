#!/usr/bin/env python3
"""Offline reconstruction and exhaustive symmetry checks for comparison A.

Only this directory's public schema, literal initial request list, acquired
records, acquisition metadata, and frozen pretest are read. No oracle or
external package is used. All generated operations are explicitly derived.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path


BASE = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_json(name: str, value: object) -> None:
    (BASE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def require(condition: bool, description: str) -> None:
    if not condition:
        raise AssertionError(description)


def main() -> None:
    schema = json.loads((BASE / "native-schema.json").read_text())
    names = schema["sources"]["A"]["elements"]
    requests = json.loads((BASE / "initial-requests.json").read_text())
    records = [json.loads(line) for line in
               (BASE / "initial-records.jsonl").read_text().splitlines()]
    metadata = json.loads((BASE / "initial-acquisition-metadata.json").read_text())
    require(len(names) == 9 and len(set(names)) == 9, "Nine distinct names")
    require(len(requests) == len(records) == 36, "Exactly 36 initial cells")
    require(metadata["role"] == "comparison_a", "Assigned acquisition role")
    require(metadata["total_attempts"] == metadata["budget_used"] == 36,
            "Exactly 36 charged attempts at initial acquisition")
    require(metadata["budget_remaining"] == 220, "Remaining acquisition allowance")
    require(digest(BASE / "initial-requests.json") == metadata["requests_sha256"],
            "Literal request hash")
    require(digest(BASE / "initial-records.jsonl") == metadata["records_sha256"],
            "Literal response hash")
    require(digest(BASE / "pretest.md") ==
            "b513d4f279155b4469805c44729b989a7a42cb535d3104334db81de0ecb1122b",
            "Frozen pretest unchanged")
    native = {}
    for req, rec in zip(requests, records):
        require(set(rec) == {"source", "operation", "args", "value"},
                "Successful literal record shape")
        require(rec["source"] == "A" and rec["operation"] == req["operation"]
                and rec["args"] == req["args"], "Request/response order")
        key = (rec["operation"], *rec["args"])
        require(key not in native, "No repeated initial literal cells")
        native[key] = rec["value"]

    # Identify the actual neutral names from acquired rows and cancellation.
    zero_candidates = [x for x in names
                       if all(native.get(("sum", x, y)) == y for y in names)]
    require(len(zero_candidates) == 1, "One displayed additive-neutral row")
    zero = zero_candidates[0]
    alpha = "a4"
    require(alpha != zero, "The observed multiplier is nonzero")
    multiplier = {y: native[("product", alpha, y)] for y in names}
    translate = {y: native[("sum", alpha, y)] for y in names}
    require(set(multiplier.values()) == set(names), "Multiplier is a permutation")
    units = [y for y in names if multiplier[y] == alpha]
    require(len(units) == 1, "Cancellation identifies one multiplicative identity")
    one = units[0]

    def apply_power(x: str, exponent: int) -> str:
        for _ in range(exponent % 8):
            x = multiplier[x]
        return x

    orbit = []
    x = one
    while x not in orbit:
        orbit.append(x)
        x = multiplier[x]
    require(x == one and len(orbit) == 8 and set(orbit) == set(names) - {zero},
            "The multiplication orbit covers all eight nonzero names")
    require(multiplier[zero] == zero, "The multiplier fixes additive zero")
    exponent_of = {x: i for i, x in enumerate(orbit)}
    translate_exponent = {apply_power(alpha, i): i for i in range(8)}

    def product(x: str, y: str) -> str:
        if x == zero:
            return zero
        return apply_power(y, exponent_of[x])

    def add(x: str, y: str) -> str:
        if x == zero:
            return y
        i = translate_exponent[x]
        return apply_power(translate[apply_power(y, -i)], i)

    operations = {"sum": add, "product": product}
    for (operation, x, y), value in native.items():
        require(operations[operation](x, y) == value, "Every acquired cell agrees")

    # Check each declared law, including all ordered triples where relevant.
    for x, y, z in itertools.product(names, repeat=3):
        require(add(add(x, y), z) == add(x, add(y, z)), "Sum associativity")
        require(product(product(x, y), z) == product(x, product(y, z)),
                "Product associativity")
        require(product(x, add(y, z)) == add(product(x, y), product(x, z)),
                "Distributivity")
    for x, y in itertools.product(names, repeat=2):
        require(add(x, y) == add(y, x), "Sum commutativity")
        require(product(x, y) == product(y, x), "Product commutativity")
    require(zero != one, "Distinct neutral elements")
    for x in names:
        require(add(zero, x) == x and add(x, zero) == x, "Additive identity")
        require(product(one, x) == x and product(x, one) == x,
                "Multiplicative identity")
        require(any(add(x, y) == zero for y in names), "Additive inverse exists")
        if x != zero:
            require(any(product(x, y) == one for y in names),
                    "Nonzero multiplicative inverse exists")
        require(add(x, add(x, x)) == zero, "Characteristic-three law")

    # Independently calculate coordinates p + q*alpha over integers modulo 3.
    def multiple(x: str, n: int) -> str:
        result = zero
        for _ in range(n):
            result = add(result, x)
        return result

    by_coordinate = {(p, q): add(multiple(one, p), multiple(alpha, q))
                     for p, q in itertools.product(range(3), repeat=2)}
    require(len(set(by_coordinate.values())) == 9, "The proposed basis is independent")
    coordinate_of = {name: pair for pair, name in by_coordinate.items()}
    for x, y in itertools.product(names, repeat=2):
        p, q = coordinate_of[x]
        r, s = coordinate_of[y]
        require(add(x, y) == by_coordinate[((p + r) % 3, (q + s) % 3)],
                "Coordinate addition agrees with conjugation reconstruction")
        require(product(x, y) ==
                by_coordinate[((p * r + q * s) % 3,
                               (p * s + q * r + 2 * q * s) % 3)],
                "Coordinate multiplication agrees with orbit reconstruction")

    # Exhaustively inspect all permutations fixing additive zero. Such a fixed
    # point is necessary for an automorphism of either full binary operation.
    # For product this follows from uniqueness of the absorbing element.
    nonzero = [x for x in names if x != zero]
    all_pairs = list(itertools.product(names, repeat=2))

    def preserves(permutation: dict[str, str], operation) -> bool:
        return all(permutation[operation(x, y)] ==
                   operation(permutation[x], permutation[y]) for x, y in all_pairs)

    additive_automorphisms = []
    multiplicative_automorphisms = []
    joint_automorphisms = []
    permutation_count = 0
    for images in itertools.permutations(nonzero):
        permutation_count += 1
        permutation = {zero: zero, **dict(zip(nonzero, images))}
        additive = preserves(permutation, add)
        multiplicative = preserves(permutation, product)
        if additive:
            additive_automorphisms.append(permutation)
        if multiplicative:
            multiplicative_automorphisms.append(permutation)
        if additive and multiplicative:
            joint_automorphisms.append(permutation)

    exponent_candidates = []
    for k in (1, 3, 5, 7):
        permutation = {zero: zero, **{x: orbit[(k * exponent_of[x]) % 8]
                                     for x in nonzero}}
        failures = [{"args": [x, y], "sum": add(x, y),
                     "image_of_sum": permutation[add(x, y)],
                     "images": [permutation[x], permutation[y]],
                     "sum_of_images": add(permutation[x], permutation[y])}
                    for x, y in all_pairs
                    if permutation[add(x, y)] != add(permutation[x], permutation[y])]
        exponent_candidates.append({"k": k, "permutation": permutation,
                                    "preserves_product": preserves(permutation, product),
                                    "preserves_sum": not failures,
                                    "failed_additive_cells": failures})

    require(len(additive_automorphisms) == 48, "Predicted additive symmetry count")
    require(len(multiplicative_automorphisms) == 4, "Predicted product symmetry count")
    require(len(joint_automorphisms) == 2, "Predicted joint symmetry count")
    require([c["k"] for c in exponent_candidates if c["preserves_sum"]] == [1, 3],
            "Predicted surviving exponent candidates")
    cubing = {x: product(product(x, x), x) for x in names}
    require(cubing in joint_automorphisms, "Cubing is one of the joint automorphisms")
    require([x for x in names if cubing[x] == x] == ["a0", "a1", "a2"],
            "Predicted fixed names")

    table_values = {op: [[fn(x, y) for y in names] for x in names]
                    for op, fn in operations.items()}
    save_json("derived-arithmetic.json", {
        "status": "derived from initial records and declared laws; not new native acquisition",
        "element_order": names, "zero": zero, "one": one, "alpha": alpha,
        "alpha_power_orbit": orbit,
        "native_coordinates_p_plus_q_alpha": coordinate_of,
        "tables": table_values,
    })
    save_json("symmetry-candidates.json", {
        "definition": "Bijections of native names preserving the stated binary operation on all ordered pairs",
        "permutations_examined": permutation_count,
        "additive_automorphisms": additive_automorphisms,
        "multiplicative_automorphisms": multiplicative_automorphisms,
        "joint_automorphisms": joint_automorphisms,
        "odd_exponent_candidates": exponent_candidates,
        "cubing": cubing,
    })
    lines = ["# Derived complete native arithmetic", "",
             "Every entry below is inferred from the initial 36 acquired cells and the declared laws.",
             "These are derived tables, not 162 native acquisitions.", ""]
    for operation in ("sum", "product"):
        lines += [f"## {operation}", "", "| first \\ second | " + " | ".join(names) + " |",
                  "|---|" + "---|" * 9]
        for x, row in zip(names, table_values[operation]):
            lines.append("| " + x + " | " + " | ".join(row) + " |")
        lines.append("")
    (BASE / "derived-tables.md").write_text("\n".join(lines) + "\n")
    summary = {
        "run_at_utc": datetime.now(timezone.utc).isoformat(),
        "inputs": {name: digest(BASE / name) for name in
                   ("native-schema.json", "initial-requests.json", "initial-records.jsonl",
                    "initial-acquisition-metadata.json", "pretest.md")},
        "native_cells_acquired": 36,
        "native_attempts": 36,
        "native_errors": 0,
        "native_repeat_requests": 0,
        "remaining_allowance": 220,
        "derived_cells": 162,
        "unacquired_cells_uniquely_derived": 126,
        "acquired_cells_verified": 36,
        "ordered_triples_checked_per_ternary_law": 729,
        "ordered_pairs_checked_per_binary_law": 81,
        "permutations_examined": permutation_count,
        "symmetry_counts": {"sum": len(additive_automorphisms),
                            "product": len(multiplicative_automorphisms),
                            "both": len(joint_automorphisms)},
        "additively_rejected_product_symmetries": {
            str(c["k"]): len(c["failed_additive_cells"])
            for c in exponent_candidates if not c["preserves_sum"]},
        "cubing": cubing,
        "all_checks_passed": True,
    }
    save_json("check-results.json", summary)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
