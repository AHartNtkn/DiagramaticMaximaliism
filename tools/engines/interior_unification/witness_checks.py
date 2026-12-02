#!/usr/bin/env python3
"""Exact finite arithmetic evidence for the witnesses proved in PROOFS.md.

Run with: python3 -I witness_checks.py

This program is independent of every sibling file. It uses no floating-point
arithmetic. Its finite enumerations accompany the general mathematical proofs;
passing them does not establish a theorem about unsampled infinite instances.
"""

from fractions import Fraction
from itertools import permutations, product
from math import isqrt, lcm
import json
import sys


class WitnessFailure(Exception):
    def __init__(self, label, evidence):
        super().__init__(label)
        self.label = label
        self.evidence = evidence


class Checks:
    def __init__(self):
        self.count = 0

    def require(self, condition, label, evidence=None):
        self.count += 1
        if not condition:
            raise WitnessFailure(label, evidence)

    def equal(self, actual, expected, label):
        self.require(
            actual == expected,
            label,
            {"actual": actual, "expected": expected},
        )


def encode_exact(value):
    if isinstance(value, Fraction):
        return {"numerator": value.numerator, "denominator": value.denominator}
    if isinstance(value, set):
        return sorted(value, key=repr)
    raise TypeError("Unsupported JSON evidence type: " + type(value).__name__)


def monoid_product(x, y):
    return y if x == 0 else x


def check_three_element_monoid(checks):
    states = tuple(range(3))
    table = [[monoid_product(x, y) for y in states] for x in states]
    for x, y in product(states, repeat=2):
        checks.require(monoid_product(x, y) in states, "monoid closure")
    for x in states:
        checks.equal(monoid_product(0, x), x, "left unit")
        checks.equal(monoid_product(x, 0), x, "right unit")
    for x, y, z in product(states, repeat=3):
        checks.equal(
            monoid_product(monoid_product(x, y), z),
            monoid_product(x, monoid_product(y, z)),
            "three-element associativity",
        )
    checks.equal(monoid_product(1, 2), 1, "a times b")
    checks.equal(monoid_product(2, 1), 2, "b times a")
    failures = []
    for a, b, c, d in product(states, repeat=4):
        left = monoid_product(monoid_product(a, b), monoid_product(c, d))
        right = monoid_product(monoid_product(a, c), monoid_product(b, d))
        if left != right:
            failures.append({"input": [a, b, c, d], "left": left, "right": right})
    selected = {"input": [0, 1, 2, 0], "left": 1, "right": 2}
    checks.require(selected in failures, "specified interchange failure", failures)
    for square in range(2):
        small = ((0, 1), (1, square))
        checks.require(
            all(small[x][y] == small[y][x] for x, y in product(range(2), repeat=2)),
            "every two-element table with designated unit is commutative",
            small,
        )
    return {
        "states": ["e", "a", "b"],
        "table_indices": table,
        "associative_triples_checked": 27,
        "interchange_quadruples_checked": 81,
        "interchange_failure_count": len(failures),
        "specified_failure": selected,
        "two_element_unital_tables_checked": 2,
    }


def heisenberg_product(x, y):
    a, b, c = x
    d, e, f = y
    return (a + d, b + e, c + f + a * e)


def heisenberg_inverse(x):
    a, b, c = x
    return (-a, -b, -c + a * b)


def group_power(multiply, identity, element, exponent):
    if exponent < 0:
        raise ValueError("group_power expects a nonnegative exponent")
    value = identity
    for unused in range(exponent):
        value = multiply(value, element)
    return value


def commutator(multiply, inverse, x, y):
    return multiply(multiply(multiply(x, y), inverse(x)), inverse(y))


