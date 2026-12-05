#!/usr/bin/env python3
"""Exact independent discovery from only DISCOVERY.md and holdout-source.json.

No third-party dependencies. Run with Python 3. This writes holdout-design.json
and holdout-designer.md beside this script. The only substantive inputs read
are the two explicitly named files. All finite equality claims are asserted.
"""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import hashlib
import json


ROOT = Path(__file__).resolve().parent
PROCEDURE_PATH = ROOT / "DISCOVERY.md"
SOURCE_PATH = ROOT / "holdout-source.json"
procedure_bytes = PROCEDURE_PATH.read_bytes()
source_bytes = SOURCE_PATH.read_bytes()
source = json.loads(source_bytes)
p = source["p"]
names = tuple(source["variables"])
n = len(names)
rows = tuple(tuple(x) for x in source["rows"])
R = set(rows)

# This native handoff choice was reported to the parent before receiving any
# external arithmetic verification. It was selected after inspecting only the
# two allowed substantive inputs.
BOUNDARY_NAMES = ("quartz", "meadow", "orbit")
PROMISED_PROBE = "copper"
HANDOFF_REQUEST = (
    "Make the projection retaining quartz, meadow, and orbit available for "
    "later native agreements. Hide copper, willow, and harbor. Report exact "
    "feasibility and the number of hidden assignments, and preserve the option "
    "to query copper later."
)
HANDOFF_RATIONALE = (
    "This independently selected triple has a nontrivial boundary constraint "
    "and a positive-dimensional hidden fiber, so the same handoff exercises "
    "boundary feasibility, counts, and a later named probe. No geometry or "
    "preassigned perimeter determined this choice."
)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b)) % p


def add(a, b):
    return tuple((x + y) % p for x, y in zip(a, b))


def sub(a, b):
    return tuple((x - y) % p for x, y in zip(a, b))


def scale(k, a):
    return tuple(k * x % p for x in a)


def rref(matrix, width):
    a = [list(row) for row in matrix]
    assert all(len(row) == width for row in a)
    lead = 0
    pivots = []
    for column in range(width):
        pivot = next((i for i in range(lead, len(a)) if a[i][column]), None)
        if pivot is None:
            continue
        a[lead], a[pivot] = a[pivot], a[lead]
        inverse = pow(a[lead][column], -1, p)
        a[lead] = [(inverse * x) % p for x in a[lead]]
        for i in range(len(a)):
            if i != lead and a[i][column]:
                factor = a[i][column]
                a[i] = [(x - factor * y) % p for x, y in zip(a[i], a[lead])]
        pivots.append(column)
        lead += 1
        if lead == len(a):
            break
    return tuple(tuple(row) for row in a[:lead]), tuple(pivots)


def rank(matrix, width):
    return len(rref(matrix, width)[0])


def nullspace(matrix, width):
    reduced, pivots = rref(matrix, width)
    free = [i for i in range(width) if i not in pivots]
    result = []
    for j in free:
        v = [0] * width
        v[j] = 1
        for row, pivot in zip(reduced, pivots):
            v[pivot] = -row[j] % p
        result.append(tuple(v))
    return tuple(result)


def linear_combination(coefficients, basis, width):
    return tuple(sum(c * row[j] for c, row in zip(coefficients, basis)) % p
                 for j in range(width))


def span(basis, width):
    return {linear_combination(c, basis, width)
            for c in product(range(p), repeat=len(basis))}


def normalize(v):
    first = next((x for x in v if x), None)
    assert first is not None
    return scale(pow(first, -1, p), v)


def support(v):
    return tuple(i for i, x in enumerate(v) if x)


def equation_text(coefficients, coordinate_names, constant):
    terms = [name if coefficient == 1 else f"{coefficient}*{name}"
             for coefficient, name in zip(coefficients, coordinate_names)
             if coefficient]
    return " + ".join(terms) + f" = {constant} (mod {p})"


