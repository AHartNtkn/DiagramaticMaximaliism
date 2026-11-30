#!/usr/bin/env python3
"""Exact finite checks for Q56-resolution.md. Python 3, standard library only."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
import json


COUNTS = Counter()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def compose(u, v):
    """Return v after u."""
    return tuple(v[u[i]] for i in range(len(u)))


def wire_product(u, v):
    n = len(u)
    edges = {(0, i): (1, u[i]) for i in range(n)}
    edges.update({(1, i): (2, v[i]) for i in range(n)})
    endpoints = []
    for i in range(n):
        vertex = (0, i)
        seen = set()
        while vertex in edges:
            require(vertex not in seen, "A glued matching acquired a cycle")
            seen.add(vertex)
            vertex = edges[vertex]
        require(vertex[0] == 2, "A matching path missed its output")
        endpoints.append(vertex[1])
    return tuple(endpoints)


def check_wires_and_arrays():
    for n in range(5):
        ps = list(permutations(range(n)))
        identity = tuple(range(n))
        for u, v in product(ps, repeat=2):
            require(wire_product(u, v) == compose(u, v), "Wire binding failed")
            require(sorted(wire_product(u, v)) == list(range(n)), "Not bijective")
            COUNTS["permutation_pairs"] += 1
        for u in ps:
            inverse = tuple(u.index(i) for i in range(n))
            require(wire_product(u, inverse) == identity, "Right inverse failed")
            require(wire_product(inverse, u) == identity, "Left inverse failed")
            require(wire_product(identity, u) == u, "Left unit failed")
            require(wire_product(u, identity) == u, "Right unit failed")
        if n <= 3:
            for u, v, w in product(ps, repeat=3):
                require(wire_product(wire_product(u, v), w)
                        == wire_product(u, wire_product(v, w)), "Associativity")
                COUNTS["permutation_triples"] += 1
    for n in range(1, 4):
        arrays = list(product(range(n), repeat=n))
        identity = tuple(range(n))
        for u in arrays:
            require(compose(u, identity) == u == compose(identity, u), "Array unit")
        for u, v, w in product(arrays, repeat=3):
            require(compose(compose(u, v), w) == compose(u, compose(v, w)),
                    "Native substitution was not associative")
            COUNTS["array_triples"] += 1
    require(len(set((0, 0))) < 2, "Raw duplicate-word counterexample disappeared")


def partitions(n):
    if n == 0:
        yield ()
        return

    def extend(prefix):
        if len(prefix) == n:
            yield tuple(prefix)
            return
        for block in range(max(prefix) + 2):
            yield from extend(prefix + [block])

    yield from extend([0])


def transition_count(edges, a, b):
    incoming, outgoing = Counter(), Counter()
    for source, target, color in edges:
        incoming[target, color] += 1
        outgoing[source, color] += 1
    vertices = {s for s, _, _ in edges} | {t for _, t, _ in edges}
    return sum(incoming[v, a] * outgoing[v, b] for v in vertices)


def contractions(edges):
    vertices = {s for s, _, _ in edges} | {t for _, t, _ in edges}
    for vertex in vertices:
        incoming = [i for i, (_, t, _) in enumerate(edges) if t == vertex]
        outgoing = [i for i, (s, _, _) in enumerate(edges) if s == vertex]
        if len(incoming) != 1 or len(outgoing) != 1:
            continue
        i, j = incoming[0], outgoing[0]
        if i == j or edges[i][2] != edges[j][2]:
            continue
        merged = (edges[i][0], edges[j][1], edges[i][2])
        yield tuple(sorted([e for k, e in enumerate(edges) if k not in (i, j)]
                           + [merged]))


def check_q01_path_invariant():
    original = ((0, 1, 1), (1, 2, 2), (3, 4, 1), (4, 5, 2))
    require(transition_count(original, 1, 2) == 2, "Bad original transition count")
    for partition in partitions(6):
        quotient = tuple(sorted((partition[s], partition[t], c)
                                for s, t, c in original))
        value = transition_count(quotient, 1, 2)
        require(value >= 2, "Vertex quotient lowered transition count")
        renamed = tuple((s, t, {1: 7, 2: 4}[c]) for s, t, c in quotient)
        require(transition_count(renamed, 7, 4) == value, "Color renaming changed count")
        pending, seen = [quotient], set()
        while pending:
            edges = pending.pop()
            if edges in seen:
                continue
            seen.add(edges)
            require(transition_count(edges, 1, 2) == value,
                    "Allowed contraction changed transition count")
            pending.extend(contractions(edges))
        COUNTS["gluing_vertex_partitions"] += 1
        COUNTS["partition_contraction_states"] += len(seen)
    require(transition_count(((0, 1, 1), (1, 2, 2)), 1, 2) == 1,
            "Target serialized identity count is wrong")
    samples = (
        ((0, 1, 1), (1, 2, 1), (2, 3, 2)),
        ((0, 1, 1), (1, 2, 2), (2, 3, 2)),
        ((0, 1, 1), (1, 0, 1)),
        ((0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 2)),
    )
    for sample in samples:
        pending, seen = [tuple(sorted(sample))], set()
        while pending:
            edges = pending.pop()
            if edges in seen:
                continue
            seen.add(edges)
            for reduced in contractions(edges):
                require(all(transition_count(edges, a, b) == transition_count(reduced, a, b)
                            for a, b in ((1, 2), (2, 1))), "Colored contraction invariant")
                COUNTS["nontrivial_contraction_steps"] += 1
                pending.append(reduced)
    require(list(contractions(((0, 0, 1),))) == [], "A lone loop was deleted")


@lru_cache(maxsize=None)
def reduced_word_results(word):
    next_words = [word[:i] + word[i + 2:] for i in range(len(word) - 1)
                  if word[i] == -word[i + 1]]
    if not next_words:
        return frozenset((word,))
    return frozenset(result for following in next_words
                     for result in reduced_word_results(following))


def stack_reduce(word):
    stack = []
    for letter in word:
        if stack and stack[-1] == -letter:
            stack.pop()
        else:
            stack.append(letter)
    return tuple(stack)


def check_local_word_tier():
    require((1, -1) != (), "Local-tier literal inequality disappeared")
    for size in range(6):
        for word in product((-2, -1, 1, 2), repeat=size):
            require(reduced_word_results(word) == frozenset((stack_reduce(word),)),
                    "Local cancellations have incompatible normal forms")
            inverse = tuple(-letter for letter in reversed(word))
            require(stack_reduce(word + inverse) == (), "Right free-group inverse")
            require(stack_reduce(inverse + word) == (), "Left free-group inverse")
            COUNTS["signed_words_all_reduction_orders"] += 1


def category(arrows, sources, targets, identities, multiplication):
    return arrows, sources, targets, identities, multiplication


def discrete(n):
    arrows = tuple(range(n))
    return category(arrows, dict(enumerate(arrows)), dict(enumerate(arrows)),
                    dict(enumerate(arrows)), {(i, i): i for i in arrows})


def monoid(n, multiplication):
    arrows = tuple(range(n))
    return category(arrows, dict.fromkeys(arrows, 0), dict.fromkeys(arrows, 0),
                    {0: 0}, {(f, g): multiplication(f, g) for f in arrows for g in arrows})


def check_categories():
    walking = category((0, 1, 2), {0: 0, 1: 1, 2: 0}, {0: 0, 1: 1, 2: 1},
                       {0: 0, 1: 1}, {(0, 0): 0, (1, 1): 1, (0, 2): 2, (2, 1): 2})
    c4 = monoid(4, lambda f, g: (f + g) % 4)
    v4 = monoid(4, lambda f, g: f ^ g)
    examples = [discrete(0), discrete(1), discrete(2), walking, c4, v4,
                monoid(2, lambda f, g: max(f, g))]
    for arrows, source, target, identities, mult in examples:
        expected_pairs = {(f, g) for f in arrows for g in arrows if target[f] == source[g]}
        require(set(mult) == expected_pairs, "Category table has wrong typed domain")
        for f in arrows:
            require(mult[identities[source[f]], f] == f, "Category left unit")
            require(mult[f, identities[target[f]]] == f, "Category right unit")
        for f, g, h in product(arrows, repeat=3):
            if (f, g) in mult and (g, h) in mult:
                require(mult[mult[f, g], h] == mult[f, mult[g, h]], "Category associativity")
        native = all(f == g == h for (f, g), h in mult.items())
        is_discrete = set(arrows) == set(identities.values())
        require(native == is_discrete, "Q01 discrete classification failed")
        COUNTS["finite_category_examples"] += 1
    for (f, g), h in walking[4].items():
        reduced = g if f in walking[3].values() else f
        require(reduced == h, "Walking-arrow identity deletion failed")
    require(c4[:4] == v4[:4], "C4 and V4 native reducts differ")
    require(c4[4][1, 1] == 2 and v4[4][1, 1] == 0, "Wrong indistinguishable product")
    swap = {0: 0, 1: 1, 2: 3, 3: 2}
    require(swap[c4[4][1, 1]] != c4[4][swap[1], swap[1]], "C4 automorphism witness failed")


def is_poset(relation, n):
    return (all((i, i) in relation for i in range(n))
            and all(i == j or (j, i) not in relation for i, j in relation)
            and all((i, k) in relation for i, j in relation
                    for jj, k in relation if j == jj))


def reachability(edges, n):
    result = set(edges) | {(i, i) for i in range(n)}
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if (i, k) in result and (k, j) in result:
                    result.add((i, j))
    return result


def check_orders():
    for n in range(4):
        pairs = list(product(range(n), repeat=2))
        for mask in range(1 << len(pairs)):
            relation = {pair for k, pair in enumerate(pairs) if (mask >> k) & 1}
            COUNTS["binary_relations"] += 1
            if is_poset(relation, n):
                covers = {(i, j) for i, j in relation if i != j and not any(
                    k not in (i, j) and (i, k) in relation and (k, j) in relation
                    for k in range(n))}
                require(reachability(covers, n) == relation, "Hasse reconstruction")
                COUNTS["finite_posets"] += 1
            if not any(i != j and (i, j) in reachability(relation, n)
                       and (j, i) in reachability(relation, n) for i in range(n) for j in range(n)):
                require(is_poset(reachability(relation, n), n), "Reachability axioms")
    require(reachability({(0, 1), (1, 2)}, 3)
            == reachability({(0, 1), (1, 2), (0, 2)}, 3), "Redundant edge changes order")
    m = 3
    points = [tuple(int(i == j) for j in range(m)) for i in range(m)]
    points += [tuple(1 - int(i == j) for j in range(m)) for i in range(m)]
    require(len(set(points)) == 2 * m, "S3 coordinate map not injective")
    relation = {(i, j) for i in range(2 * m) for j in range(2 * m)
                if all(a <= b for a, b in zip(points[i], points[j]))}
    expected = {(i, i) for i in range(2 * m)} | {
        (i, m + j) for i in range(m) for j in range(m) if i != j}
    require(relation == expected, "S3 embedding has extra comparisons")
    for order in permutations(range(2 * m)):
        rank = {element: index for index, element in enumerate(order)}
        if all(rank[i] <= rank[j] for i, j in relation):
            reversed_pairs = sum(rank[m + i] < rank[i] for i in range(m))
            require(reversed_pairs <= 1, "One extension reverses two standard pairs")
            COUNTS["standard_poset_linear_extensions"] += 1


def subsets(values, nonempty=False):
    values = tuple(values)
    for size in range(1 if nonempty else 0, len(values) + 1):
        yield from combinations(values, size)


def check_boolean_faces():
    for m in range(4):
        universe = tuple(range(1 << m))
        full = (1 << m) - 1
        for rows in subsets(universe, nonempty=True):
            signatures = set()
            for support in subsets(rows, nonempty=True):
                point = [sum(F((row >> q) & 1, len(support)) for row in support)
                         for q in range(m)]
                signature = sum(1 << q for q in range(m) if point[q] == 1)
                meet = full
                for row in support:
                    meet &= row
                require(signature == meet, "Convex face signature is not support meet")
                for antecedent in universe:
                    require((signature & antecedent == antecedent)
                            == all(row & antecedent == antecedent for row in support),
                            "Exposed-face conjunction introduced a false support")
                signatures.add(signature)
                COUNTS["boolean_positive_supports"] += 1
            implications, denials = [], []
            for antecedent in universe:
                extent = [row for row in rows if row & antecedent == antecedent]
                if not extent:
                    denials.append(antecedent)
                for q in range(m):
                    if all(row & (1 << q) for row in extent):
                        implications.append((antecedent, q))
                    geometric = all(not (sig & antecedent == antecedent)
                                    or sig & (1 << q) for sig in signatures)
                    require(bool(geometric) == all(row & (1 << q) for row in extent),
                            "Face inclusion disagrees with source implication")
            horn_models = {t for t in universe
                           if all(not (t & a == a) for a in denials)
                           and all(not (t & a == a) or t & (1 << q)
                                   for a, q in implications)}
            require(signatures == horn_models, "Horn model characterization failed")
            COUNTS["boolean_row_sets"] += 1
    require((1 & 2) == 0 and 0 not in {1, 2}, "New midpoint signature witness")
    for u, v in product(range(8), repeat=2):
        support_u = {x for x in range(3) if u & (1 << x)}
        support_v = {x for x in range(3) if v & (1 << x)}
        require({x for x in range(3) if (u & v) & (1 << x)} == support_u & support_v,
                "Primitive-column conjunction is not set intersection")
        COUNTS["primitive_column_pairs"] += 1
    a, b, stored_conjunction = 1, 1, 0
    require(stored_conjunction != (a & b), "Independent compound violation lost")
    a, b, stored_conjunction = 0, 1, 1
    require(stored_conjunction > a, "Independent weakening violation lost")


def matrix_rank(matrix):
    if not matrix:
        return 0
    rows = [[F(x) for x in row] for row in matrix]
    pivot_row = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(pivot_row, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        factor = rows[pivot_row][column]
        rows[pivot_row] = [x / factor for x in rows[pivot_row]]
        for i in range(len(rows)):
            if i != pivot_row:
                factor = rows[i][column]
                rows[i] = [x - factor * y for x, y in zip(rows[i], rows[pivot_row])]
        pivot_row += 1
        if pivot_row == len(rows):
            break
    return pivot_row


def check_face_dimensions():
    require(matrix_rank([[1]]) - 1 == 0, "Zero-column boundary case")
    for n in range(1, 8):
        complement_slacks = [[1] + [int(i == j) for j in range(n)] for i in range(n)]
        require(matrix_rank(complement_slacks) - 1 == n - 1, "Complement dimension")
        singleton_slacks = [[1] + [(i - j) ** 2 for j in range(n)] for i in range(n)]
        require(matrix_rank(singleton_slacks) - 1 == min(2, n - 1), "Singleton dimension")
        COUNTS["paired_face_dimension_examples"] += 1


def mean(points, weights):
    return tuple(sum(weight * point[j] for point, weight in zip(points, weights))
                 for j in range(len(points[0])))


def check_mixtures():
    orbit = ((3, 1), (-1, 3), (-3, -1), (1, -3))
    left, right = (F(1, 2), 0, F(1, 2), 0), (0, F(1, 2), 0, F(1, 2))
    require(left != right and mean(orbit, left) == mean(orbit, right) == (0, 0),
            "Distinct distribution witnesses were not preserved")
    witnesses = (left, right, (F(1, 3), F(1, 3), F(1, 3), 0), (1, 0, 0, 0))
    for alpha, beta in product(witnesses, repeat=2):
        for numerator in range(5):
            t = F(numerator, 4)
            flattened = tuple((1 - t) * a + t * b for a, b in zip(alpha, beta))
            require(all(w >= 0 for w in flattened) and sum(flattened) == 1,
                    "Mixture coefficients left simplex")
            require(mean(orbit, flattened)
                    == mean((mean(orbit, alpha), mean(orbit, beta)), (1 - t, t)),
                    "Mixture flattening failed")
            COUNTS["rational_mixture_identities"] += 1
    require(2 * 1 - 0 == 2 and not (0 <= 2 <= 1), "Signed-affine counterexample")


def poly_add(*polynomials):
    result = Counter()
    for polynomial in polynomials:
        for exponent, coefficient in polynomial.items():
            result[exponent] += coefficient
    return {e: F(c) for e, c in result.items() if c}


def poly_scale(polynomial, scalar):
    return {e: scalar * c for e, c in polynomial.items() if scalar * c}


def poly_mul(left, right):
    result = Counter()
    for a, ca in left.items():
        for b, cb in right.items():
            result[tuple(x + y for x, y in zip(a, b))] += ca * cb
    return {e: F(c) for e, c in result.items() if c}


def poly_diff(polynomial, coordinate):
    result = {}
    for exponent, coefficient in polynomial.items():
        if exponent[coordinate]:
            reduced = list(exponent)
            reduced[coordinate] -= 1
            result[tuple(reduced)] = coefficient * exponent[coordinate]
    return result


def check_dynamics():
    q, p, c = ({(1, 0, 0): F(1)}, {(0, 1, 0): F(1)}, {(0, 0, 1): F(1)})
    energy = poly_scale(poly_add(poly_mul(q, q), poly_mul(p, p)), F(1, 2))
    hq, hp = poly_diff(energy, 0), poly_diff(energy, 1)
    lie_hamiltonian = poly_add(poly_mul(hq, hp), poly_scale(poly_mul(hp, hq), -1))
    require(lie_hamiltonian == {}, "Hamiltonian conservation polynomial")
    damped_p = poly_add(poly_scale(q, -1), poly_scale(poly_mul(c, p), -1))
    lie_damped = poly_add(poly_mul(hq, p), poly_mul(hp, damped_p))
    require(lie_damped == {(0, 2, 1): F(-1)}, "Damped derivative is not -c p^2")
    require(poly_diff(poly_mul(q, q), 0) == {(1, 0, 0): F(2)}, "Singular level derivative")
    require(0 ** 2 == 0 and 1 ** 2 != 0, "Singular level escape witness")
    require((0, 0) != (0, -1), "Stationary non-solution witness")
    require(F(1, 2) != F(4, 2), "Unconstrained time-series energy violation")
    COUNTS["exact_dynamical_checks"] = 6


def check_rails_and_coverage():
    for n in range(1, 5):
        for signs in product((-1, 0, 1), repeat=n):
            diagonal = [[F(signs[i] if i == j else 0) for j in range(n)] for i in range(n)]
            require(tuple((diagonal[i][i] > 0) - (diagonal[i][i] < 0) for i in range(n))
                    == signs, "Bare sign tuple not realized by its diagonal")
            COUNTS["bare_quadratic_sign_tuples"] += 1
    for basis in (((1, 0), (0, 1)), ((1, 1), (0, 1)), ((F(1, 2), -1), (1, F(2, 3)))):
        require(matrix_rank(basis) == 2, "Test basis is not invertible")
        diagonal = [sum(F(row[j]) ** 2 for row in basis) for j in range(2)]
        require(all(value > 0 for value in diagonal), "Identity source has nonpositive coefficient")
    require(F(1) != F(-1), "Tampered one-dimensional congruence passed")
    residuals = {}
    for premise, conclusion in product((0, 1), repeat=2):
        g, h = 1 - premise, 1 - conclusion
        residual = g - h
        require((residual < 0) == (premise == 1 and conclusion == 0), "Residual criterion")
        residuals[premise, conclusion] = residual
    require(residuals[1, 1] == 0 and {-1, 0, 1}.issubset(set(residuals.values())),
            "Residual sign realizability or fixed-source witness failed")
    configurations, legal = {"p", "q"}, {0}
    decode, encode = {"p": 0, "q": 0}, {0: "p"}
    require({decode[x] for x in configurations} == legal, "Exclusion example not legal")
    require(set(encode.values()) != configurations, "Exclusion incorrectly implies coverage")
    COUNTS["coverage_counterexamples"] = 1


def main():
    check_wires_and_arrays()
    check_q01_path_invariant()
    check_local_word_tier()
    check_categories()
    check_orders()
    check_boolean_faces()
    check_face_dimensions()
    check_mixtures()
    check_dynamics()
    check_rails_and_coverage()
    print(json.dumps({"status": "ok", "checks": dict(sorted(COUNTS.items()))}, indent=2))


if __name__ == "__main__":
    main()
