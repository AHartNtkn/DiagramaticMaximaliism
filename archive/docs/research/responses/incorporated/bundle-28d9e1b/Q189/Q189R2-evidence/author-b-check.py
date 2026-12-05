#!/usr/bin/env python3
"""Check B using only A's public relation and inherited fiber exponent.

Reads exactly author-b.json, author-a-export.json, and author-b-export.json
from this script's directory. It never reads or enumerates A's private data.
The eight explicitly named B scalars are enumerated; the number of A-private
assignments represented by each successful B assignment is supplied solely
by the inherited factor 2 ** A.fiber_exponent.
"""

from collections import Counter
from itertools import product
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def satisfies(assignment, equations):
    # Repeated contacts contribute repeatedly, as required by the public kit.
    return all(sum(assignment[name] for name in row) % 2 == 0 for row in equations)


def binary_rref(rows, width):
    matrix = [list(row) for row in rows if any(row)]
    pivot = 0
    for column in range(width):
        candidate = next(
            (index for index in range(pivot, len(matrix)) if matrix[index][column]),
            None,
        )
        if candidate is None:
            continue
        matrix[pivot], matrix[candidate] = matrix[candidate], matrix[pivot]
        for index in range(len(matrix)):
            if index != pivot and matrix[index][column]:
                matrix[index] = [
                    left ^ right
                    for left, right in zip(matrix[index], matrix[pivot])
                ]
        pivot += 1
        if pivot == len(matrix):
            break
    return matrix[:pivot]


def power_of_two_exponent(value):
    require(value > 0 and value & (value - 1) == 0, "Count must be a positive power of two")
    return value.bit_length() - 1


