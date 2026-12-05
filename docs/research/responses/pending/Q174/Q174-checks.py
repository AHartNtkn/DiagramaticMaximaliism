#!/usr/bin/env python3
"""Exact finite checks for Q174.

Default execution uses only Python's standard library:
    python3 Q174-checks.py

Optional illustration (requires matplotlib):
    python3 Q174-checks.py --figure Q174-figures.png

The finite reference-selection functions accept arbitrary finite tables.
These checks establish the listed finite instances, not the universal theorems
or a general geometric synthesis implementation.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path


def subsets(values):
    values = tuple(values)
    return [
        tuple(values[i] for i in range(len(values)) if mask & (1 << i))
        for mask in range(1 << len(values))
    ]


def common_answers(indices, witnesses):
    indices = tuple(indices)
    if not indices:
        return set().union(*witnesses)
    result = set(witnesses[indices[0]])
    for i in indices[1:]:
        result.intersection_update(witnesses[i])
    return result


def observation_fibres(base, references, selected):
    fibres = defaultdict(list)
    for state, initial in enumerate(base):
        token = (initial, tuple(references[i][state] for i in selected))
        fibres[token].append(state)
    return dict(fibres)


def finite_decoder(base, references, selected, witnesses):
    """Return one valid finite decoder, or None if a fibre has no answer."""
    result = {}
    for token, states in observation_fibres(base, references, selected).items():
        possible = common_answers(states, witnesses)
        if not possible:
            return None
        result[token] = min(possible)
    return result


def minimal_bad_sets(base, witnesses):
    bad = []
    for states in sorted(subsets(range(len(base))), key=lambda s: (len(s), s)):
        if not states or len({base[s] for s in states}) != 1:
            continue
        if common_answers(states, witnesses):
            continue
        state_set = frozenset(states)
        if not any(previous <= state_set for previous in bad):
            bad.append(state_set)
    return bad


def separating_references(states, references):
    return frozenset(
        i for i, values in enumerate(references)
        if len({values[state] for state in states}) > 1
    )


def minimal_sufficient_sets(base, references, witnesses):
    valid = []
    for selected in sorted(
        subsets(range(len(references))), key=lambda s: (len(s), s)
    ):
        chosen = frozenset(selected)
        if any(old <= chosen for old in valid):
            continue
        if finite_decoder(base, references, selected, witnesses) is not None:
            valid.append(chosen)
    return valid


def check_references():
    all_answers = (0, 1, 2)
    nonempty_witness_sets = [
        frozenset(s) for s in subsets(all_answers) if s
    ]
    base_partitions = [(0, 0, 0), (0, 0, 1), (0, 1, 2)]
    references = [(0, 0, 1), (0, 1, 0), (0, 1, 2)]
    checks = 0
    for witnesses in product(nonempty_witness_sets, repeat=3):
        for base in base_partitions:
            bad = minimal_bad_sets(base, witnesses)
            edges = [separating_references(b, references) for b in bad]
            for selected in subsets(range(3)):
                hit_every_edge = all(set(selected) & edge for edge in edges)
                decoder = finite_decoder(base, references, selected, witnesses)
                assert hit_every_edge == (decoder is not None)
                if decoder is not None:
                    for token, states in observation_fibres(
                        base, references, selected
                    ).items():
                        assert all(decoder[token] in witnesses[s] for s in states)
                checks += 1

    triple = [frozenset((0, 1)), frozenset((1, 2)), frozenset((0, 2))]
    assert all(common_answers(pair, triple) for pair in combinations(range(3), 2))
    assert not common_answers(range(3), triple)
    assert minimal_bad_sets((0, 0, 0), triple) == [frozenset((0, 1, 2))]
    assert finite_decoder((0, 0, 0), references, (), triple) is None
    assert finite_decoder((0, 0, 0), references, (0,), triple) is not None

    hidden_answers = [frozenset(("one_half",)), frozenset(("two_thirds",))]
    constant_reference = [(0, 0)]
    assert minimal_sufficient_sets(
        (0, 0), constant_reference, hidden_answers
    ) == []
    actual_reference = [("infinity", "two")]
    assert minimal_sufficient_sets(
        (0, 0), actual_reference, hidden_answers
    ) == [frozenset((0,))]

    return {
        "nonempty_witness_assignments": len(nonempty_witness_sets) ** 3,
        "base_partitions": len(base_partitions),
        "reference_subsets": 8,
        "exhaustive_cases": checks,
        "pairwise_witness_counterexample": "verified",
        "hidden_reference_impossibility": "verified",
    }


def determinant2(u, v):
    return u[0] * v[1] - u[1] * v[0]


def projective_point(x):
    return (F(1), F(0)) if x is None else (F(x), F(1))


def cross_ratio_h(a, b, c, d):
    denominator = determinant2(c, b) * determinant2(d, a)
    assert denominator
    return determinant2(c, a) * determinant2(d, b) / denominator


def cross_ratio(a, b, c, d):
    return cross_ratio_h(*(projective_point(p) for p in (a, b, c, d)))


def projectivity(k, x):
    return k * x / (1 + (k - 1) * x)


def harmonic_value(a, b, i):
    if i is None:
        return (a + b) / 2
    denominator = 2 * i - a - b
    return None if not denominator else (i * (a + b) - 2 * a * b) / denominator


def cross3(u, v):
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def point(x, y):
    return F(x), F(y), F(1)


def affine(p):
    assert p[2]
    return p[0] / p[2], p[1] / p[2]


def collinear(a, b, c):
    line = cross3(a, b)
    return sum(line[i] * c[i] for i in range(3)) == 0


def harmonic_intermediates(a, b, i, l, t):
    n = cross3(cross3(i, t), cross3(l, b))
    p = cross3(cross3(a, n), cross3(b, t))
    return n, p


def harmonic_construction(a, b, i, l, t):
    n, p = harmonic_intermediates(a, b, i, l, t)
    m = cross3(cross3(l, p), cross3(a, b))
    return n, p, m


def check_projective():
    a, b = F(0), F(1)
    ks = [F(1, 5), F(1, 2), F(1), F(2), F(3), F(5)]
    pool = [F(0), F(1, 5), F(1, 3), F(1, 2), F(2, 3), F(4, 5), F(1)]
    invariance_checks = 0
    for k in ks:
        assert projectivity(k, a) == a
        assert projectivity(k, b) == b
        for x, y in combinations(pool, 2):
            assert projectivity(k, x) < projectivity(k, y)
        for quadruple in combinations(pool, 4):
            transformed = tuple(projectivity(k, x) for x in quadruple)
            assert cross_ratio(*quadruple) == cross_ratio(*transformed)
            invariance_checks += 1

    for x, y in product(pool[1:-1], repeat=2):
        k = y * (1 - x) / (x * (1 - y))
        assert k > 0 and projectivity(k, x) == y

    references = [None, F(-2), F(-1), F(1, 4), F(1, 3), F(1, 2), F(2), F(3)]
    for i in references:
        m = harmonic_value(a, b, i)
        assert cross_ratio(a, b, m, i) == -1
        assert harmonic_value(a, b, m) == i

    assert projectivity(F(2), F(1, 2)) == F(2, 3)
    assert F(1, 2) / (2 - F(1, 2)) == F(1, 3)
    assert harmonic_value(a, b, F(1, 4)) == F(-1, 2)
    assert cross_ratio(a, b, F(1, 3), F(2, 3)) == F(1, 4)
    assert cross_ratio(a, b, F(1, 2), F(4, 5)) == F(1, 4)

    A, B, L = point(0, 0), point(1, 0), point(0, 1)
    constructions = 0
    incidence_checks = 0
    for i in [F(-3), F(-1), F(1, 4), F(1, 3), F(1, 2), F(2), F(3), F(5)]:
        for t in [F(-2), F(-1), F(1, 2), F(2), F(3), F(4)]:
            if t in (0, 1, i, 2 - 1 / i):
                continue
            I, T = point(i, 0), point(0, t)
            N, P, M = harmonic_construction(A, B, I, L, T)
            affine(N)
            affine(P)
            expected = harmonic_value(a, b, i)
            if expected is None:
                assert M[2] == 0
            else:
                assert affine(M) == (expected, F(0))
            constructions += 1
            for d in [F(-2), F(-1, 2), F(1, 5), F(1, 2), F(2, 3), F(2), F(3)]:
                if d in (a, b, i):
                    continue
                # The finite incidence test remains total when M is ideal.
                geometric = collinear(L, P, point(d, 0))
                semantic = cross_ratio(a, b, i, d) == -1
                assert geometric == semantic
                incidence_checks += 1

    N, P, M = harmonic_construction(A, B, point(2, 0), L, point(0, 3))
    assert affine(N) == (F(4), F(-3))
    assert affine(P) == (F(4, 3), F(-1))
    assert affine(M) == (F(2, 3), F(0))

    return {
        "projectivities": len(ks),
        "cross_ratio_invariance_checks": invariance_checks,
        "harmonic_constructions": constructions,
        "finite_harmonic_incidence_tests": incidence_checks,
        "screen_midpoint_native_value": "1/3",
        "correct_displayed_midpoint": "2/3",
    }


def interval_atoms(weights):
    left = F(0)
    result = []
    for weight in weights:
        result.append((left, left + weight))
        left += weight
    return result


def region_intervals(mask, intervals):
    return [interval for i, interval in enumerate(intervals) if mask & (1 << i)]


def length(intervals):
    return sum((right - left for left, right in intervals), F(0))


def intersection_length(left_intervals, right_intervals):
    return sum(
        (max(F(0), min(b, d) - max(a, c))
         for a, b in left_intervals for c, d in right_intervals),
        F(0),
    )


def atomic_measure(mask, weights):
    return sum((w for i, w in enumerate(weights) if mask & (1 << i)), F(0))


def check_boolean():
    weights = [F(1, 6), F(1, 3), F(1, 2)]
    intervals = interval_atoms(weights)
    top = 7
    pair_checks = 0
    ratio_checks = 0
    for a in range(8):
        ra = region_intervals(a, intervals)
        assert length(ra) == atomic_measure(a, weights)
        for b in range(8):
            rb = region_intervals(b, intervals)
            ma, mb = atomic_measure(a, weights), atomic_measure(b, weights)
            assert intersection_length(ra, rb) == atomic_measure(a & b, weights)
            assert atomic_measure(a | b, weights) + atomic_measure(a & b, weights) == ma + mb
            assert atomic_measure(a & (top ^ b), weights) == ma - atomic_measure(a & b, weights)
            geometric_inclusion = length(ra) == intersection_length(ra, rb)
            assert geometric_inclusion == ((a & b) == a)
            pair_checks += 1
            if mb:
                assert length(ra) / length(rb) == ma / mb
                ratio_checks += 1

    # Order-only picture: root includes positive unused area.
    order_a = [(F(0), F(1))]
    order_b = [(F(2), F(3))]
    order_top = [(F(0), F(4))]
    assert length(order_a) + length(order_b) != length(order_top)
    assert length(order_a) / length(order_top) == F(1, 4)

    # Full Boolean picture after x -> x^2: still additive, wrong weights.
    before = [(F(0), F(1, 2)), (F(1, 2), F(1))]
    after = [(a * a, b * b) for a, b in before]
    assert length(before) == length(after) == 1
    assert length([before[0]]) == F(1, 2)
    assert length([after[0]]) == F(1, 4)
    assert length([after[0]]) + length([after[1]]) == 1

    # Distinct null atoms remain distinct exact point sets.
    null_weights = [F(0), F(1), F(0)]
    points = {0: ("point", F(2), F(2)), 2: ("point", F(3), F(2))}
    exact_atom_sets = [
        frozenset((points[0],)),
        frozenset((("rectangle", F(0), F(1), F(0), F(1)),)),
        frozenset((points[2],)),
    ]
    def denotation(mask):
        return frozenset().union(
            *(exact_atom_sets[i] for i in range(3) if mask & (1 << i))
        )

    all_denotations = [denotation(mask) for mask in range(8)]
    assert len(set(all_denotations)) == 8
    for a in range(8):
        for b in range(8):
            assert denotation(a | b) == denotation(a) | denotation(b)
            assert denotation(a & b) == denotation(a) & denotation(b)
            assert (denotation(a) <= denotation(b)) == ((a & b) == a)
            assert atomic_measure(a | b, null_weights) + atomic_measure(a & b, null_weights) == (
                atomic_measure(a, null_weights) + atomic_measure(b, null_weights)
            )

    first, second = (F(1, 4), F(3, 4)), (F(3, 4), F(1, 4))
    assert sum(first) == sum(second) == 1
    assert first[0] / first[1] == F(1, 3)
    assert second[0] / second[1] == 3

    return {
        "boolean_elements": 8,
        "ordered_pair_checks": pair_checks,
        "positive_denominator_ratio_checks": ratio_checks,
        "distinct_denotations_with_two_null_atoms": len(set(all_denotations)),
        "separate_nonadditive_and_wrong_weight_failures": "verified",
        "equal_total_incompatible_ratios": ["1/3", "3"],
    }


def rref(rows, columns):
    a = [[F(v) for v in row] for row in rows]
    assert all(len(row) == columns for row in a)
    pivots = []
    pivot_row = 0
    for column in range(columns):
        found = next((r for r in range(pivot_row, len(a)) if a[r][column]), None)
        if found is None:
            continue
        a[pivot_row], a[found] = a[found], a[pivot_row]
        divisor = a[pivot_row][column]
        a[pivot_row] = [value / divisor for value in a[pivot_row]]
        for row in range(len(a)):
            if row != pivot_row and a[row][column]:
                multiplier = a[row][column]
                a[row] = [
                    value - multiplier * pivot
                    for value, pivot in zip(a[row], a[pivot_row])
                ]
        pivots.append(column)
        pivot_row += 1
        if pivot_row == len(a):
            break
    return a, pivots


def nullspace(rows, columns):
    reduced, pivots = rref(rows, columns)
    vectors = []
    for free in range(columns):
        if free in pivots:
            continue
        v = [F(0)] * columns
        v[free] = F(1)
        for row, pivot in enumerate(pivots):
            v[pivot] = -reduced[row][free]
        vectors.append(tuple(v))
    return vectors


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


def ratio_identified(matrix, alpha, beta, positive_feasible_point):
    w = tuple(map(F, positive_feasible_point))
    assert all(value > 0 for value in w)
    denominator = dot(beta, w)
    assert denominator > 0
    ratio = dot(alpha, w) / denominator
    challenge = [F(a) - ratio * F(b) for a, b in zip(alpha, beta)]
    return all(dot(challenge, v) == 0 for v in nullspace(matrix, len(w)))


def check_identifiability():
    matrix = [(1, 1, 1), (1, 1, 0)]
    w0 = (F(1, 6), F(1, 3), F(1, 2))
    assert len(nullspace(matrix, 3)) == 1
    assert ratio_identified(matrix, (1, 1, 0), (1, 1, 1), w0)
    assert not ratio_identified(matrix, (1, 0, 0), (0, 1, 0), w0)
    feasible = [
        (F(a, 12), F(6 - a, 12), F(1, 2))
        for a in range(1, 6)
    ]
    aggregate_ratios = set()
    atom_ratios = set()
    for w in feasible:
        assert [dot(row, w) for row in matrix] == [F(1), F(1, 2)]
        aggregate_ratios.add((w[0] + w[1]) / sum(w))
        atom_ratios.add(w[0] / w[1])
    assert aggregate_ratios == {F(1, 2)}
    assert len(atom_ratios) == 5

    augmented = matrix + [(1, 0, 0)]
    assert nullspace(augmented, 3) == []
    for i in range(3):
        alpha = tuple(int(j == i) for j in range(3))
        assert ratio_identified(augmented, alpha, (1, 1, 1), w0)
    return {
        "initial_kernel_dimension": 1,
        "aggregate_ratio": "1/2",
        "feasible_weight_samples": len(feasible),
        "different_atom_ratios": len(atom_ratios),
        "kernel_dimension_after_permitted_atom_measurement": 0,
    }


def check_containment_area():
    size = 4
    def le(p, q):
        return p == q or p == 0 or q == 3

    def is_upset(mask):
        return all(
            not (mask & (1 << p)) or not le(p, q) or bool(mask & (1 << q))
            for p in range(size) for q in range(size)
        )

    upsets = [mask for mask in range(1, 1 << size) if is_upset(mask)]
    assert upsets == [8, 10, 12, 14, 15]
    weights = [F(i + 1, 15) for i in range(len(upsets))]
    cells = interval_atoms(weights)
    regions = [
        [cells[i] for i, mask in enumerate(upsets) if mask & (1 << p)]
        for p in range(size)
    ]
    noninclusions = 0
    for p in range(size):
        expected_area = sum(
            (weights[i] for i, mask in enumerate(upsets) if mask & (1 << p)),
            F(0),
        )
        assert length(regions[p]) == expected_area
        for q in range(size):
            difference_area = length(regions[p]) - intersection_length(regions[p], regions[q])
            lp_difference = sum(
                (weights[i] for i, mask in enumerate(upsets)
                 if mask & (1 << p) and not mask & (1 << q)),
                F(0),
            )
            assert difference_area == lp_difference
            assert (difference_area == 0) == le(p, q)
            if not le(p, q):
                assert difference_area > 0
                noninclusions += 1

    # At zero area, up-set point placement preserves exact identity and order.
    tags = [frozenset(p for p in range(size) if le(p, r)) for r in range(size)]
    assert len(set(tags)) == size
    for p in range(size):
        for q in range(size):
            assert (tags[p] <= tags[q]) == le(p, q)

    # Monotone assigned areas plus these tags give the zero-area-witness variant.
    assigned_areas = [F(0), F(1), F(1), F(1)]
    for p in range(size):
        for q in range(size):
            if le(p, q):
                assert assigned_areas[p] <= assigned_areas[q]
            rectangle_subset = assigned_areas[p] <= assigned_areas[q]
            assert (rectangle_subset and tags[p] <= tags[q]) == le(p, q)

    return {
        "native_poset_elements": size,
        "nonempty_upsets": len(upsets),
        "positive_area_noninclusion_checks": noninclusions,
        "zero_area_point_identity_and_order": "verified",
    }



def validate_poset(order):
    n = len(order)
    if any(len(row) != n for row in order):
        raise ValueError("An order table must be square.")
    if any(not order[p][p] for p in range(n)):
        raise ValueError("The order must be reflexive.")
    if any(order[p][q] and order[q][p] for p in range(n) for q in range(n) if p != q):
        raise ValueError("The order must be antisymmetric.")
    if any(
        order[p][q] and order[q][r] and not order[p][r]
        for p in range(n) for q in range(n) for r in range(n)
    ):
        raise ValueError("The order must be transitive.")


def direct_area_realization(order, areas):
    """Exact rectangles or a necessary-condition obstruction, for rational areas.

    Returns a dictionary. On success regions[p] is a tuple of disjoint
    rectangles (left, right, bottom, top). Every native non-inclusion has
    positive area. On failure the returned indices certify a violated
    necessary condition from equation (16).
    """
    validate_poset(order)
    n = len(order)
    sizes = tuple(map(F, areas))
    if len(sizes) != n or any(size < 0 for size in sizes):
        raise ValueError("Supply one nonnegative rational area per native element.")
    for p in range(n):
        for q in range(n):
            if p != q and order[p][q] and not sizes[p] < sizes[q]:
                return {"status": "impossible", "reason": "strict_inclusion_area", "pair": (p, q)}
            if sizes[p] == 0 and not order[p][q]:
                return {"status": "impossible", "reason": "zero_nonleast_area", "pair": (p, q)}
    positive = [x for x in range(n) if sizes[x] > 0]
    memberships = [
        frozenset(x for x in positive if order[x][p])
        for p in range(n)
    ]
    counts = [len(values) for values in memberships]
    bounds = [F(1)]
    bounds += [sizes[p] / counts[p] for p in range(n) if counts[p]]
    bounds += [
        (sizes[q] - sizes[p]) / (counts[q] - counts[p])
        for p in range(n) for q in range(n) if p != q and order[p][q]
    ]
    assert all(bound > 0 for bound in bounds)
    epsilon = min(bounds) / 2
    residual = [sizes[p] - epsilon * counts[p] for p in range(n)]
    tagged_rectangles = {
        x: (2 * j * epsilon, (2 * j + 1) * epsilon, F(2), F(3))
        for j, x in enumerate(positive)
    }
    regions = []
    for p in range(n):
        native_region = []
        if residual[p] > 0:
            native_region.append((F(0), residual[p], F(0), F(1)))
        native_region += [tagged_rectangles[x] for x in sorted(memberships[p])]
        regions.append(tuple(native_region))
    return {
        "status": "realized",
        "epsilon": epsilon,
        "regions": tuple(regions),
        "residual": tuple(residual),
    }


def rectangle_area(rectangle):
    left, right, bottom, top = rectangle
    return (right - left) * (top - bottom)


def region_area(region):
    return sum((rectangle_area(rectangle) for rectangle in region), F(0))


def rectangle_intersection_area(a, b):
    return (
        max(F(0), min(a[1], b[1]) - max(a[0], b[0]))
        * max(F(0), min(a[3], b[3]) - max(a[2], b[2]))
    )


def region_intersection_area(a, b):
    return sum((rectangle_intersection_area(x, y) for x in a for y in b), F(0))


def all_labeled_posets(size):
    pairs = [(p, q) for p in range(size) for q in range(size) if p != q]
    indices = {pair: index for index, pair in enumerate(pairs)}
    for mask in range(1 << len(pairs)):
        order = tuple(
            tuple(p == q or bool(mask & (1 << indices[p, q])) for q in range(size))
            for p in range(size)
        )
        if any(
            order[p][q] and order[q][p]
            for p in range(size) for q in range(p + 1, size)
        ):
            continue
        if any(
            order[p][q] and order[q][r] and not order[p][r]
            for p in range(size) for q in range(size) for r in range(size)
        ):
            continue
        yield order


def check_direct_area_realizations():
    tested = 0
    realized = 0
    poset_counts = {}
    for size in range(1, 5):
        orders = list(all_labeled_posets(size))
        poset_counts[str(size)] = len(orders)
        for order in orders:
            for sizes in product(range(4), repeat=size):
                outcome = direct_area_realization(order, sizes)
                tested += 1
                if outcome["status"] == "impossible":
                    p, q = outcome["pair"]
                    if outcome["reason"] == "strict_inclusion_area":
                        assert p != q and order[p][q] and sizes[p] >= sizes[q]
                    else:
                        assert sizes[p] == 0 and not order[p][q]
                    continue
                regions = outcome["regions"]
                for p in range(size):
                    assert region_area(regions[p]) == sizes[p]
                    for q in range(size):
                        difference = region_area(regions[p]) - region_intersection_area(
                            regions[p], regions[q]
                        )
                        assert (difference == 0) == order[p][q]
                        if not order[p][q]:
                            assert difference > 0
                realized += 1
    return {
        "all_labeled_posets_by_size": poset_counts,
        "area_assignments_examined": tested,
        "successful_exact_constructions": realized,
        "necessary_condition_obstructions": tested - realized,
        "area_alphabet": [0, 1, 2, 3],
    }


def make_figure(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    blue = "#345b8c"
    green = "#17704b"
    red = "#aa3c39"
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.3))
    fig.patch.set_facecolor("white")

    ax = axes[0, 0]
    ax.set_title("Projective redraw: midpoint drawn at 2/3", loc="left", fontweight="bold")
    ax.plot([-0.05, 2.08], [0, 0], color="#52565c", linewidth=1.5)
    for x, label, color, above in [
        (0, "A = 0", blue, False),
        (1, "B = 1", blue, False),
        (2, "Native infinity I = 2", blue, True),
        (2 / 3, "M = 2/3", green, True),
        (1 / 2, "Screen half = 1/2\n(native value 1/3)", red, False),
    ]:
        ax.scatter([x], [0], color=color, s=58, zorder=3)
        offset = (0, 21) if above else (0, -22)
        if x == 0:
            offset = (5, -22)
        ax.annotate(label, (x, 0), xytext=offset, textcoords="offset points",
                    ha="center", va="bottom" if above else "top", color=color, fontsize=10)
    ax.text(0, 0.52, r"$f(x)=2x/(x+1),\quad f(1/2)=2/3$", fontsize=12)
    ax.text(0, -0.6, r"Retain $I$ or an equivalent affine-layout guarantee.",
            fontsize=10, color="#414141")
    ax.set_xlim(-0.13, 2.4)
    ax.set_ylim(-0.8, 0.9)
    ax.axis("off")

    ax = axes[0, 1]
    ax.set_title("Straightedge construction from A, B, I", loc="left", fontweight="bold")
    coords = {
        "A": (0, 0), "B": (1, 0), "I": (2, 0),
        "L": (0, 1), "T": (0, 3), "N": (4, -3),
        "P": (4 / 3, -1), "M": (2 / 3, 0),
    }
    for names in [("A", "T"), ("L", "N"), ("T", "N"),
                  ("A", "N"), ("B", "T"), ("L", "P")]:
        start, end = (coords[name] for name in names)
        ax.plot([start[0], end[0]], [start[1], end[1]], color="#8b98a5", linewidth=1)
    ax.plot([-0.15, 2.4], [0, 0], color=blue, linewidth=1.4)
    offsets = {
        "A": (-18, -17), "B": (7, -17), "I": (7, 8),
        "L": (-20, 0), "T": (-18, 8), "N": (7, -4),
        "P": (7, -8), "M": (-9, 12),
    }
    for name, xy in coords.items():
        color = green if name == "M" else blue
        ax.scatter(*xy, s=28, color=color, zorder=3)
        ax.annotate(name, xy, xytext=offsets[name], textcoords="offset points",
                    color=color, fontsize=10)
    ax.text(2.15, 1.7, "N = IT ∩ LB\nP = AN ∩ BT\nM = LP ∩ AB",
            fontsize=10, linespacing=1.6)
    ax.set_xlim(-0.65, 4.8)
    ax.set_ylim(-3.65, 3.5)
    ax.set_aspect("equal")
    ax.axis("off")

    for ax, boundary, title, subtitle in [
        (axes[1, 0], 0.5, "Boolean fidelity + correct native weights",
         "Native weights (1/2, 1/2): area readback is correct."),
        (axes[1, 1], 0.25, "Same Boolean relations and total area",
         "After (x, y) → (x², y): left area is 1/4."),
    ]:
        ax.set_title(title, loc="left", fontweight="bold")
        ax.add_patch(Rectangle((0, 0), boundary, 1, facecolor="#d5e6f7",
                               edgecolor=blue, linewidth=1.5))
        ax.add_patch(Rectangle((boundary, 0), 1-boundary, 1, facecolor="#e7ddf2",
                               edgecolor="#705585", linewidth=1.5))
        ax.text(boundary/2, 0.53, "a", ha="center", fontsize=18, color=blue)
        ax.text((1+boundary)/2, 0.53, "b", ha="center", fontsize=18, color="#705585")
        value_left = "1/2" if boundary == 0.5 else "1/4"
        value_right = "1/2" if boundary == 0.5 else "3/4"
        ax.text(boundary/2, 0.32, value_left, ha="center", fontsize=12)
        ax.text((1+boundary)/2, 0.32, value_right, ha="center", fontsize=12)
        ax.text(0.5, 1.08, "Total area = 1", ha="center", fontsize=11)
        ax.text(0, -0.18, subtitle, fontsize=10)
        ax.set_xlim(-0.02, 1.05)
        ax.set_ylim(-0.3, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")

    fig.suptitle("Q174 · Native meaning requires more than structural fidelity",
                 x=0.05, y=0.985, ha="left", fontsize=17, fontweight="bold")
    fig.text(0.05, 0.015,
             "Exact values are proved and checked symbolically; the rendered pixels are illustrative.",
             fontsize=9, color="#505050")
    fig.subplots_adjust(left=0.05, right=0.97, top=0.90, bottom=0.08,
                        hspace=0.38, wspace=0.28)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=170, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", type=Path, help="optional illustration output path")
    args = parser.parse_args()
    result = {
        "status": "all exact checks passed",
        "reference_selection": check_references(),
        "projective_geometry": check_projective(),
        "boolean_measure": check_boolean(),
        "native_weight_identifiability": check_identifiability(),
        "containment_area_realization": check_containment_area(),
        "direct_containment_area_constructions": check_direct_area_realizations(),
    }
    if args.figure is not None:
        make_figure(args.figure)
        result["figure_created"] = args.figure.name
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