def check_heisenberg(checks):
    identity = (0, 0, 0)
    sample = tuple(product(range(-1, 2), repeat=3))
    for x in sample:
        checks.equal(heisenberg_product(identity, x), x, "Heisenberg left identity")
        checks.equal(heisenberg_product(x, identity), x, "Heisenberg right identity")
        checks.equal(
            heisenberg_product(x, heisenberg_inverse(x)), identity, "Heisenberg inverse"
        )
        checks.equal(
            heisenberg_product(heisenberg_inverse(x), x), identity, "Heisenberg left inverse"
        )
    for x, y, z in product(sample, repeat=3):
        checks.equal(
            heisenberg_product(heisenberg_product(x, y), z),
            heisenberg_product(x, heisenberg_product(y, z)),
            "Heisenberg associativity sample",
        )
    for x, y in product(sample, repeat=2):
        expected = (0, 0, x[0] * y[1] - y[0] * x[1])
        checks.equal(
            commutator(heisenberg_product, heisenberg_inverse, x, y),
            expected,
            "Heisenberg commutator formula sample",
        )
        xy = heisenberg_product(x, y)
        checks.equal(xy[:2], (x[0] + y[0], x[1] + y[1]), "abelian projection sample")
    u, v = (1, 0, 0), (0, 1, 0)
    z = commutator(heisenberg_product, heisenberg_inverse, u, v)
    checks.equal(z, (0, 0, 1), "specified Heisenberg commutator")
    checks.require(z != identity, "Heisenberg commutator nonidentity")
    checks.equal(z[:2], identity[:2], "equal abelian observations")
    powers = []
    for n in range(-8, 9):
        base = z if n >= 0 else heisenberg_inverse(z)
        value = group_power(heisenberg_product, identity, base, abs(n))
        checks.equal(value, (0, 0, n), "central power sample")
        powers.append({"exponent": n, "value": value})
    checks.require(
        all(heisenberg_product(z, x) != x for x in sample),
        "regular translation moves every sampled state",
    )
    return {
        "sample": {"coordinates": [-1, 0, 1], "state_count": len(sample)},
        "associativity_triples_checked": len(sample) ** 3,
        "commutator_pairs_checked": len(sample) ** 2,
        "u": u,
        "v": v,
        "commutator": z,
        "abelian_projection": z[:2],
        "central_powers": powers,
        "scope": "Bounded arithmetic checks; the general group identities and torsion-free proof are in PROOFS.md.",
    }


def is_prime(n):
    return n >= 2 and all(n % d != 0 for d in range(2, isqrt(n) + 1))


def check_integral_certificates(checks):
    evidence = []
    for coefficient, target, modulus in ((2, 1, 2), (4, 2, 4)):
        character = 1
        rational_solution = Fraction(target, coefficient)
        checks.equal(coefficient * rational_solution, target, "rational equation witness")
        checks.require(rational_solution.denominator != 1, "rational witness is nonintegral")
        checks.equal(character * coefficient % modulus, 0, "modular annihilator")
        checks.require(character * target % modulus != 0, "modular target separation")
        residue_outputs = [coefficient * x % modulus for x in range(modulus)]
        checks.require(target % modulus not in residue_outputs, "exhaustive modular infeasibility")
        evidence.append({
            "coefficient": coefficient,
            "target": target,
            "rational_solution": rational_solution,
            "modulus": modulus,
            "character": character,
            "annihilator_value": character * coefficient % modulus,
            "target_value": character * target % modulus,
            "all_residue_outputs": residue_outputs,
        })
    primes = [p for p in range(2, 98) if is_prime(p)]
    for p in primes:
        for y in range(p):
            checks.require(
                (4 * y) % p != 0 or (2 * y) % p == 0,
                "no prime-modulus separator for 4x=2 in sample",
                {"prime": p, "character": y},
            )
    return {
        "certificates": evidence,
        "primes_checked_for_absence_of_4x_equals_2_separator": primes,
        "scope": "The displayed modular certificates prove the two failures; prime-modulus enumeration is restricted to the listed primes.",
    }