def main():
    directory = Path(__file__).resolve().parent
    native = read_json(directory / "author-b.json")
    inherited = read_json(directory / "author-a-export.json")
    exported = read_json(directory / "author-b-export.json")

    variables = native["variables"]
    boundary = native["boundary"]
    triangles = native["triangles"]
    imports = native["imported_parts"]
    require(len(variables) == len(set(variables)), "B variable names must be distinct")
    require(len(variables) <= 9, "B may see at most nine scalar identities")
    require(2 <= len(boundary) <= 5, "B must expose between two and five observations")
    require(len(boundary) == len(set(boundary)), "Boundary names must be distinct")
    require(set(boundary) <= set(variables), "Boundary must reference B variables")
    require(1 <= len(triangles) <= 3, "B must add between one and three triangles")
    require(len(imports) == 1, "B must use A exactly once")
    imported = imports[0]
    require(imported["public_export"] == "author-a-export.json", "Only A's public export is admissible")
    mapping = imported["argument_mapping"]
    require(set(mapping) == set(inherited["boundary"]), "Every imported contact needs an explicit match")
    require(set(mapping.values()) <= set(variables), "Import matches must reference B variables")
    require(len(set(mapping.values())) == len(mapping), "This construction keeps A's five contacts distinct")
    for triangle in triangles:
        require(len(triangle) == 3, "Every new triangle must have three contacts")
        require(set(triangle) <= set(variables), "Triangle references an unknown observation")
    triangle_names = {name for triangle in triangles for name in triangle}
    attached_contacts = sorted(source for source, target in mapping.items() if target in triangle_names)
    require(len(attached_contacts) >= 2, "New triangles must use at least two imported observation identities")

    inherited_exponent = inherited["fiber_exponent"]
    require(type(inherited_exponent) is int and inherited_exponent >= 0, "A must promise a nonnegative integer count exponent")
    required_uses = {"external_feasibility", "exact_private_assignment_counts"}
    require(required_uses <= set(inherited["promised_uses"]), "A must export both required uses")
    require(required_uses <= set(exported["promised_uses"]), "B must export both required uses")
    inherited_equations = [
        [mapping[name] for name in equation]
        for equation in inherited["equations"]
    ]
    equations = inherited_equations + triangles

    # Each native assignment here specifies only B's eight visible identities.
    # A-private assignments are never enumerated or reconstructed.
    public_fibers = Counter()
    for bits in product((0, 1), repeat=len(variables)):
        assignment = dict(zip(variables, bits))
        if satisfies(assignment, equations):
            public_fibers[tuple(assignment[name] for name in boundary)] += 1

    require(bool(public_fibers), "The constructed relation unexpectedly has no states")
    public_counts = set(public_fibers.values())
    require(len(public_counts) == 1, "Newly hidden assignment counts must be uniform")
    newly_hidden_count = next(iter(public_counts))
    newly_hidden_exponent = power_of_two_exponent(newly_hidden_count)
    inherited_factor = 1 << inherited_exponent
    total_fiber_exponent = newly_hidden_exponent + inherited_exponent

    # Derive all homogeneous external equations from the enumerated relation,
    # then reduce them to an independent basis. This does not assume B's export.
    feasible_boundary = set(public_fibers)
    boundary_candidates = list(product((0, 1), repeat=len(boundary)))
    annihilator = [
        coefficients
        for coefficients in boundary_candidates
        if all(
            sum(left * right for left, right in zip(coefficients, bits)) % 2 == 0
            for bits in feasible_boundary
        )
    ]
    derived_rows = binary_rref(annihilator, len(boundary))
    derived_equations = [
        [name for name, coefficient in zip(boundary, row) if coefficient]
        for row in derived_rows
    ]
    derived_relation = {
        bits for bits in boundary_candidates
        if satisfies(dict(zip(boundary, bits)), derived_equations)
    }
    require(derived_relation == feasible_boundary, "Derived external equations must be exact")
    require(exported["boundary"] == boundary, "Export boundary order must agree with B")
    require(all(set(row) <= set(boundary) for row in exported["equations"]), "Export equations may mention only boundary names")
    exported_relation = {
        bits for bits in boundary_candidates
        if satisfies(dict(zip(boundary, bits)), exported["equations"])
    }
    require(exported_relation == feasible_boundary, "B's external relation disagrees with enumeration")
    require(exported["equations"] == derived_equations, "B's equation list must equal the canonical independent basis")
    require(exported["fiber_exponent"] == total_fiber_exponent, "B's count exponent disagrees with enumeration")

    count_table = []
    for bits in boundary_candidates:
        public_count = public_fibers[bits]
        total_count = public_count * inherited_factor
        promised_count = (1 << exported["fiber_exponent"]) if bits in exported_relation else 0
        require(total_count == promised_count, "An exported boundary count is incorrect")
        count_table.append({
            "boundary_bits": list(bits),
            "public_level_assignments": public_count,
            "underlying_assignments": total_count,
        })

    # For this fixed three-triangle construction, confirm the expected finite
    # dimensions as well as the relation/count agreement above.
    require(len(variables) == 8, "This B construction has exactly eight scalar identities")
    require(len(attached_contacts) == 4, "Four imported contacts must participate in B triangles")
    require(sum(public_fibers.values()) == 8, "There must be eight successful public-level assignments")
    require(newly_hidden_exponent == 2, "Hiding the five imported contacts must leave two free bits")
    require(total_fiber_exponent == 3, "The inherited and new exponents must sum to three")

    report = {
        "status": "PASS",
        "read_files": ["author-b.json", "author-a-export.json", "author-b-export.json"],
        "enumeration_scope": "Only B's eight named scalars and A's public equations; A-private counts are multiplied in",
        "scalar_identities": len(variables),
        "imported_part_instances": len(imports),
        "new_triangles": len(triangles),
        "attached_imported_contacts": attached_contacts,
        "final_boundary": boundary,
        "hidden_public_level_observations": [name for name in variables if name not in boundary],
        "derived_equations": derived_equations,
        "independent_external_equations": len(derived_rows),
        "candidate_public_level_assignments": 1 << len(variables),
        "successful_public_level_assignments": sum(public_fibers.values()),
        "feasible_final_assignments": len(feasible_boundary),
        "newly_hidden_fiber_exponent": newly_hidden_exponent,
        "inherited_fiber_exponent": inherited_exponent,
        "export_fiber_exponent": total_fiber_exponent,
        "underlying_assignments_per_feasible_final_assignment": newly_hidden_count * inherited_factor,
        "total_underlying_assignments": sum(public_fibers.values()) * inherited_factor,
        "count_table": count_table,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
