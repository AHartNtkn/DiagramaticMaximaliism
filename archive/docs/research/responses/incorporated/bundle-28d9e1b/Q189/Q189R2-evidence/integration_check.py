#!/usr/bin/env python3
"""Reconcile independent author handoffs with full native assignments.

Run from any directory with Python 3.10+: python3 integration_check.py
The original author-B check uses only the public handoff. This verifier may
inspect author A after the handoff to audit the full expanded native result.
"""

from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path

import q189_discovery as engine


ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def save(name, value):
    (ROOT / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def triangle_kit():
    return {
        "prime": 2,
        "allowed_pins": [],
        "free_scalar_available": True,
        "part_types": [{"id": "Even3", "arity": 3,
                        "equations": [{"coefficients": [1, 1, 1], "constant": 0}],
                        "hidden_multiplicity_exponent": 0}],
    }


def direct_states(variables, triangles):
    states = []
    for values in product(range(2), repeat=len(variables)):
        assignment = dict(zip(variables, values))
        if all(sum(assignment[name] for name in triangle) % 2 == 0 for triangle in triangles):
            states.append(assignment)
    return states


def main():
    author_a = load("author-a.json")
    export_a = load("author-a-export.json")
    author_b = load("author-b.json")
    export_b = load("author-b-export.json")
    kit = triangle_kit()
    input_a = {
        "names": author_a["variables"],
        "parts": [{"type": "Even3", "arguments": triangle} for triangle in author_a["triangles"]],
        "boundary": author_a["boundary"],
    }
    built_a = engine.assemble(kit, input_a)
    promoted_a = built_a.promote(author_a["boundary"], identifier="AuthorA")
    assert promoted_a["part_type"]["hidden_multiplicity_exponent"] == export_a["fiber_exponent"]
    expected_a = engine.AffineRelation.from_equations(
        2, export_a["boundary"],
        [(tuple(int(name in row) for name in export_a["boundary"]), 0)
         for row in export_a["equations"]])
    assert built_a.relation.project(export_a["boundary"]).same(expected_a)
    kit_b = dict(kit)
    kit_b["part_types"] = kit["part_types"] + [promoted_a["part_type"]]
    assert len(author_b["imported_parts"]) == 1
    mapping = author_b["imported_parts"][0]["argument_mapping"]
    assert set(mapping) == set(export_a["boundary"])
    input_b = {
        "names": author_b["variables"],
        "parts": [{"type": "AuthorA", "arguments": [mapping[name] for name in export_a["boundary"]]}]
                 + [{"type": "Even3", "arguments": triangle} for triangle in author_b["triangles"]],
        "boundary": author_b["boundary"],
    }
    built_b = engine.assemble(kit_b, input_b)
    promoted_b = built_b.promote(author_b["boundary"], identifier="AuthorB")
    assert promoted_b["part_type"]["hidden_multiplicity_exponent"] == export_b["fiber_exponent"]
    expected_b = engine.AffineRelation.from_equations(
        2, export_b["boundary"],
        [(tuple(int(name in row) for name in export_b["boundary"]), 0)
         for row in export_b["equations"]])
    assert built_b.relation.project(export_b["boundary"]).same(expected_b)

    # Expanded check: only the declared A boundary is identified with B names.
    renaming = {name: mapping[name] if name in mapping else "a_private::" + name
                for name in author_a["variables"]}
    expanded_names = list(author_b["variables"]) + [renaming[name] for name in author_a["variables"]
                                                   if name not in mapping]
    assert len(set(expanded_names)) == len(expanded_names)
    expanded_triangles = [[renaming[name] for name in triangle] for triangle in author_a["triangles"]]
    expanded_triangles += author_b["triangles"]
    full_states = direct_states(expanded_names, expanded_triangles)
    counts = Counter(tuple(state[name] for name in export_b["boundary"]) for state in full_states)
    expected_rows = set(expected_b.rows())
    assert set(counts) == expected_rows
    assert set(counts.values()) == {2 ** export_b["fiber_exponent"]}
    assert len(full_states) == built_b.total_count()
    engine.write_assembly(kit, input_a, ROOT / "independent-author-a")
    engine.write_assembly(kit_b, input_b, ROOT / "independent-author-b")

    # Apply the generic engine to the independent source without using its
    # generating formula. Compare with the independently written designer.
    source = load("holdout-source.json")
    holdout = engine.native_input(source)
    found = engine.discover(holdout)
    assert found["circuit_count"] == 7
    assert found["basis_count"] == 29
    assert found["incidence_histogram"] == {9: 4, 10: 12, 11: 12, 12: 1}
    handoff = holdout.promote(["quartz", "meadow", "orbit"], ["copper"])
    assert handoff["boundary_fiber_exponent"] == 1
    assert handoff["minimum_extra_field_values"] == 1
    assert handoff["remaining_fiber_exponent"] == 0
    assert handoff["handles"] == ["copper"]
    engine.write_discovery(source, ROOT / "holdout-engine")
    engine.write_json(ROOT / "holdout-engine" / "promoted.json", handoff)

    # Verify the native derived pin resources using only discovered cells and
    # repeated references, without any allowed_pins shortcut.
    pins = {}
    for part in found["public_kit"]["part_types"]:
        if part["arity"] != 3:
            continue
        diagonal = {"names": ["probe"], "parts": [{"type": part["id"],
                    "arguments": ["probe"] * part["arity"]}], "boundary": ["probe"]}
        diagonal_result = engine.assemble(found["public_kit"], diagonal).relation.rows()
        if len(diagonal_result) == 1:
            pins[diagonal_result[0][0]] = part["id"]
    assert set(pins) == {0, 1, 2}
    result = {
        "status": "passed",
        "authors": {
            "author_a_native_states": len(built_a.relation.rows()),
            "author_a_public_states": len(expected_a.rows()),
            "author_a_fiber_exponent": export_a["fiber_exponent"],
            "author_b_public_level_states": len(built_b.relation.rows()),
            "expanded_variables": len(expanded_names),
            "expanded_assignments_examined": 2 ** len(expanded_names),
            "expanded_native_states": len(full_states),
            "final_rows_and_counts": [{"row": list(row), "count": count}
                                     for row, count in sorted(counts.items())],
            "final_fiber_exponent": export_b["fiber_exponent"],
        },
        "holdout": {
            "source_sha256": hashlib.sha256((ROOT / "holdout-source.json").read_bytes()).hexdigest(),
            "native_rows": len(holdout.rows()), "circuits": found["circuit_count"],
            "bases": found["basis_count"], "incidence_histogram": found["incidence_histogram"],
            "minimal_phase_handles": handoff["handles"],
            "derived_pins_by_diagonal_type": pins,
        },
        "public_method_sha256": hashlib.sha256((ROOT / "DISCOVERY.md").read_bytes()).hexdigest(),
        "public_author_kit_sha256": hashlib.sha256((ROOT / "PUBLIC-PARITY-KIT.md").read_bytes()).hexdigest(),
    }
    save("integration-results.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