def check_convex_hull_hole(checks):
    original = (Fraction(0), Fraction(2))
    extended = (Fraction(0), Fraction(1), Fraction(2))
    target = Fraction(1)
    weights = (Fraction(1, 2), Fraction(1, 2))
    checks.equal(sum(weights, Fraction(0)), 1, "convex weights sum")
    checks.require(all(t >= 0 for t in weights), "convex weights nonnegative")
    checks.equal(sum((t * x for t, x in zip(weights, original)), Fraction(0)), target, "midpoint")
    checks.require(target not in original and target in extended, "exact membership differs")
    checks.equal((min(original), max(original)), (min(extended), max(extended)), "one-dimensional hull endpoints")
    coefficients = tuple(Fraction(n, d) for n in range(-3, 4) for d in (1, 2))
    valid_tests = 0
    for slope, intercept in product(coefficients, repeat=2):
        at_zero = intercept
        at_two = 2 * slope + intercept
        at_midpoint = slope + intercept
        checks.equal(at_midpoint, (at_zero + at_two) / 2, "affine midpoint identity")
        if at_zero >= 0 and at_two >= 0:
            valid_tests += 1
            checks.require(at_midpoint >= 0, "sampled valid affine test passes midpoint")
    return {
        "original": original,
        "extended": extended,
        "target": target,
        "weights": weights,
        "common_hull_endpoints": [min(original), max(original)],
        "affine_tests_checked": len(coefficients) ** 2,
        "sampled_tests_valid_on_original": valid_tests,
    }


def standard_example_leq(x, y):
    return x == y or (x[0] == "a" and y[0] == "b" and x[1] != y[1])


def check_standard_examples(checks):
    results = []
    for n in range(2, 7):
        states = tuple((kind, i) for kind in ("a", "b") for i in range(n))
        images = {}
        for kind, i in states:
            if kind == "a":
                images[(kind, i)] = tuple(1 if j == i else 0 for j in range(n))
            else:
                images[(kind, i)] = tuple(0 if j == i else 2 for j in range(n))
        checks.equal(len(set(images.values())), len(states), "standard-example injectivity")
        for x, y in product(states, repeat=2):
            coordinate_relation = all(a <= b for a, b in zip(images[x], images[y]))
            checks.equal(coordinate_relation, standard_example_leq(x, y), "exact order reflection")
        for x, y, z in product(states, repeat=3):
            checks.require(
                not (standard_example_leq(x, y) and standard_example_leq(y, z))
                or standard_example_leq(x, z),
                "standard-example transitivity",
            )
        reversals = []
        for coordinate in range(n):
            reversed_indices = [
                i for i in range(n)
                if images[("a", i)][coordinate] > images[("b", i)][coordinate]
            ]
            checks.equal(reversed_indices, [coordinate], "specified diagonal reversal")
            reversals.append([i + 1 for i in reversed_indices])
        results.append({
            "n": n,
            "ordered_pairs_checked": len(states) ** 2,
            "images": {kind + str(i + 1): images[(kind, i)] for kind, i in states},
            "diagonal_pairs_reversed_by_each_coordinate": reversals,
        })
    return {
        "embeddings": results,
        "scope": "Exact embeddings for n=2 through 6; the general dimension lower bound is proved in PROOFS.md.",
    }


def permutation_product(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def permutation_inverse(p):
    result = [0] * len(p)
    for i, image in enumerate(p):
        result[image] = i
    return tuple(result)


def permutation_parity(p):
    return sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p))) % 2


def validate_finite_group(checks, states, multiply, identity, inverse, name):
    state_set = set(states)
    for x, y in product(states, repeat=2):
        checks.require(multiply(x, y) in state_set, name + " closure")
    for x in states:
        checks.equal(multiply(identity, x), x, name + " left identity")
        checks.equal(multiply(x, identity), x, name + " right identity")
        checks.require(inverse(x) in state_set, name + " inverse membership")
        checks.equal(multiply(x, inverse(x)), identity, name + " right inverse")
        checks.equal(multiply(inverse(x), x), identity, name + " left inverse")
    for x, y, z in product(states, repeat=3):
        checks.equal(multiply(multiply(x, y), z), multiply(x, multiply(y, z)), name + " associativity")


