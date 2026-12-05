#!/usr/bin/env python3
"""Check ALL 255 nonempty relations on three native Boolean coordinates.

No large certificate collection is written.  Each relation is supplied as a
native constraint, compiled, and checked against independent full-partition and
weighted-subset enumeration.  Every partial pin context is read from every
minimum portfolio.  Every ordered pair of permitted endpoints receives an
independently verified atomic edit argument.
"""
from __future__ import annotations

from itertools import product
import json
from pathlib import Path

from family_synthesis import compile_source, plan_edits, read_family
from reference_model import native_model, pin_contexts, filter_rows
from verify_family import expected_reader_work, verify_edit_argument, verify_family


def exhaustive():
    universe = list(product(("0", "1"), repeat=3))
    counts = {"native_relations": 0, "native_pin_contexts": 0, "portfolio_pin_readings": 0,
              "atomic_endpoint_pairs": 0, "atomic_patches": 0, "STOP_NATIVE": 0, "STOP_WITNESS": 0}
    family_histogram = {}
    for mask in range(1, 1 << len(universe)):
        rows = [row for i, row in enumerate(universe) if mask >> i & 1]
        source = {
            "name": f"Exhaustive finite relation {mask}",
            "variables": [{"name": name, "values": ["0", "1"]} for name in ("x", "y", "z")],
            "constraints": [{"name": "native relation", "scope": ["x", "y", "z"], "allowed": list(map(list, rows))}],
            "focus": dict(zip(("x", "y", "z"), rows[0])),
            "variation": {"kind": "valid_replacement", "editable": ["x", "y", "z"]},
            "device": {"max_scope": 2, "allow_witness_ids": True},
        }
        certificate = compile_source(source)
        result = verify_family(source, certificate)
        model = native_model(source)
        counts["native_relations"] += 1
        counts["native_pin_contexts"] += result["native_pin_contexts_checked"]
        counts["portfolio_pin_readings"] += result["portfolio_pin_readings_checked"]
        counts[result["status"]] += 1
        number = str(result["minimum_families"])
        family_histogram[number] = family_histogram.get(number, 0) + 1
        family_ids = [f["id"] for f in certificate["families"]] or ["common-witness"]
        for pins in pin_contexts(model):
            expected = filter_rows(model, model["alternatives"], pins)
            for family_id in family_ids:
                reading = read_family(certificate, pins, family_id)
                if {tuple(row) for row in reading["rows"]} != expected:
                    raise AssertionError((mask, family_id, pins, "producer reader differs from native semantics"))
                if reading["work"] != expected_reader_work(certificate, pins, family_id):
                    raise AssertionError((mask, family_id, pins, "reader tariff mismatch"))
        for a in rows:
            for b in rows:
                left, right = dict(zip(model["names"], a)), dict(zip(model["names"], b))
                argument = plan_edits(certificate, left, right)
                checked = verify_edit_argument(source, certificate, left, right, argument)
                counts["atomic_endpoint_pairs"] += 1
                counts["atomic_patches"] += checked["atomic_patches_checked"]
    if counts["native_relations"] != 255 or counts["native_pin_contexts"] != 255 * 27 or counts["atomic_endpoint_pairs"] != 4608:
        raise AssertionError("Exhaustive finite coverage is incomplete")
    return {"status": "all_exhaustive_checks_passed", **counts, "minimum_family_count_histogram": family_histogram,
            "scope": "All nonempty subsets of {0,1}^3; all native min-cost portfolios under max_scope=2; witness fallback when needed; every partial pin map and every ordered endpoint pair."}


def main():
    result = exhaustive()
    path = Path(__file__).resolve().with_name("exhaustive-results.json")
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