def coordinate_free_schema(coefficients, constant):
    """One explicitly optional rule equivalence: permutations and scalar multiples."""
    nonzero = [c for c in coefficients if c]
    return min((tuple(sorted(k * c % p for c in nonzero)), k * constant % p)
               for k in range(1, p))


def coefficients_in_basis(v, basis, width):
    results = [c for c in product(range(p), repeat=len(basis))
               if linear_combination(c, basis, width) == v]
    assert len(results) == 1
    return tuple(results[0])


assert p >= 2 and all(p % k for k in range(2, int(p ** 0.5) + 1))
assert len(names) == len(set(names))
assert rows and all(len(row) == n for row in rows)
assert all(isinstance(x, int) and 0 <= x < p for row in rows for x in row)
assert set(source["native_operations"]) == {"rename", "agree", "identify", "hide"}
assert source["allowed_pins"] == []

origin = rows[0]
U_basis = rref([sub(row, origin) for row in rows], n)[0]
U = span(U_basis, n)
affine_reconstruction = {add(origin, u) for u in U}
assert affine_reconstruction == R
W_basis = nullspace(U_basis, n)
W = span(W_basis, n)
assert len(W) == p ** len(W_basis)
assert all(dot(h, u) == 0 for h in W for u in U)
projective_W = sorted({normalize(h) for h in W if any(h)},
                      key=lambda h: (len(support(h)), support(h), h))
assert len(projective_W) == (p ** len(W_basis) - 1) // (p - 1)
circuit_vectors = [h for h in projective_W
                   if not any(set(support(g)) < set(support(h)) for g in projective_W)]
circuits = []
for index, h in enumerate(circuit_vectors, 1):
    S = support(h)
    S_names = tuple(names[i] for i in S)
    local_h = tuple(h[i] for i in S)
    constant = dot(h, origin)
    projected = {tuple(row[i] for i in S) for row in R}
    solutions = {x for x in product(range(p), repeat=len(S)) if dot(local_h, x) == constant}
    assert projected == solutions
    assert len(projected) == p ** (len(S) - 1)
    assert not any(set(support(g)) < set(S) for g in projective_W)
    schema = coordinate_free_schema(h, constant)
    circuits.append({
        "id": f"C{index}",
        "coefficients": h,
        "constant": constant,
        "support_indices": S,
        "support_names": S_names,
        "arity": len(S),
        "equation": equation_text(h, names, constant),
        "support_minimal_verified": True,
        "native_construction": {
            "operation": "hide",
            "source_relation": "R",
            "hidden_names": [name for i, name in enumerate(names) if i not in S],
            "retained_order": S_names,
        },
        "projection_certificate": {
            "projected_source_rows": sorted(projected),
            "all_single_equation_solutions": sorted(solutions),
            "sets_equal": True,
            "cardinality": len(projected),
            "affine_dimension": len(S) - 1,
        },
        "optional_rule_schema_up_to_permutation_and_nonzero_scaling": {
            "sorted_nonzero_coefficients": schema[0], "constant": schema[1],
        },
    })

universe = tuple(product(range(p), repeat=n))
all_bases = []
dependent_subsets = []
for subset in combinations(range(len(circuits)), len(W_basis)):
    vectors = [circuit_vectors[i] for i in subset]
    ids = [circuits[i]["id"] for i in subset]
    subset_rank = rank(vectors, n)
    if subset_rank != len(W_basis):
        dependent_subsets.append({"circuits": ids, "rank": subset_rank})
        continue
    solutions = {x for x in universe
                 if all(dot(h, x) == dot(h, origin) for h in vectors)}
    assert solutions == R
    schemas = {coordinate_free_schema(h, dot(h, origin)) for h in vectors}
    all_bases.append({
        "id": f"B{len(all_bases) + 1:02d}",
        "circuits": ids,
        "rank": subset_rank,
        "scalar_incidence_cost": sum(len(support(h)) for h in vectors),
        "agreement_equals_source": True,
        "agreement_row_count": len(solutions),
        "optional_rule_counts": {
            "one_generic_weighted_sum_schema": 1,
            "each_named_factor_is_a_distinct_rule": len(vectors),
            "up_to_contact_permutation_and_nonzero_equation_scaling": len(schemas),
        },
    })