def check_symmetric_group_holonomy(checks):
    states = tuple(permutations(range(3)))
    identity = (0, 1, 2)
    validate_finite_group(checks, states, permutation_product, identity, permutation_inverse, "S3")
    s, t = (1, 0, 2), (0, 2, 1)
    h = commutator(permutation_product, permutation_inverse, s, t)
    checks.equal(h, (2, 0, 1), "S3 specified commutator")
    checks.require(h != identity, "S3 commutator nonidentity")
    checks.equal(group_power(permutation_product, identity, h, 3), identity, "S3 commutator cube")
    regular_fixed = [g for g in states if permutation_product(h, g) == g]
    natural_fixed = [i for i in range(3) if h[i] == i]
    checks.equal(regular_fixed, [], "commutator regular action has no fixed point")
    checks.equal(natural_fixed, [], "commutator natural action has no fixed point")
    checks.equal([i for i in range(3) if s[i] == i], [2], "nonidentity transposition fixes a natural-action point")
    checks.equal([g for g in states if permutation_product(s, g) == g], [], "transposition regular action has no fixed point")
    for p, q in product(states, repeat=2):
        checks.equal(
            permutation_parity(permutation_product(p, q)),
            (permutation_parity(p) + permutation_parity(q)) % 2,
            "parity homomorphism",
        )
    commutators = {
        commutator(permutation_product, permutation_inverse, p, q)
        for p, q in product(states, repeat=2)
    }
    parity_kernel = {g for g in states if permutation_parity(g) == 0}
    checks.equal(commutators, parity_kernel, "S3 commutators equal parity kernel")
    for p, q in product(tuple(commutators), repeat=2):
        checks.require(permutation_product(p, q) in commutators, "S3 commutators form a subgroup")
    checks.equal(permutation_parity(h), permutation_parity(identity), "equal abelianization values")
    return {
        "permutation_convention": "Tuple p lists p(0),p(1),p(2); product(p,q)=p after q.",
        "s": s,
        "t": t,
        "commutator": h,
        "regular_fixed_points": regular_fixed,
        "natural_fixed_points": natural_fixed,
        "identity_regular_fixed_point_count": len(states),
        "commutator_subgroup": sorted(commutators),
        "abelianization_value": permutation_parity(h),
        "transposition_natural_fixed_points": [2],
        "transposition_regular_fixed_points": [],
    }


def element_order(multiply, identity, element, group_size):
    value = identity
    for exponent in range(1, group_size + 1):
        value = multiply(value, element)
        if value == identity:
            return exponent
    raise WitnessFailure("element order not found within finite group size", {"element": element})


def check_finite_catalog_exponent(checks):
    records = []
    all_orders = []
    for size in (2, 3):
        states = tuple(range(size))
        multiply = lambda a, b, modulus=size: (a + b) % modulus
        inverse = lambda a, modulus=size: (-a) % modulus
        validate_finite_group(checks, states, multiply, 0, inverse, "C" + str(size))
        orders = [element_order(multiply, 0, g, size) for g in states]
        records.append({"group": "C" + str(size), "element_orders": orders})
        all_orders.extend(orders)
    states = tuple(permutations(range(3)))
    identity = (0, 1, 2)
    orders = [element_order(permutation_product, identity, g, len(states)) for g in states]
    records.append({"group": "S3", "element_orders": orders})
    all_orders.extend(orders)
    exponent = lcm(*all_orders)
    checks.equal(exponent, 6, "catalog exponent")
    for size in (2, 3):
        for g in range(size):
            checks.equal(exponent * g % size, 0, "cyclic catalog exponent law")
    for g in states:
        checks.equal(group_power(permutation_product, identity, g, exponent), identity, "S3 catalog exponent law")
    countermodel_size = exponent + 1
    countermodel = tuple(range(countermodel_size))
    multiply = lambda a, b: (a + b) % countermodel_size
    inverse = lambda a: (-a) % countermodel_size
    validate_finite_group(checks, countermodel, multiply, 0, inverse, "exponent countermodel")
    countervalue = group_power(multiply, 0, 1, exponent)
    checks.require(countervalue != 0, "cyclic countermodel fails catalog law")
    return {
        "catalog": records,
        "catalog_exponent": exponent,
        "countermodel": "C" + str(countermodel_size),
        "generator": 1,
        "generator_to_catalog_exponent": countervalue,
        "countermodel_identity": 0,
    }


def symmetric_determinant(a, b, c):
    return a * c - b * b


def quadratic_value(a, b, c, x, y):
    return a * x * x + 2 * b * x * y + c * y * y


