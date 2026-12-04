"""Exact source-derived feature spans, annihilators and reusable pullbacks."""
from __future__ import annotations

import copy
from fractions import Fraction as F
import itertools
import math


def rat(x):
    if isinstance(x, (float, bool)):
        raise ValueError("Use integers or rational strings, never JSON floats")
    return F(x)


def whole(x):
    value = rat(x)
    if value.denominator != 1:
        raise ValueError("Expected an exact integer")
    return value.numerator


def vec(xs):
    return tuple(rat(x) for x in xs)


def matrix(rows):
    rows = tuple(vec(r) for r in rows)
    if rows and any(len(r) != len(rows[0]) for r in rows):
        raise ValueError("Ragged matrix")
    return rows


def eye(n):
    return tuple(tuple(F(i == j) for j in range(n)) for i in range(n))


def transpose(a, ncols=None):
    if not a:
        return tuple(() for _ in range(ncols or 0))
    return tuple(zip(*a))


def dot(a, b):
    if len(a) != len(b):
        raise ValueError("Vector dimensions differ")
    return sum((x * y for x, y in zip(a, b)), F(0))


def mv(a, x):
    return tuple(dot(r, x) for r in a)


def mm(a, b):
    bt = transpose(b)
    return tuple(tuple(dot(r, c) for c in bt) for r in a)


def rowmul(r, a):
    return tuple(dot(r, c) for c in transpose(a))


def rref(rows, ncols):
    a = [list(vec(r)) for r in rows]
    if any(len(r) != ncols for r in a):
        raise ValueError("Wrong row length")
    pivots = []
    k = 0
    for j in range(ncols):
        i = next((i for i in range(k, len(a)) if a[i][j]), None)
        if i is None:
            continue
        a[k], a[i] = a[i], a[k]
        scale = a[k][j]
        a[k] = [x / scale for x in a[k]]
        for i in range(len(a)):
            if i != k and a[i][j]:
                scale = a[i][j]
                a[i] = [x - scale * y for x, y in zip(a[i], a[k])]
        pivots.append(j)
        k += 1
        if k == len(a):
            break
    return tuple(tuple(r) for r in a), tuple(pivots)