histogram = Counter(b["scalar_incidence_cost"] for b in all_bases)
minimum_cost = min(histogram)
minimum_bases = [b for b in all_bases if b["scalar_incidence_cost"] == minimum_cost]

# All derived unary pins receive explicit native construction certificates.
pin_candidates = defaultdict(list)
for circuit in circuits:
    coefficient_sum = sum(circuit["coefficients"]) % p
    legal_values = [v for v in range(p) if coefficient_sum * v % p == circuit["constant"]]
    if len(legal_values) == 1:
        pin_candidates[legal_values[0]].append({
            "source_circuit": circuit["id"],
            "operation": "identify every retained observation with t",
            "coefficient_sum": coefficient_sum,
            "constant": circuit["constant"],
            "equation": f"{coefficient_sum}*t = {circuit['constant']} (mod {p})",
            "resulting_unary_rows": [[legal_values[0]]],
        })
assert set(pin_candidates) == set(range(p))
derived_pins = [{"value": value, "certificate": pin_candidates[value][0]}
                for value in range(p)]
addition_candidates = [c for c in circuits
                       if c["constant"] == 0
                       and sorted(h for h in c["coefficients"] if h) == [1, 1, p - 1]]
assert addition_candidates
addition = addition_candidates[0]
addition_positive = [name for name, c in zip(names, addition["coefficients"]) if c == 1]
addition_negative = [name for name, c in zip(names, addition["coefficients"]) if c == p - 1]
assert len(addition_positive) == 2 and len(addition_negative) == 1

B = tuple(names.index(name) for name in BOUNDARY_NAMES)
H = tuple(i for i in range(n) if i not in B)
boundary_rows = {tuple(row[i] for i in B) for row in R}
boundary_origin = tuple(origin[i] for i in B)
boundary_U_basis = rref([sub(row, boundary_origin) for row in boundary_rows], len(B))[0]
boundary_W_basis = nullspace(boundary_U_basis, len(B))
boundary_W = span(boundary_W_basis, len(B))
boundary_projective = sorted({normalize(h) for h in boundary_W if any(h)},
                            key=lambda h: (len(support(h)), support(h), h))
boundary_circuits = [h for h in boundary_projective
                     if not any(set(support(g)) < set(support(h)) for g in boundary_projective)]
assert len(boundary_circuits) == 1
boundary_equations = []
for h in boundary_circuits:
    constant = dot(h, boundary_origin)
    solutions = {x for x in product(range(p), repeat=len(B)) if dot(h, x) == constant}
    assert solutions == boundary_rows
    boundary_equations.append({"id": f"BC{len(boundary_equations) + 1}",
                               "coefficients": h, "constant": constant,
                               "equation": equation_text(h, BOUNDARY_NAMES, constant),
                               "arity": len(support(h)),
                               "projection_rows": sorted(boundary_rows),
                               "equation_solution_rows": sorted(solutions),
                               "projection_certificate_verified": True})

K = {u for u in U if all(u[i] == 0 for i in B)}
K_basis = rref(sorted(K), n)[0]
d = len(K_basis)
assert len(K) == p ** d
assert d == len(U_basis) - len(boundary_U_basis)
fibers = defaultdict(list)
for row in sorted(R):
    fibers[tuple(row[i] for i in B)].append(row)
assert all(len(fiber) == p ** d for fiber in fibers.values())

# Use one tied basis only as an explicit expansion witness, without selecting
# it over the other incidence-minimum bases for authors.
expansion_basis = minimum_bases[0]
circuit_lookup = {c["id"]: c for c in circuits}
expansion_vectors = [tuple(circuit_lookup[c]["coefficients"])
                     for c in expansion_basis["circuits"]]
order_hidden_first = H + B
elimination_input = [tuple(h[i] for i in order_hidden_first) + (dot(h, origin),)
                     for h in expansion_vectors]
