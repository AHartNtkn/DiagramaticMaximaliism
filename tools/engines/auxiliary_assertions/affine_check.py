"""Check native polynomial substitutions by exact interpolation."""
from __future__ import annotations

from fractions import Fraction as F
import itertools
import math


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def v(xs):
    return tuple(F(x) for x in xs)


def m(rows):
    return tuple(v(r) for r in rows)


def tr(a):
    return tuple(zip(*a)) if a else ()


def dp(a, b):
    check(len(a) == len(b), "dimension mismatch")
    return sum((x * y for x, y in zip(a, b)), F(0))


def apply(a, x):
    return tuple(dp(r, x) for r in a)


def mul(a, b):
    return tuple(tuple(dp(r, c) for c in tr(b)) for r in a)


def ident(n):
    return tuple(tuple(F(i == j) for j in range(n)) for i in range(n))


def reduce_rows(rows, width):
    a = [list(v(r)) for r in rows]
    check(all(len(r) == width for r in a), "bad matrix shape")
    pivots = []
    for column in range(width):
        k = len(pivots)
        pivot = next((i for i in range(k, len(a)) if a[i][column]), None)
        if pivot is None:
            continue
        a[k], a[pivot] = a[pivot], a[k]
        c = a[k][column]
        a[k] = [z / c for z in a[k]]
        for i in range(len(a)):
            if i != k:
                c = a[i][column]
                a[i] = [x - c * y for x, y in zip(a[i], a[k])]
        pivots.append(column)
    return tuple(tuple(r) for r in a), tuple(pivots)


def rank(rows, width):
    return len(reduce_rows(rows, width)[1])


def in_span(row, rows, width):
    return rank(tuple(rows) + (tuple(row),), width) == rank(rows, width)


def powers_for(n, d):
    return tuple(sorted((e for e in itertools.product(range(d + 1), repeat=n) if sum(e) <= d),
                        key=lambda e: (sum(e), tuple(-x for x in e))))


def phi(point, powers):
    return tuple(math.prod((x ** e for x, e in zip(point, p)), start=F(1)) for p in powers)


def decode_native(op, n):
    if "matrix" in op:
        return [m(op["matrix"])], [v(op.get("offset", [0] * n))], (F(1),)
    a = [m(mat) for mat in op["numerator"]]
    b = [v(x) for x in op.get("offset_numerator", [])]
    k = max(len(a), len(b))
    a += [((F(0),) * n,) * n] * (k - len(a))
    b += [(F(0),) * n] * (k - len(b))
    q = v(op["denominator"])
    check(q and q[0] > 0 and all(not c if j % 2 else c >= 0 for j, c in enumerate(q)),
          "unsupported or vanishing denominator")
    return a, b, q


def native(op, point, t=F(0)):
    a, b, q = decode_native(op, len(point))
    den = sum((c * t ** j for j, c in enumerate(q)), F(0))
    return tuple(sum(((dp(mat[i], point) + off[i]) * t ** j
                      for j, (mat, off) in enumerate(zip(a, b))), F(0)) / den
                 for i in range(len(point)))


def check_bound(source, certificate, equations, powers):
    goal = source.get("goal", {})
    if goal.get("kind") != "linear_upper":
        check("goal_certificate" not in certificate, "unsolicited goal certificate")
        return
    c = certificate["goal_certificate"]
    if c["kind"] == "no_supported_quadratic":
        check(c["proved"] is False, "unsupported bound claimed proved")
        return
    check(c["kind"] == "ellipsoid_support", "unknown goal certificate")
    n = len(source["variables"])
    direction, bound = v(goal["direction"]), F(goal["bound"])
    check(v(c["direction"]) == direction and F(c["bound"]) == bound, "goal binding changed")
    row = tuple(F(c["sign"]) * z for z in equations[c["equation_index"]])
    q, linear, constant = m(c["quadratic"]), v(c["linear"]), F(c["constant"])
    check(q == tr(q), "quadratic not symmetric")
    # Coefficients are reconstructed without the producer's conversion routine.
    for coefficient, exponent in zip(row, powers):
        order = sum(exponent)
        if order == 0:
            expected = constant
        elif order == 1:
            expected = linear[exponent.index(1)]
        elif order == 2:
            ids = [i for i, e in enumerate(exponent) for _ in range(e)]
            expected = q[ids[0]][ids[1]] * (1 if ids[0] == ids[1] else 2)
        else:
            expected = 0
        check(coefficient == expected, "goal quadratic is not the certified equation")
    lower, diagonal = m(c["lower"]), v(c["diagonal"])
    check(len(diagonal) == n and all(x > 0 for x in diagonal), "LDL not positive")
    check(all(lower[i][j] == (1 if i == j else 0) for i in range(n) for j in range(i, n)),
          "bad triangular factor")
    dmat = tuple(tuple(diagonal[i] if i == j else F(0) for j in range(n)) for i in range(n))
    check(mul(mul(lower, dmat), tr(lower)) == q, "LDL factorization failed")
    qi, center = m(c["inverse"]), v(c["center"])
    check(mul(q, qi) == ident(n), "inverse failed")
    check(tuple(-z / 2 for z in apply(qi, linear)) == center, "center failed")
    radius = dp(center, apply(q, center)) - constant
    gap = bound - dp(direction, center)
    support = radius * dp(direction, apply(qi, direction))
    check(radius >= 0, "negative squared radius")
    check(F(c["radius_squared"]) == radius and F(c["gap"]) == gap and F(c["support_squared"]) == support,
          "support arithmetic failed")
    check(c["proved"] == (gap >= 0 and gap * gap >= support), "goal decision disagrees with exact bound")
    if c["proved"]:
        selected = m(certificate["selected_equations"])
        coefficients = v(c["selected_row_coordinates"])
        recovered = tuple(dp(coefficients, column) for column in tr(selected))
        check(recovered == equations[c["equation_index"]], "displayed equations do not support the goal row")