def check_psd_weak_infeasibility_samples(checks):
    sample_numbers = (1, 2, 3, 4, 8, 16, 32, 64, 128)
    test_values = tuple(Fraction(n, d) for n, d in ((-2, 1), (-1, 1), (-1, 2), (0, 1), (1, 2), (1, 1), (2, 1)))
    approaching = []
    previous_distance = None
    for n in sample_numbers:
        a, b, c = Fraction(1, n), Fraction(1), Fraction(n)
        checks.require(a > 0 and c >= 0, "PSD sample diagonal signs")
        checks.equal(symmetric_determinant(a, b, c), 0, "PSD sample determinant")
        for x, y in product(test_values, repeat=2):
            value = quadratic_value(a, b, c, x, y)
            checks.equal(value, (x + n * y) ** 2 / n, "rank-one quadratic identity")
            checks.require(value >= 0, "PSD sample quadratic value")
        distance_squared = a * a
        checks.equal(distance_squared, Fraction(1, n * n), "distance to affine infeasible family")
        if previous_distance is not None:
            checks.require(distance_squared < previous_distance, "strictly decreasing sampled distances")
        previous_distance = distance_squared
        approaching.append({"n": n, "matrix": [[a, b], [b, c]], "squared_distance_to_same_c_affine_matrix": distance_squared})
    bad_samples = []
    for c in test_values:
        checks.equal(symmetric_determinant(Fraction(0), Fraction(1), c), -1, "target affine family determinant")
        x = -(abs(c) + 1)
        value = quadratic_value(Fraction(0), Fraction(1), c, x, Fraction(1))
        checks.require(value < 0, "explicit negative quadratic value in target family")
        bad_samples.append({"c": c, "test_vector": [x, 1], "quadratic_value": value})
    excluded_functionals = 0
    admissible_functionals = []
    for u, v in product(test_values, repeat=2):
        if v != 0:
            a, b = Fraction(1), -(abs(u) + 1) / v
            c = b * b
            checks.equal(symmetric_determinant(a, b, c), 0, "functional counterexample is projected PSD")
            checks.require(u * a + v * b < 0, "nonzero b-coefficient is not globally nonnegative")
            excluded_functionals += 1
        elif u < 0:
            checks.require(u < 0, "negative a-coefficient fails at projected identity direction")
            excluded_functionals += 1
        else:
            checks.equal(u * 0 + v * 1, 0, "remaining functional cannot strictly separate target")
            admissible_functionals.append([u, v])
    return {
        "target_projection": [0, 1],
        "approaching_psd_samples": approaching,
        "infeasible_affine_family_samples": bad_samples,
        "sampled_functional_count": len(test_values) ** 2,
        "functionals_rejected_by_exact_counterexamples": excluded_functionals,
        "remaining_sampled_functionals": admissible_functionals,
        "scope": "Finite rational arithmetic samples; nonclosedness and absence of any strict separator are proved in PROOFS.md.",
    }


def difunctionality_failure(relation):
    for x, xp, y, yp in product(range(2), repeat=4):
        if (x, y) in relation and (xp, y) in relation and (xp, yp) in relation and (x, yp) not in relation:
            return {"x": x, "x_prime": xp, "y": y, "y_prime": yp, "missing_pair": [x, yp]}
    return None


def relation_from_labels(left, right):
    return {(x, y) for x, y in product(range(2), repeat=2) if left[x] == right[y]}


def find_equality_labels(relation):
    for labels in product(range(4), repeat=4):
        left, right = labels[:2], labels[2:]
        if relation_from_labels(left, right) == relation:
            return {"left": left, "right": right}
    return None


def connected_component_labels(relation):
    neighbors = [set() for unused in range(4)]
    for x, y in relation:
        neighbors[x].add(y + 2)
        neighbors[y + 2].add(x)
    labels = [-1] * 4
    next_label = 0
    for initial in range(4):
        if labels[initial] != -1:
            continue
        labels[initial] = next_label
        pending = [initial]
        while pending:
            vertex = pending.pop()
            for neighbor in sorted(neighbors[vertex]):
                if labels[neighbor] == -1:
                    labels[neighbor] = next_label
                    pending.append(neighbor)
        next_label += 1
    return {"left": tuple(labels[:2]), "right": tuple(labels[2:])}