elimination_rref, elimination_pivots = rref(elimination_input, n + 1)
assert all(any(row[:n]) or row[-1] == 0 for row in elimination_rref)
expansion_certificates = []
for equation in boundary_equations:
    lifted = [0] * n
    for i, coefficient in zip(B, equation["coefficients"]):
        lifted[i] = coefficient
    alpha = coefficients_in_basis(tuple(lifted), expansion_vectors, n)
    assert sum(a * dot(h, origin) for a, h in zip(alpha, expansion_vectors)) % p == equation["constant"]
    expansion_certificates.append({"lifted_coefficients": lifted,
                                   "combination_of_basis_equations": alpha,
                                   "result_constant": equation["constant"]})

probe_index = names.index(PROMISED_PROBE)
probe_restrictions = tuple(u[probe_index] for u in K_basis)
probe_rank = rank([probe_restrictions], d)
assert probe_rank == 1
probe_value_sets = {boundary: sorted({row[probe_index] for row in fiber})
                    for boundary, fiber in fibers.items()}
assert all(values == list(range(p)) for values in probe_value_sets.values())

# Derive an affine decoder on the actual coordinates (quartz, meadow, orbit,
# copper), rather than choosing unverified symbolic formulas.
interface_indices = B + (probe_index,)
interface_rows = {tuple(row[i] for i in interface_indices) for row in R}
assert len(interface_rows) == len(R)
decoder_candidates = []
for j, name in enumerate(names):
    possibilities = []
    for coefficients in product(range(p), repeat=len(interface_indices)):
        for constant in range(p):
            if all((dot(coefficients, tuple(row[i] for i in interface_indices)) + constant) % p == row[j]
                   for row in R):
                possibilities.append((coefficients, constant))
    assert possibilities
    # Make named interface coordinates decode by identity. For private ones,
    # choose fewest nonzero terms, then the numerical coefficient/constant tuple.
    if j in interface_indices:
        coefficients = tuple(int(i == j) for i in interface_indices)
        constant = 0
        assert (coefficients, constant) in possibilities
    else:
        coefficients, constant = min(possibilities,
                                     key=lambda item: (sum(bool(x) for x in item[0]), item))
    decoder_candidates.append({"observation": name, "coefficients": coefficients,
                               "constant": constant,
                               "equation": equation_text((-1 % p,) + coefficients,
                                                         (name,) + BOUNDARY_NAMES + ("phase_copper",),
                                                         -constant % p),
                               "verified_on_all_source_rows": True})
decoder = {item["observation"]: item for item in decoder_candidates}
assert (decoder["copper"]["coefficients"], decoder["copper"]["constant"]) == ((0, 0, 0, 1), 0)
assert (decoder["willow"]["coefficients"], decoder["willow"]["constant"]) == ((1, 0, 0, 2), 2)
assert (decoder["harbor"]["coefficients"], decoder["harbor"]["constant"]) == ((0, 0, 2, 1), 1)
decoded_rows = set()
for boundary in sorted(boundary_rows):
    for phase in range(p):
        interface = boundary + (phase,)
        decoded_rows.add(tuple((dot(decoder[name]["coefficients"], interface)
                               + decoder[name]["constant"]) % p for name in names))
assert decoded_rows == R
canonical_section = []
for boundary in sorted(boundary_rows):
    interface = boundary + (0,)
    full_row = tuple((dot(decoder[name]["coefficients"], interface)
                     + decoder[name]["constant"]) % p for name in names)
    assert full_row in R
    canonical_section.append({"boundary": boundary, "full_source_row_with_phase_zero": full_row})