def verify_affine(source, certificate):
    check(certificate["source"] == source, "certificate is bound to another source")
    check(source["kind"] == certificate["kind"] == "affine", "wrong certificate kind")
    n, d = len(source["variables"]), int(source["degree"])
    check(n > 0 and d >= 0 and source["initial"], "invalid feature or initial-state contract")
    check(len(set(source["variables"])) == n, "variable IDs not distinct")
    check(all(len(x) == n for x in source["initial"] + source.get("failed_predecessors", [])), "wrong native state dimension")
    powers = powers_for(n, d)
    N = len(powers)
    check(tuple(tuple(p) for p in certificate["features"]) == powers, "feature grammar changed")
    actions = tuple(m(a) for a in certificate["actions"])
    check(all(len(a) == N and all(len(r) == N for r in a) for a in actions), "bad action dimensions")
    identifiers = certificate["action_ids"]
    check(len(identifiers) == len(actions), "action identifier count mismatch")
    ids = [(i["operation"], i["parameter_power"]) for i in identifiers]
    check(len(set(ids)) == len(ids), "duplicate coefficient matrix")
    check(all(0 <= i < len(source["operations"]) and j >= 0 for i, j in ids), "invalid source operation index")
    interpolation_checks = 0
    for op_index, op in enumerate(source["operations"]):
        nums, offsets, q = decode_native(op, n)
        D = d * max(len(nums) - 1, len(offsets) - 1, len(q) - 1)
        selected = [(power, a) for (i, power), a in zip(ids, actions) if i == op_index]
        check(selected and all(power <= D for power, a in selected), "incorrect coefficient degree bound")
        for parameter in map(F, range(D + 1)):
            den = sum((c * parameter ** j for j, c in enumerate(q)), F(0))
            for point in itertools.product(map(F, range(d + 1)), repeat=n):
                old = phi(point, powers)
                lhs = tuple(sum((parameter ** j * z for j, a in selected for z in [dp(a[i], old)]), F(0))
                            for i in range(N))
                rhs = tuple(den ** d * z for z in phi(native(op, point, parameter), powers))
                check(lhs == rhs, "native substitution identity failed")
                interpolation_checks += 1
    seeds = tuple(phi(v(point), powers) for point in source["initial"])
    check(m(certificate["seeds"]) == seeds, "initial feature values changed")
    span = m(certificate["span_basis"])
    provenance = certificate["span_provenance"]
    check(len(span) == len(provenance), "missing closure provenance")
    for i, (row, why) in enumerate(zip(span, provenance)):
        if "seed" in why:
            check(0 <= why["seed"] < len(seeds) and row == seeds[why["seed"]], "false initial basis vector")
        else:
            check(0 <= why["parent"] < i and 0 <= why["action"] < len(actions), "cyclic or invalid provenance")
            check(row == apply(actions[why["action"]], span[why["parent"]]), "false derived basis vector")
    r = rank(span, N)
    check(r == len(span) == certificate["span_rank"], "basis not independent or wrong rank")
    check(all(in_span(s, span, N) for s in seeds), "initial feature span omitted")
    check(all(in_span(apply(a, x), span, N) for a in actions for x in span), "span not closed")
    equations = m(certificate["equations"])
    check(rank(equations, N) == len(equations) == N - r, "not full annihilator")
    check(all(dp(h, x) == 0 for h in equations for x in span), "equation false on derived feature span")
    for name, pullback_name in [("equations", "pullbacks"), ("selected_equations", "selected_pullbacks")]:
        rows = m(certificate[name])
        coeffs = certificate[pullback_name]
        check(len(coeffs) == len(actions), "missing pullback obligation")
        check(all(dp(h, x) == 0 for h in rows for x in span), "selected equation not entailed by source")
        for a, coeff in zip(actions, coeffs):
            c = m(coeff)
            check(len(c) == len(rows) and all(len(z) == len(rows) for z in c), "pullback dimensions")
            check(mul(rows, a) == mul(c, rows), "equation cannot be reused under this operation")
    check_bound(source, certificate, equations, powers)
    return {"feature_dimension": N, "span_rank": r, "equations": len(equations),
            "interpolation_grid_checks": interpolation_checks}
