#!/usr/bin/env python3
"""Independent source-A verification, without designer or sealed-author access.

This audits the public native definitions and caches the complete native
tables once. All additional table queries and constructed-action operations
are recorded separately from calls to the source evaluator.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sources" / "A"


def bits(identifier):
    return tuple((identifier >> shift) & 1 for shift in (3, 2, 1, 0))


def direct_product(left, right):
    # A generic two-index dot-product implementation independent of the
    # evaluator's four separately written output-entry expressions.
    left_entries = bits(left)
    right_entries = bits(right)
    entries = [sum(left_entries[2*i+k] * right_entries[2*k+j] for k in range(2)) % 2
               for i in range(2) for j in range(2)]
    return sum(value << shift for value, shift in zip(entries, (3, 2, 1, 0)))


def read_table(path):
    with path.open(newline="") as stream:
        rows = list(csv.reader(stream))
    assert rows[0] == ["left/right", *map(str, range(16))]
    assert len(rows) == 17
    table = []
    for i, row in enumerate(rows[1:]):
        assert len(row) == 17 and int(row[0]) == i
        values = tuple(map(int, row[1:]))
        assert all(0 <= value < 16 for value in values)
        table.append(values)
    return tuple(table)


def main():
    ledger = {
        "phase": "independent verification after public source release",
        "native_table_cells_loaded": 512,
        "source_api_external_calls": {name: 0 for name in ("matrix", "entries", "add", "multiply")},
        "source_api_all_exported_calls_including_internal_helpers": {name: 0 for name in ("matrix", "entries", "add", "multiply")},
        "cached_native_table_queries": {"add": 0, "multiply": 0},
        "independent_literal_arithmetic_checks": {"add": 0, "multiply": 0},
        "constructed_vector_action_evaluations": 0,
        "cached_vector_action_cell_reads": 0,
        "native_operation_input_cases": 512,
        "source_author_work": "Not rerun or incorporated into this phase; reported separately by source author.",
        "applying_designer_work": "Not inspected or incorporated into this phase.",
    }
    spec = importlib.util.spec_from_file_location("q184_A_native_independent", SOURCE / "evaluator.py")
    assert spec and spec.loader
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    depth = 0

    def tracked(name, original):
        def call(*args, **kwargs):
            nonlocal depth
            ledger["source_api_all_exported_calls_including_internal_helpers"][name] += 1
            if depth == 0:
                ledger["source_api_external_calls"][name] += 1
            depth += 1
            try:
                return original(*args, **kwargs)
            finally:
                depth -= 1
        return call

    for name in ledger["source_api_external_calls"]:
        setattr(native, name, tracked(name, getattr(native, name)))

    with (SOURCE / "elements.csv").open(newline="") as stream:
        element_rows = list(csv.DictReader(stream))
    assert len(element_rows) == 16
    for i, row in enumerate(element_rows):
        assert tuple(row) == ("id", "a", "b", "c", "d")
        assert int(row["id"]) == i
        expected = bits(i)
        assert tuple(int(row[key]) for key in ("a", "b", "c", "d")) == expected
        assert native.entries(i) == expected
        assert native.matrix(*expected) == i
    addition = read_table(SOURCE / "addition.csv")
    multiplication = read_table(SOURCE / "multiplication.csv")
    for left in range(16):
        for right in range(16):
            ledger["independent_literal_arithmetic_checks"]["add"] += 1
            ledger["independent_literal_arithmetic_checks"]["multiply"] += 1
            assert addition[left][right] == native.add(left, right) == left ^ right
            assert multiplication[left][right] == native.multiply(left, right) == direct_product(left, right)

    def lookup(kind, left, right):
        ledger["cached_native_table_queries"][kind] += 1
        return (addition if kind == "add" else multiplication)[left][right]

    inverses = {}
    for left in range(16):
        candidates = [right for right in range(16)
                      if lookup("multiply", left, right) == 9
                      and lookup("multiply", right, left) == 9]
        if candidates:
            assert len(candidates) == 1
            inverses[left] = candidates[0]
    squares = {value: lookup("multiply", value, value) for value in range(16)}

    # Constructed sort: F_2^2, with vector code 2*u+v. This is not a native
    # matrix identifier, even when its printed integer happens to coincide.
    actions = []
    for matrix_id in range(16):
        a, b, c, d = bits(matrix_id)
        outputs = []
        for vector_id in range(4):
            u, v = divmod(vector_id, 2)
            outputs.append(2*((a*u+b*v) % 2) + ((c*u+d*v) % 2))
            ledger["constructed_vector_action_evaluations"] += 1
        actions.append(tuple(outputs))

    def action(matrix_id, vector_id):
        ledger["cached_vector_action_cell_reads"] += 1
        return actions[matrix_id][vector_id]

    assert len(set(actions)) == 16
    assert all(row[0] == 0 for row in actions)
    rank_classes = {0: [], 1: [], 2: []}
    rank_one_coordinates = {}
    pair_to_matrix = {}
    for matrix_id, outputs in enumerate(actions):
        image = set(outputs)
        rank = {1: 0, 2: 1, 4: 2}[len(image)]
        rank_classes[rank].append(matrix_id)
        if rank == 1:
            image_nonzero = tuple(sorted(image - {0}))
            kernel_nonzero = tuple(v for v in range(1, 4) if outputs[v] == 0)
            assert len(image_nonzero) == len(kernel_nonzero) == 1
            image_vector, kernel_vector = image_nonzero[0], kernel_nonzero[0]
            rank_one_coordinates[matrix_id] = (image_vector, kernel_vector)
            assert (image_vector, kernel_vector) not in pair_to_matrix
            pair_to_matrix[(image_vector, kernel_vector)] = matrix_id
    assert len(pair_to_matrix) == 9
    assert set(pair_to_matrix) == set(itertools.product(range(1, 4), repeat=2))
    assert set(rank_classes[2]) == set(inverses)

    for left in range(16):
        for right in range(16):
            product = lookup("multiply", left, right)
            total = lookup("add", left, right)
            for vector in range(4):
                assert action(product, vector) == action(left, action(right, vector))
                assert action(total, vector) == (action(left, vector) ^ action(right, vector))
    rank_one_product_checks = 0
    for left, (left_image, left_kernel) in rank_one_coordinates.items():
        for right, (right_image, right_kernel) in rank_one_coordinates.items():
            expected = 0 if left_kernel == right_image else pair_to_matrix[(left_image, right_kernel)]
            assert lookup("multiply", left, right) == expected
            rank_one_product_checks += 1
    permutations = {matrix_id: tuple(actions[matrix_id][v] for v in range(1, 4))
                    for matrix_id in inverses}
    assert set(permutations.values()) == set(itertools.permutations((1, 2, 3)))

    report = {
        "valid": True,
        "scope": "Public source A only. No designer proposal or sealed-author file was read.",
        "source_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sorted(SOURCE.iterdir()) if path.is_file()},
        "source_correctness": {
            "element_identifiers_bijective": True,
            "complete_operation_tables_match_evaluator_and_independent_arithmetic": True,
            "additive_xor_law": True,
        },
        "independent_derived_facts": {
            "square_table": squares,
            "invertible_matrices_and_inverses": inverses,
            "rank_classes_from_constructed_action": rank_classes,
            "rank_one_image_kernel_coordinates": rank_one_coordinates,
            "six_invertible_actions_are_all_three_point_permutations": permutations,
            "all_native_products_match_constructed_action_composition": True,
            "all_native_sums_match_pointwise_vector_sum": True,
            "rank_one_product_checks": rank_one_product_checks,
            "rank_one_rule": "(image a,kernel a)*(image b,kernel b) is zero iff kernel a=image b; otherwise its pair is (image a,kernel b).",
            "nonzero_square_zero": [value for value, square in squares.items() if value and square == 0],
            "nonzero_nonidentity_idempotents": [value for value, square in squares.items() if value not in (0, 9) and value == square],
        },
        "work_ledger": ledger,
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