findings = {
    "exercise": "Independent new-agent/no-history formal holdout derivation",
    "human_usability_evidence": False,
    "input_scope": {
        "substantive_inputs_read": [str(PROCEDURE_PATH), str(SOURCE_PATH)],
        "procedure_sha256": hashlib.sha256(procedure_bytes).hexdigest(),
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "target_parts_equations_boundary_geometry_and_prior_examples_supplied": False,
        "external_arithmetic_feedback_used": False,
        "attempted_blind_subagent_audit": "Unavailable: thread limit; no audit result received",
    },
    "field": {"prime": p, "values": list(range(p)), "arithmetic": "modulo 3"},
    "native_operations": source["native_operations"],
    "externally_supplied_pins": source["allowed_pins"],
    "coordinate_order": names,
    "affine_recognition": {
        "table_row_count": len(rows), "distinct_row_count": len(R),
        "duplicate_row_count": len(rows) - len(R), "origin": origin,
        "difference_space_basis": U_basis, "difference_space_dimension": len(U_basis),
        "generated_coset_cardinality": len(affine_reconstruction),
        "generated_coset_rows": sorted(affine_reconstruction),
        "generated_coset_equals_source_table": True,
        "recognized_affine": True,
    },
    "annihilator": {
        "basis": W_basis, "dimension": len(W_basis),
        "row_space_rref": rref(W_basis, n)[0],
        "cardinality_including_zero": len(W),
        "normalized_nonzero_projective_row_count": len(projective_W),
        "normalization": "The first nonzero coefficient in native coordinate order is 1",
        "all_normalized_rows": [
            {"coefficients": h, "constant": dot(h, origin),
             "support_names": [names[i] for i in support(h)],
             "support_minimal": h in circuit_vectors}
            for h in projective_W],
    },
    "circuits": circuits,
    "circuit_bases": {
        "candidate_subset_count": len(all_bases) + len(dependent_subsets),
        "basis_count": len(all_bases), "dependent_subset_count": len(dependent_subsets),
        "dependent_subsets": dependent_subsets,
        "all_bases": all_bases,
        "full_incidence_cost_histogram": {str(k): histogram[k] for k in sorted(histogram)},
        "minimum_incidence_cost": minimum_cost,
        "all_tied_minimum_bases": minimum_bases,
        "selection": "All incidence-minimum bases retained; no sole winner selected",
        "scope": "Independent source-circuit subsets spanning the annihilator; no claim of a global optimum over all helper constructions",
    },
    "drawing_handoff": {
        "value_marks": ["0", "1", "2"],
        "cell_law": "A cell is legal exactly when the sum of its printed coefficient times each contact value equals its printed constant modulo 3",
        "all_source_circuit_arities": dict(sorted(Counter(c["arity"] for c in circuits).items())),
        "incidence_minimum_assemblies": [
            {"basis": b["id"], "cells": [{"circuit": c, "arity": circuit_lookup[c]["arity"],
                                            "contacts": [{"observation": names[i], "coefficient": coefficient}
                                                         for i, coefficient in enumerate(circuit_lookup[c]["coefficients"]) if coefficient],
                                            "constant": circuit_lookup[c]["constant"]}
                                           for c in b["circuits"]]}
            for b in minimum_bases],
        "identity_rule": "Contacts bearing the same declared observation identity must have equal field values; crossings create no identities; any number of cells may reference one identity",
        "orientation_rule": "Cell orientation creates no input/output direction",
        "geometry_status": "Three-contact weighted cells are derived. A ternary cyclic order or planar sewing is not selected; the binary even-parity polygon convention does not apply at p=3",
        "native_readback": "Solve the printed finite linear system over F_3 and existentially project away names declared private",
    },
    "additional_natively_constructed_resources": {
        "derived_unary_pins": derived_pins,
        "addition_relation": {
            "source_circuit": addition["id"],
            "rename_map": {addition_positive[0]: "x", addition_positive[1]: "y", addition_negative[0]: "z"},
            "equation": "x + y + 2*z = 0 (mod 3), equivalently z = x + y",
        },
        "native_closure": {
            "result": "All finite-arity affine relations over F_3, including empty relations",
            "proof": [
                "The source is affine. Renaming, equality agreement, coordinate identification, and existential projection preserve affine relations or emptiness.",
                "A source circuit projection supplies ternary addition. Identifying all contacts in certified source-circuit projections supplies each value pin 0, 1, and 2.",
                "Build any finite linear equation with addition cells, repeated occurrences for coefficient 2, fresh partial sums, and the needed constant pin; agree such equations and hide the partial sums. An unused coordinate can be made unconstrained by projecting addition to one coordinate.",
                "The empty relation is obtained by agreement of distinct value pins on one identity, with further coordinates handled by free unary projections. Thus every finite affine relation and contradiction is constructible.",
            ],
        },
    },
    "independent_native_handoff": {
        "choice_recorded_before_external_feedback": True,
        "request": HANDOFF_REQUEST, "rationale": HANDOFF_RATIONALE,
        "retained_names": BOUNDARY_NAMES, "hidden_names": [names[i] for i in H],
        "promised_later_probe": PROMISED_PROBE,
        "boundary_relation": {
            "rows": sorted(boundary_rows), "row_count": len(boundary_rows),
            "origin": boundary_origin, "direction_basis": boundary_U_basis,
            "dimension": len(boundary_U_basis), "annihilator_basis": boundary_W_basis,
            "circuit_equations": boundary_equations,
            "circuit_bases": [{"circuits": [e["id"] for e in boundary_equations],
                               "rank": len(boundary_W_basis),
                               "scalar_incidence_cost": sum(e["arity"] for e in boundary_equations)}],
            "minimum_incidence_cost": len(support(boundary_circuits[0])),
        },
        "promotion_expansion_certificate": {
            "example_source_basis": expansion_basis,
            "example_basis_use": "Expansion witness only; all tied incidence-minimum source bases remain offered",
            "column_order_hidden_first_then_boundary_then_constant": [names[i] for i in order_hidden_first] + ["constant"],
            "input_augmented_matrix": elimination_input,
            "row_reduced_augmented_matrix": elimination_rref,
            "pivot_columns": elimination_pivots,
            "equation_combinations": expansion_certificates,
        },
        "hidden_fibers": {
            "kernel_basis_in_source_coordinate_order": K_basis, "dimension": d,
            "hidden_assignments_per_feasible_boundary": p ** d,
            "fibers": [{"boundary": boundary, "full_source_rows": fiber,
                        "hidden_rows_in_hidden_name_order": [tuple(row[i] for i in H) for row in fiber]}
                       for boundary, fiber in sorted(fibers.items())],
        },
        "minimal_probe_interface": {
            "probe": PROMISED_PROBE,
            "restriction_values_on_kernel_basis": probe_restrictions,
            "restriction_rank": probe_rank,
            "minimum_added_F3_handles": probe_rank,
            "handle": {"name": "phase_copper", "value": "copper", "allowed_values": list(range(p))},
            "decoder_input_order": BOUNDARY_NAMES + ("phase_copper",),
            "promised_probe_decoder": "copper = phase_copper",
            "affine_decoders_for_all_original_observations": decoder_candidates,
            "remaining_hidden_dimension": d - probe_rank,
            "remaining_hidden_assignments": p ** (d - probe_rank),
            "augmented_interface_relation": "quartz + 2*meadow + 2*orbit = 0 (mod 3), with phase_copper unconstrained in F_3",
            "minimality_certificate": [{"boundary": boundary, "possible_copper_values": values}
                                       for boundary, values in sorted(probe_value_sets.items())],
            "canonical_affine_section_with_handle_zero": canonical_section,
            "all_boundary_and_handle_assignments_decode_bijectively_to_source_rows": True,
        },
    },
    "unresolved_by_the_fixed_procedure": [
        "Four source circuit bases tie at nine scalar incidences. No task-frequency data or empirical cost orders them; no sole optimum is asserted.",
        "The procedure does not define equivalence of learned rules, their cost, the cost of field arithmetic/identity syntax, or how learning cost trades against incidences. Exact conditional counts are supplied for three declared rule conventions, not presented as empirical author-learning costs.",
        "Under one parameterized weighted-sum law every basis uses one cell schema. Counting each named factor separately gives three. Quotienting concrete equations only by contact permutations and nonzero equation scaling gives two or three among the tied minimum bases. These conventions need not predict human learning effort.",
        "Incidence optimization covers circuit bases of the supplied relation. It does not optimize all factorizations with additional native resources or fresh hidden helpers.",
        "The procedure requires intended native use to select retained observations and promised probes. The handoff here is an independent explicit designer choice, not a boundary inferred from the table.",
        "Reference identity cells are determined sufficiently for semantic use, but no unique cyclic order, planar drawing, surface sewing, icon design, or directional layout follows from these algebraic data.",
        "A new-agent/no-history computation is formal holdout evidence only. It supplies no observed novice comprehension, authoring speed, error rate, or human usability result.",
    ],
    "verification": {
        "arithmetic": "Exact integer arithmetic modulo the input prime; no floating-point linear algebra",
        "source_universe_assignments_checked_per_basis": len(universe),
        "all_claimed_finite_set_equalities_asserted": True,
        "affine_source_equality": True,
        "all_circuit_projection_equalities": True,
        "all_basis_agreement_equalities": True,
        "all_boundary_fibers_checked": True,
        "all_probe_decoders_checked": True,
        "runtime_dependencies": "Python 3 standard library only",
        "reproduce": "python3 holdout_designer_check.py",
    },
}