def check_all_binary_relations(checks):
    pairs = tuple(product(range(2), repeat=2))
    records = []
    difunctional_count = 0
    equality_count = 0
    for mask in range(16):
        relation = {pair for bit, pair in enumerate(pairs) if mask & (1 << bit)}
        failure = difunctionality_failure(relation)
        difunctional = failure is None
        labels = find_equality_labels(relation)
        has_equality_labels = labels is not None
        checks.equal(difunctional, has_equality_labels, "2x2 difunctionality versus exhaustive equality-label search")
        constructed = connected_component_labels(relation)
        reconstructed = relation_from_labels(constructed["left"], constructed["right"])
        checks.equal(reconstructed == relation, difunctional, "connected-component label construction")
        if has_equality_labels:
            checks.equal(relation_from_labels(labels["left"], labels["right"]), relation, "returned equality labels reconstruct relation")
        if failure is not None:
            x, xp, y, yp = failure["x"], failure["x_prime"], failure["y"], failure["y_prime"]
            checks.require(
                (x, y) in relation and (xp, y) in relation and (xp, yp) in relation and (x, yp) not in relation,
                "explicit difunctionality failure",
                failure,
            )
        difunctional_count += int(difunctional)
        equality_count += int(has_equality_labels)
        records.append({
            "mask": mask,
            "pairs": sorted(relation),
            "difunctional": difunctional,
            "equality_labels": labels,
            "component_labels": constructed,
            "failure": failure,
        })
    checks.equal(difunctional_count, 12, "number of difunctional 2x2 relations")
    checks.equal(equality_count, 12, "number of equality-label 2x2 relations")
    specified = {(0, 0), (1, 0), (1, 1)}
    checks.require(difunctionality_failure(specified) is not None, "specified three-edge failure")
    checks.equal(find_equality_labels(specified), None, "specified three-edge relation has no equality labels")
    return {
        "relations_checked": 16,
        "label_alphabet_size": 4,
        "possible_label_assignments_per_relation": 4 ** 4,
        "label_bound_reason": "Four vertices use at most four distinct values, so every equality-label decomposition can be relabeled into this alphabet.",
        "difunctional_count": difunctional_count,
        "equality_decomposable_count": equality_count,
        "relations": records,
    }


def main():
    checks = Checks()
    results = {}
    current = None
    suites = (
        ("three_element_monoid", check_three_element_monoid),
        ("integer_heisenberg", check_heisenberg),
        ("integral_modular_certificates", check_integral_certificates),
        ("convex_hull_midpoint_hole", check_convex_hull_hole),
        ("standard_example_embeddings", check_standard_examples),
        ("symmetric_group_holonomy", check_symmetric_group_holonomy),
        ("finite_catalog_exponent", check_finite_catalog_exponent),
        ("psd_weak_infeasibility_samples", check_psd_weak_infeasibility_samples),
        ("all_2x2_relations", check_all_binary_relations),
    )
    try:
        for name, run in suites:
            current = name
            before = checks.count
            evidence = run(checks)
            results[name] = {"status": "PASS", "checks": checks.count - before, "evidence": evidence}
    except WitnessFailure as failure:
        output = {
            "status": "FAIL",
            "suite": current,
            "check": failure.label,
            "evidence": failure.evidence,
            "checks_completed": checks.count,
        }
        print(json.dumps(output, default=encode_exact, sort_keys=True, separators=(",", ":")))
        return 1
    except Exception as error:
        output = {"status": "ERROR", "suite": current, "error_type": type(error).__name__, "message": str(error)}
        print(json.dumps(output, sort_keys=True, separators=(",", ":")))
        return 1
    output = {
        "status": "PASS",
        "arithmetic": "integers and exact fractions",
        "scope": "Finite witness checks and explicitly bounded samples; general proofs are not inferred from finite sampling.",
        "suite_count": len(suites),
        "check_count": checks.count,
        "results": results,
    }
    print(json.dumps(output, default=encode_exact, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