def primitive(v):
    if not any(v):
        return tuple(v)
    lcm = 1
    for x in v:
        lcm = math.lcm(lcm, x.denominator)
    nums = [int(x * lcm) for x in v]
    g = math.gcd(*nums)
    nums = [x // g for x in nums]
    if next(x for x in nums if x) < 0:
        nums = [-x for x in nums]
    return tuple(F(x) for x in nums)


def nullspace(rows, ncols):
    a, pivots = rref(rows, ncols)
    free = [j for j in range(ncols) if j not in pivots]
    ans = []
    for j in free:
        v = [F(0)] * ncols
        v[j] = F(1)
        for i, p in enumerate(pivots):
            v[p] = -a[i][j]
        ans.append(primitive(v))
    return tuple(ans)


def coordinates(basis_rows, target):
    """Return c with sum_i c_i basis_rows[i] = target, or raise."""
    if not basis_rows:
        if any(target):
            raise ValueError("Target is not in zero row space")
        return ()
    k = len(basis_rows)
    a = [tuple(c) + (v,) for c, v in zip(transpose(basis_rows), target)]
    rr, pivots = rref(a, k + 1)
    if k in pivots:
        raise ValueError("Target is outside span")
    result = [F(0)] * k
    for i, p in enumerate(pivots):
        result[p] = rr[i][-1]
    return tuple(result)


class Basis:
    def __init__(self, dimension):
        self.dimension = dimension
        self.echelon = []
        self.vectors = []

    def add(self, vector):
        vector = vec(vector)
        if len(vector) != self.dimension:
            raise ValueError("Wrong basis dimension")
        v = list(vector)
        for p, row in self.echelon:
            if v[p]:
                c = v[p]
                v = [a - c * b for a, b in zip(v, row)]
        p = next((j for j, x in enumerate(v) if x), None)
        if p is None:
            return False
        c = v[p]
        self.echelon.append((p, tuple(x / c for x in v)))
        self.echelon.sort(key=lambda item: item[0])
        self.vectors.append(vector)
        return True


def stable_span(seeds, actions, dimension):
    b = Basis(dimension)
    provenance = []
    for i, v in enumerate(seeds):
        if b.add(v):
            provenance.append({"seed": i})
    head = 0
    while head < len(b.vectors):
        parent = b.vectors[head]
        for j, a in enumerate(actions):
            if b.add(mv(a, parent)):
                provenance.append({"action": j, "parent": head})
        head += 1
    return tuple(b.vectors), provenance


class ClosedRows:
    """Incremental pullback closure; each accepted row is processed once."""
    def __init__(self, actions, dimension):
        self.actions = actions
        self.basis = Basis(dimension)
        self.head = 0

    def add(self, row):
        self.basis.add(row)
        while self.head < len(self.basis.vectors):
            parent = self.basis.vectors[self.head]
            for action in self.actions:
                self.basis.add(rowmul(parent, action))
            self.head += 1
        return tuple(self.basis.vectors)


def exponents(n, degree):
    def exact(k, total):
        if k == 1:
            yield (total,)
        else:
            for a in range(total, -1, -1):
                for tail in exact(k - 1, total - a):
                    yield (a,) + tail
    return tuple(e for t in range(degree + 1) for e in exact(n, t))


def feature(point, powers):
    point = vec(point)
    if powers and len(point) != len(powers[0]):
        raise ValueError("State dimension differs from feature grammar")
    return tuple(math.prod((x ** k for x, k in zip(point, e)), start=F(1))
                 for e in powers)


def pclean(p):
    return {e: c for e, c in p.items() if c}


def pmul(a, b):
    out = {}
    for u, x in a.items():
        for v, y in b.items():
            e = tuple(i + j for i, j in zip(u, v))
            out[e] = out.get(e, F(0)) + x * y
    return pclean(out)


def ppow(p, power, nvars):
    out = {(0,) * nvars: F(1)}
    for _ in range(power):
        out = pmul(out, p)
    return out


def normalize_operation(op, n):
    if "matrix" in op:
        nums = [matrix(op["matrix"])]
        offsets = [vec(op.get("offset", [0] * n))]
        denominator = (F(1),)
    else:
        nums = [matrix(a) for a in op["numerator"]]
        offsets = [vec(b) for b in op.get("offset_numerator", [])]
        denominator = vec(op["denominator"])
        if not denominator or denominator[0] <= 0:
            raise ValueError("Denominator needs positive constant coefficient")
        if any((j % 2 and c) or (j % 2 == 0 and c < 0)
               for j, c in enumerate(denominator)):
            raise ValueError("Supported denominators have nonnegative even coefficients only")
    if not nums or any(len(a) != n or any(len(r) != n for r in a) for a in nums):
        raise ValueError("Operation matrix has wrong shape")
    if any(len(b) != n for b in offsets):
        raise ValueError("Operation offset has wrong shape")
    count = max(len(nums), len(offsets))
    nums += [tuple((F(0),) * n for _ in range(n))] * (count - len(nums))
    offsets += [(F(0),) * n] * (count - len(offsets))
    return tuple(nums), tuple(offsets), denominator


def derive_lift(op, n, degree, powers):
    """Coefficient matrices of q(t)^degree * phi(T_t(x))."""
    nums, offsets, denominator = normalize_operation(op, n)
    zero = (0,) * (n + 1)
    qpoly = {(j,) + (0,) * n: c for j, c in enumerate(denominator) if c}
    coordinates_poly = []
    for i in range(n):
        p = {}
        for j in range(len(nums)):
            if offsets[j][i]:
                p[(j,) + (0,) * n] = offsets[j][i]
            for k in range(n):
                e = [0] * (n + 1)
                e[0], e[k + 1] = j, 1
                if nums[j][i][k]:
                    p[tuple(e)] = nums[j][i][k]
        coordinates_poly.append(p)
    index = {e: i for i, e in enumerate(powers)}
    out = {}
    for row, e in enumerate(powers):
        p = ppow(qpoly, degree - sum(e), n + 1)
        for i, power in enumerate(e):
            p = pmul(p, ppow(coordinates_poly[i], power, n + 1))
        for exponent, coefficient in p.items():
            tdegree, state_exp = exponent[0], exponent[1:]
            if state_exp not in index:
                raise ValueError("Feature grammar is not closed under operation")
            if tdegree not in out:
                out[tdegree] = [[F(0)] * len(powers) for _ in powers]
            out[tdegree][row][index[state_exp]] += coefficient
    return [(j, tuple(tuple(r) for r in out[j])) for j in sorted(out)]


def native_step(op, point, parameter=0):
    point, parameter = vec(point), rat(parameter)
    nums, offsets, denominator = normalize_operation(op, len(point))
    q = sum((c * parameter ** j for j, c in enumerate(denominator)), F(0))
    return tuple(sum(((dot(a[i], point) + b[i]) * parameter ** j
                      for j, (a, b) in enumerate(zip(nums, offsets))), F(0)) / q
                 for i in range(len(point)))


def pullback_certificate(rows, actions):
    if not rows:
        return tuple(() for _ in actions)
    _, pivots = rref(rows, len(rows[0]))
    if len(pivots) != len(rows):
        raise ValueError("Pullback rows must be independent")
    square = tuple(tuple(h[j] for j in pivots) for h in rows)
    inv = inverse(square)
    out = []
    for a in actions:
        targets = mm(rows, a)
        coefficient_matrix = mm(tuple(tuple(h[j] for j in pivots) for h in targets), inv)
        if mm(coefficient_matrix, rows) != targets:
            raise ValueError("Selected equations are not stable under every pullback")
        out.append(coefficient_matrix)
    return tuple(out)


def synth_affine(source):
    n, degree = len(source["variables"]), whole(source["degree"])
    if n < 1 or degree < 0:
        raise ValueError("Need at least one variable and nonnegative degree")
    if any(not isinstance(v, str) or not v for v in source["variables"]) or len(set(source["variables"])) != n:
        raise ValueError("Variable IDs must be distinct nonempty strings")
    powers = exponents(n, degree)
    initial = [vec(p) for p in source["initial"]]
    if not initial or any(len(p) != n for p in initial):
        raise ValueError("Need nonempty finite initial state list of correct dimension")
    seeds = tuple(feature(p, powers) for p in initial)
    actions, action_ids = [], []
    for i, op in enumerate(source["operations"]):
        for j, a in derive_lift(op, n, degree, powers):
            actions.append(a)
            action_ids.append({"operation": i, "parameter_power": j})
    span, provenance = stable_span(seeds, actions, len(powers))
    equations = nullspace(span, len(powers))
    selected = ()
    selected_worklist = ClosedRows(actions, len(powers))
    separated = []
    for point in source.get("failed_predecessors", []):
        value = feature(point, powers)
        if any(dot(h, value) for h in selected):
            separated.append(True)
            continue
        h = next((h for h in equations if dot(h, value)), None)
        separated.append(h is not None)
        if h is not None:
            selected = selected_worklist.add(h)
    result = {
        "kind": "affine", "source": copy.deepcopy(source),
        "features": powers, "actions": actions, "action_ids": action_ids,
        "seeds": seeds, "span_basis": span, "span_provenance": provenance,
        "equations": equations,
        "pullbacks": pullback_certificate(equations, actions),
        "selected_equations": selected,
        "selected_pullbacks": pullback_certificate(selected, actions),
        "failed_predecessors_separated": separated,
        "feature_dimension": len(powers), "span_rank": len(span),
    }
    if source.get("goal", {}).get("kind") == "linear_upper":
        goal = source["goal"]
        if len(goal["direction"]) != n:
            raise ValueError("Goal direction dimension differs from source variables")
        result["goal_certificate"] = quadratic_bound(equations, powers,
                                                    vec(goal["direction"]), rat(goal["bound"]))
        if result["goal_certificate"]["proved"]:
            goal_row = equations[result["goal_certificate"]["equation_index"]]
            selected = selected_worklist.add(goal_row)
            result["selected_equations"] = selected
            result["selected_pullbacks"] = pullback_certificate(selected, actions)
            result["goal_certificate"]["selected_row_coordinates"] = coordinates(selected, goal_row)
    return result


def inverse(a):
    n = len(a)
    rr, pivots = rref([tuple(r) + tuple(e) for r, e in zip(a, eye(n))], 2 * n)
    if pivots[:n] != tuple(range(n)):
        raise ValueError("Singular matrix")
    return tuple(tuple(r[n:]) for r in rr)


def ldlt(a):
    n = len(a)
    if a != transpose(a):
        raise ValueError("Not symmetric")
    lower = [[F(i == j) for j in range(n)] for i in range(n)]
    diag = []
    for j in range(n):
        v = a[j][j] - sum((lower[j][k] ** 2 * diag[k] for k in range(j)), F(0))
        if v <= 0:
            raise ValueError("Not positive definite")
        diag.append(v)
        for i in range(j + 1, n):
            lower[i][j] = (a[i][j] - sum((lower[i][k] * lower[j][k] * diag[k]
                                         for k in range(j)), F(0))) / v
    return tuple(tuple(r) for r in lower), tuple(diag)


def quadratic_parts(row, powers, n):
    q = [[F(0)] * n for _ in range(n)]
    linear = [F(0)] * n
    c = F(0)
    for coefficient, e in zip(row, powers):
        order = sum(e)
        if not coefficient:
            continue
        if order == 0:
            c += coefficient
        elif order == 1:
            linear[e.index(1)] += coefficient
        elif order == 2:
            indices = [i for i, k in enumerate(e) for _ in range(k)]
            i, j = indices
            if i == j:
                q[i][i] += coefficient
            else:
                q[i][j] += coefficient / 2
                q[j][i] += coefficient / 2
        else:
            raise ValueError("Not quadratic")
    return tuple(tuple(r) for r in q), tuple(linear), c


def quadratic_bound(rows, powers, direction, bound):
    """Complete for each SPD quadratic considered, not for arbitrary row combinations."""
    n = len(direction)
    failed = []
    for index, original in enumerate(rows):
        for sign in (F(1), F(-1)):
            row = tuple(sign * x for x in original)
            try:
                q, linear, c = quadratic_parts(row, powers, n)
                lower, diagonal = ldlt(q)
                inv = inverse(q)
            except ValueError:
                continue
            center = tuple(-x / 2 for x in mv(inv, linear))
            radius_squared = dot(center, mv(q, center)) - c
            if radius_squared < 0:
                continue
            gap = bound - dot(direction, center)
            support_squared = radius_squared * dot(direction, mv(inv, direction))
            certificate = {
                "kind": "ellipsoid_support", "equation_index": index, "sign": sign,
                "quadratic": q, "linear": linear, "constant": c,
                "lower": lower, "diagonal": diagonal, "inverse": inv,
                "center": center, "radius_squared": radius_squared,
                "direction": direction, "bound": bound, "gap": gap,
                "support_squared": support_squared,
                "proved": gap >= 0 and gap * gap >= support_squared,
                "scope": "This one derived ellipsoid; false means no proof by this certificate, not source unsafety",
            }
            if certificate["proved"]:
                return certificate
            failed.append(certificate)
    return failed[0] if failed else {"kind": "no_supported_quadratic", "proved": False}


def egcd(a, b):
    old_r, r, old_s, s, old_t, t = abs(a), abs(b), 1, 0, 0, 1
    while r:
        k = old_r // r
        old_r, r = r, old_r - k * r
        old_s, s = s, old_s - k * s
        old_t, t = t, old_t - k * t
    return old_r, old_s * (1 if a >= 0 else -1), old_t * (1 if b >= 0 else -1)


def bezout_list(numbers):
    g, coeffs = 0, []
    for x in numbers:
        h, s, t = egcd(g, x)
        coeffs = [s * c for c in coeffs] + [t]
        g = h
    return g, tuple(coeffs)


def modular_query(source, certificate, target):
    m, a = whole(source["modulus"]), whole(source["start"])
    steps = [whole(x) for x in source["increments"]]
    g, target = whole(certificate["gcd"]), whole(target) % m
    delta = target - (a % m)
    if delta % g:
        return {"target": target, "reachable": False, "remainder": delta % g}
    coefficients = [whole(x) for x in certificate["bezout"]][1:]
    counts = tuple((c * (delta // g)) % m for c in coefficients)
    return {"target": target, "reachable": True, "counts": counts,
            "endpoint": (a + sum(c * s for c, s in zip(counts, steps))) % m}


def synth_modular(source):
    m = whole(source["modulus"])
    if m < 1:
        raise ValueError("Modulus must be positive")
    numbers = [m] + [whole(x) for x in source["increments"]]
    g, coefficients = bezout_list(numbers)
    result = {"kind": "modular", "source": copy.deepcopy(source),
              "gcd": g, "bezout": coefficients,
              "start_class": whole(source["start"]) % g,
              "increment_multipliers": tuple(x // g for x in numbers[1:]),
              "modulus_multiplier": m // g}
    if "target" in source:
        result["query"] = modular_query(source, result, source["target"])
    return result


def synth_static(source):
    a = matrix(source["matrix"])
    n = len(source["output_ids"])
    p = len(source["source_ids"])
    if len(a) != n or any(len(r) != p for r in a):
        raise ValueError("Static source dimensions differ")
    if len(set(source["source_ids"])) != p or len(set(source["output_ids"])) != n:
        raise ValueError("IDs must be distinct within each list")
    if any(not isinstance(i, str) or not i for i in source["source_ids"] + source["output_ids"]):
        raise ValueError("Source and output IDs must be nonempty strings")
    if set(source["source_ids"]) & set(source["output_ids"]):
        raise ValueError("Source and output quantities need disjoint IDs")
    offset = vec(source.get("offset", [0] * n))
    if len(offset) != n:
        raise ValueError("Static offset has wrong dimension")
    seeds = ((F(1),) + offset,) + tuple((F(0),) + c for c in transpose(a))
    span, provenance = stable_span(seeds, [], n + 1)
    equations = nullspace(span, n + 1)
    return {"kind": "static", "source": copy.deepcopy(source),
            "features": ["1"] + source["output_ids"], "seeds": seeds,
            "span_basis": span, "span_provenance": provenance,
            "equations": equations, "span_rank": len(span),
            "affine_transportable": [h[0] == 0 and sum(h[1:]) == 0 for h in equations]}


def synthesize(source):
    return {"affine": synth_affine, "modular": synth_modular, "static": synth_static}[source["kind"]](source)


def jsonable(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [jsonable(v) for v in value]
    return value