json_path = ROOT / "holdout-design.json"
json_path.write_text(json.dumps(findings, indent=2) + "\n")

md = [
    "# Independent formal holdout derivation", "",
    "I read only `DISCOVERY.md` and `holdout-source.json` as substantive inputs. No target parts, equations, boundary, geometry, or earlier example was supplied. No external arithmetic feedback was used. This is a new-agent/no-history formal exercise, not human usability evidence.", "",
    "Exact arithmetic and every finite equality below are reproduced by `python3 holdout_designer_check.py`; `holdout-design.json` records all rows, bases, and certificates.", "",
    "## Affine recognition and annihilator", "",
    f"The {len(R)} distinct source rows equal `a + U` over F_{p}, with `a = {origin}`, `dim U = {len(U_basis)}`, and basis:", "",
    "```text", *[str(row) for row in U_basis], "```", "",
    f"In coordinate order {', '.join(names)}, the annihilator has dimension {len(W_basis)}, {len(W)} vectors including zero, and {len(projective_W)} nonzero rows modulo nonzero scalar multiplication. One basis is:", "",
    "```text", *[str(row) for row in W_basis], "```", "",
    "## All support-minimal circuit equations", "",
    "Each equation is modulo 3. Its full one-equation solution set equals the source projection onto exactly its displayed names. All projected row lists and equation solution lists are printed in the JSON certificate.", "",
    "| Circuit | Equation | Arity | Projection rows |",
    "|---|---|---:|---:|",
]
for c in circuits:
    md.append(f"| {c['id']} | `{c['equation']}` | {c['arity']} | {c['projection_certificate']['cardinality']} |")
md += ["", "## Exhaustive circuit-basis costs", "",
       f"Of {len(all_bases) + len(dependent_subsets)} three-circuit subsets, {len(all_bases)} are bases and {len(dependent_subsets)} are dependent. Every basis reconstructs all and only the {len(R)} native rows by agreement.", "",
       "| Scalar incidences | Number of bases |", "|---:|---:|"]
for cost in sorted(histogram):
    md.append(f"| {cost} | {histogram[cost]} |")
md += ["", "All tied minimum bases:", "",
       "| Basis | Circuits | Incidences | Optional concrete-rule schema count |",
       "|---|---|---:|---:|"]
for b in minimum_bases:
    md.append(f"| {b['id']} | {', '.join(b['circuits'])} | {b['scalar_incidence_cost']} | {b['optional_rule_counts']['up_to_contact_permutation_and_nonzero_equation_scaling']} |")
md += ["", "The last column counts equations up to contact permutation and nonzero whole-equation scaling. It is one explicitly declared convention. A parameterized weighted-sum law gives one schema for every basis; counting named equations separately gives three. The procedure does not specify learned-rule equivalence, learning costs, or a tradeoff against incidences, so it does not establish a unique overall winner.", "",
       "Every minimum basis gives three cells with three scalar contacts each. Contacts print their coefficients and take marks `0`, `1`, or `2`; a cell is legal exactly when its weighted sum equals its constant modulo 3. Equal declared observation identities have equal values. Crossings have no identification meaning, and orientation gives no input/output direction. The p=2 even-parity polygon rule does not apply. The three four-contact circuit factors remain certified reusable alternatives.", "",
       "## Derived resources", "",
       "No pins were supplied externally. Identification nevertheless derives all three unary pins:", ""]
for pin in derived_pins:
    cert = pin["certificate"]
    md.append(f"- Project to {cert['source_circuit']}, identify every contact with `t`, and obtain `{cert['equation']}`, hence `t = {pin['value']}`.")
md += ["", f"Renaming {addition['id']} supplies `z = x + y`. Addition, the derived pins, agreement, and hiding construct every finite affine system over F_3; distinct pins agreed on one identity construct contradiction. Conversely, all supplied operations preserve affine relations or emptiness. This identifies the native closure without introducing uncertified independent factors.", "",
       "## Independently chosen native handoff", "",
       HANDOFF_REQUEST, "", HANDOFF_RATIONALE, "",
       "This choice was reported before any reviewer feedback. The retained order is `(quartz, meadow, orbit)`; the hidden order is `(copper, willow, harbor)`.", "",
       "The exact boundary equation is:", "",
       "```text", boundary_equations[0]["equation"], "```", "",
       f"It admits {len(boundary_rows)} assignments and has dimension {len(boundary_U_basis)}. As an expansion witness, use source basis {expansion_basis['id']} ({', '.join(expansion_basis['circuits'])}); the boundary row is the linear combination `{expansion_certificates[0]['combination_of_basis_equations']}` of those source rows. This use does not prefer that basis over its tied rivals. The JSON prints the augmented matrix reduced with hidden columns first.", "",
       f"The kernel of projection to the retained names has basis `{K_basis}` in source coordinate order, hence dimension `{d}`. Each feasible boundary has exactly `{p ** d}` hidden assignments.", "",
       "### Minimal additional interface for later copper queries", "",
       f"The copper linear form takes restriction `{probe_restrictions}` on the kernel basis and has rank `{probe_rank}`. Expose one F_3 handle `phase_copper = copper`. For every feasible boundary, all three copper values occur, so boundary feasibility and the count alone cannot recover it. One handle is necessary and sufficient; the remaining hidden multiplicity is one.", "",
       "An affine decoder for the entire native assignment, with `q = quartz`, `m = meadow`, `o = orbit`, and `t = phase_copper`, is:", "",
       "```text", "copper = t", "willow = q + 2*t + 2", "harbor = t + 2*o + 1", "quartz = q", "meadow = m", "orbit = o", "```", "",
       "All equations use arithmetic modulo 3, and the interface requires `q + 2*m + 2*o = 0`. Every one of the 9 boundary assignments and 3 handle values decodes to exactly one source row. Setting the handle to zero defines an affine section; changing it adds a multiple of the displayed kernel vector.", "",
       "## Limits of the result", "",
       "The finite circuit-basis search is exhaustive, but it is not an optimization over all constructions with extra resources or hidden helpers. Neither the native table nor the procedure selects an intended boundary, a promised probe set, a unique drawing layout, or an empirical learning-cost model. The handoff makes its boundary and probe policy explicit. No claim about human usability follows from this exercise.", ""]
md_path = ROOT / "holdout-designer.md"
md_path.write_text("\n".join(md))

print(json.dumps({"affine_dimension": len(U_basis), "annihilator_dimension": len(W_basis),
                  "projective_annihilator_rows": len(projective_W), "circuits": len(circuits),
                  "circuit_bases": len(all_bases), "incidence_histogram": dict(sorted(histogram.items())),
                  "minimum_bases": [b["circuits"] for b in minimum_bases],
                  "boundary_equations": [e["equation"] for e in boundary_equations],
                  "hidden_dimension": d, "probe_rank": probe_rank,
                  "written": [str(json_path), str(md_path)]}, indent=2))
