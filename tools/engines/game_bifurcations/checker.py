#!/usr/bin/env python3
"""Standalone exact verifier for q66/1 and q66/strata1 certificates.

This file deliberately imports no producer or sibling module.  Fixed games use
the standard library.  Algebraic strata additionally use SymPy solely to prove
irreducibility over Q; polynomial arithmetic, Sturm counting, field arithmetic,
ordered comparisons, game reduction, and polyhedral reconstruction are local.

Usage: python3 -I checker.py certificate.json
"""
import argparse
import itertools
import json
import sys
from fractions import Fraction as Q
from functools import total_ordering


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rational(value):
    require(type(value) is str, "exact rational must be a canonical string")
    try:
        result = Q(value)
    except (ValueError, ZeroDivisionError):
        raise ValueError("invalid exact rational: " + repr(value)) from None
    require(str(result) == value, "noncanonical rational: " + repr(value))
    return result


def raw_rational(value):
    """Normalize a raw exact number; annotations are never passed here."""
    require(type(value) in (int, str), "raw rational must be an integer or exact rational string")
    try:
        return Q(value)
    except (ValueError, ZeroDivisionError):
        raise ValueError("invalid raw rational: " + repr(value)) from None


def trim(poly):
    result = list(poly)
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result or [Q(0)]


def padd(a, b):
    return trim([(a[i] if i < len(a) else Q(0)) +
                 (b[i] if i < len(b) else Q(0)) for i in range(max(len(a), len(b)))])


def pneg(a):
    return [-v for v in a]


def pmul(a, b):
    result = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return trim(result)


def pdiv(a, b):
    a, b = trim(a), trim(b)
    if b == [0]:
        raise ZeroDivisionError("zero polynomial divisor")
    quotient = [Q(0)] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a != [0]:
        degree, coefficient = len(a) - len(b), a[-1] / b[-1]
        quotient[degree] += coefficient
        for j in range(len(b)):
            a[j + degree] -= coefficient * b[j]
        a = trim(a)
    return trim(quotient), a


def pgcd(a, b):
    a, b = trim(a), trim(b)
    while b != [0]:
        a, b = b, pdiv(a, b)[1]
    return [x / a[-1] for x in a] if a != [0] else [Q(0)]


def derivative(a):
    return trim([Q(i) * a[i] for i in range(1, len(a))])


def peval(poly, t):
    result = Q(0)
    for coefficient in reversed(poly):
        result = result * t + coefficient
    return result


def sturm(poly):
    poly = trim(poly)
    if len(poly) <= 1:
        return [poly]
    seq = [poly, derivative(poly)]
    while seq[-1] != [0]:
        rest = pneg(pdiv(seq[-2], seq[-1])[1])
        if rest == [0]:
            break
        seq.append(rest)
    return seq


def variations(seq, x):
    signs = []
    for poly in seq:
        value = peval(poly, x)
        if value != 0:
            signs.append(1 if value > 0 else -1)
    return sum(a != b for a, b in zip(signs, signs[1:]))


def roots_open(poly, left, right):
    """Distinct real roots strictly between left and right, by Sturm's rule."""
    if len(trim(poly)) < 2:
        return 0
    seq = sturm(poly)
    return variations(seq, left) - variations(seq, right) - int(peval(poly, right) == 0)


_irreducible = {}
_fields = {}


class Field:
    def __init__(self, polynomial, left, right):
        self.polynomial = tuple(trim(polynomial))
        require(len(self.polynomial) >= 3 and self.polynomial[-1] == 1,
                "algebraic field polynomial must be monic, degree at least two")
        require(left < right and peval(self.polynomial, left) != 0 and
                peval(self.polynomial, right) != 0 and
                roots_open(self.polynomial, left, right) == 1,
                "algebraic interval must isolate exactly one root with nonroot endpoints")
        if self.polynomial not in _irreducible:
            try:
                import sympy
            except ImportError:
                raise ValueError("algebraic certificates require SymPy for exact irreducibility") from None
            x = sympy.Symbol("x")
            expr = sum(sympy.Rational(c.numerator, c.denominator) * x**i
                       for i, c in enumerate(self.polynomial))
            _irreducible[self.polynomial] = bool(sympy.Poly(expr, x, domain=sympy.QQ).is_irreducible)
        require(_irreducible[self.polynomial], "algebraic field polynomial is reducible")
        self.left, self.right = left, right
        self.sequence = sturm(self.polynomial)

    def refine(self):
        mid = (self.left + self.right) / 2
        require(peval(self.polynomial, mid) != 0, "irreducible polynomial has rational root")
        if variations(self.sequence, self.left) - variations(self.sequence, mid):
            self.right = mid
        else:
            self.left = mid

    def same_root(self, other):
        if self.polynomial != other.polynomial:
            return False
        left, right = max(self.left, other.left), min(self.right, other.right)
        return left < right and roots_open(self.polynomial, left, right) == 1

    def sign(self, coefficients):
        coefficients = trim(coefficients)
        if coefficients == [0]:
            return 0
        while True:
            lo = hi = Q(0)
            for coefficient in reversed(coefficients):
                possibilities = (lo * self.left, lo * self.right,
                                 hi * self.left, hi * self.right)
                lo, hi = min(possibilities) + coefficient, max(possibilities) + coefficient
            if lo > 0:
                return 1
            if hi < 0:
                return -1
            self.refine()


@total_ordering
class Algebraic:
    def __init__(self, field, coefficients):
        self.field = field
        self.coefficients = tuple(pdiv(coefficients, field.polynomial)[1])

    def coerce(self, value):
        if isinstance(value, Algebraic):
            require(self.field.same_root(value.field), "incompatible algebraic fields")
            return value
        return Algebraic(self.field, [Q(value)])

    def __add__(self, value):
        value = self.coerce(value)
        return Algebraic(self.field, padd(self.coefficients, value.coefficients))

    __radd__ = __add__

    def __neg__(self):
        return Algebraic(self.field, pneg(self.coefficients))

    def __sub__(self, value):
        return self + -self.coerce(value)

    def __rsub__(self, value):
        return self.coerce(value) - self

    def __mul__(self, value):
        value = self.coerce(value)
        return Algebraic(self.field, pmul(self.coefficients, value.coefficients))

    __rmul__ = __mul__

    def inverse(self):
        require(self != 0, "division by zero algebraic element")
        a, b = list(self.field.polynomial), list(self.coefficients)
        u, v = [Q(0)], [Q(1)]
        while b != [0]:
            quotient, remainder = pdiv(a, b)
            a, b, u, v = b, remainder, v, padd(u, pneg(pmul(quotient, v)))
        require(len(a) == 1, "noninvertible algebraic element")
        return Algebraic(self.field, [x / a[0] for x in u])

    def __truediv__(self, value):
        return self * self.coerce(value).inverse()

    def __rtruediv__(self, value):
        return self.coerce(value) * self.inverse()

    def __eq__(self, value):
        if isinstance(value, Algebraic):
            return self.field.same_root(value.field) and self.coefficients == value.coefficients
        if isinstance(value, (int, Q)):
            return self.coefficients == (Q(value),)
        return False

    def __lt__(self, value):
        if isinstance(value, Algebraic) and not self.field.same_root(value.field):
            # Used to order parameter roots from different minimal polynomials.
            while True:
                a, b = self.bounds(), value.bounds()
                if a[1] < b[0]:
                    return True
                if b[1] < a[0]:
                    return False
                self.field.refine()
                value.field.refine()
        return self.field.sign((self - value).coefficients) < 0

    def bounds(self):
        lo = hi = Q(0)
        for coefficient in reversed(self.coefficients):
            values = (lo * self.field.left, lo * self.field.right,
                      hi * self.field.left, hi * self.field.right)
            lo, hi = min(values) + coefficient, max(values) + coefficient
        return lo, hi

    def __hash__(self):
        # Equal rational-valued elements must have the same hash as Fraction.
        if len(self.coefficients) == 1:
            return hash(self.coefficients[0])
        return hash((self.field.polynomial, self.coefficients))

    def __repr__(self):
        return "Algebraic(" + repr(self.coefficients) + ")"


def scalar(value):
    if type(value) is str:
        return rational(value)
    require(type(value) is dict and set(value) == {"field", "coefficients"},
            "invalid algebraic scalar record")
    data = value["field"]
    require(type(data) is dict and set(data) == {"polynomial", "interval"},
            "invalid algebraic field record")
    require(type(data["polynomial"]) is list and type(data["interval"]) is list and
            len(data["interval"]) == 2, "invalid algebraic polynomial or isolator")
    poly = tuple(rational(c) for c in data["polynomial"])
    require(list(poly) == trim(poly), "noncanonical field polynomial")
    lo, hi = map(rational, data["interval"])
    key = (poly, lo, hi)
    if key not in _fields:
        _fields[key] = Field(poly, lo, hi)
    coefficients = value["coefficients"]
    require(type(coefficients) is list and coefficients, "missing algebraic coefficients")
    parsed = [rational(c) for c in coefficients]
    require(parsed == trim(parsed) and 1 < len(parsed) < len(poly),
            "algebraic residue must be reduced and rational residues must be strings")
    return Algebraic(_fields[key], parsed)


def compare(actual, expected, path="certificate"):
    """Typed structural equality, with exact ordered-field scalar comparison."""
    if isinstance(expected, (Q, Algebraic)):
        got = scalar(actual)
        require(got == expected, path + ": incorrect exact scalar")
    elif type(expected) is dict:
        require(type(actual) is dict and set(actual) == set(expected),
                path + ": missing or extra fields")
        for name, value in expected.items():
            compare(actual[name], value, path + "." + name)
    elif type(expected) is list:
        require(type(actual) is list and len(actual) == len(expected),
                path + ": incorrect list length")
        for i, value in enumerate(expected):
            compare(actual[i], value, path + "[" + str(i) + "]")
    else:
        require(type(actual) is type(expected) and actual == expected,
                path + ": incorrect value or type")


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Q(0))


def rank(rows):
    if not rows:
        return 0
    a = [list(row) for row in rows]
    pivot = 0
    for column in range(len(a[0])):
        source = next((i for i in range(pivot, len(a)) if a[i][column] != 0), None)
        if source is None:
            continue
        a[pivot], a[source] = a[source], a[pivot]
        scale = a[pivot][column]
        a[pivot] = [x / scale for x in a[pivot]]
        for i in range(pivot + 1, len(a)):
            scale = a[i][column]
            if scale != 0:
                a[i] = [x - scale * y for x, y in zip(a[i], a[pivot])]
        pivot += 1
        if pivot == len(a):
            break
    return pivot


def solve_square(rows, rhs):
    n = len(rows)
    if n == 0:
        return []
    a = [list(row) + [value] for row, value in zip(rows, rhs)]
    for column in range(n):
        source = next((i for i in range(column, n) if a[i][column] != 0), None)
        if source is None:
            return None
        a[column], a[source] = a[source], a[column]
        scale = a[column][column]
        a[column] = [x / scale for x in a[column]]
        for i in range(n):
            if i != column and a[i][column] != 0:
                scale = a[i][column]
                a[i] = [x - scale * y for x, y in zip(a[i], a[column])]
    return [row[-1] for row in a]


def basis(n, i):
    return [Q(int(i == j)) for j in range(n)]


def dimension(points):
    if not points:
        return -1
    return rank([[a - b for a, b in zip(v, points[0])] for v in points[1:]])


def simplex_intersection(n, inequalities):
    """Exhaustive V-list by exact halfspace clipping of a known simplex.

    Two old vertices form an edge exactly when normalization together with
    their common active inequality normals has rank n-1.  This remains valid
    when previous cuts reduce the affine dimension.
    """
    vertices = [tuple(basis(n, i)) for i in range(n)]
    previous = [(basis(n, i), Q(0)) for i in range(n)]
    normalization = [Q(1)] * n
    for coefficients, bound in inequalities:
        scores = [dot(coefficients, v) - bound for v in vertices]
        positive = [i for i, s in enumerate(scores) if s > 0]
        negative = [i for i, s in enumerate(scores) if s < 0]
        retained = {v for v, s in zip(vertices, scores) if s >= 0}
        if positive and negative:
            active = [{k for k, (a, b) in enumerate(previous) if dot(a, v) == b}
                      for v in vertices]
            adjacency_cache = {}
            for i in positive:
                for j in negative:
                    common = tuple(sorted(active[i] & active[j]))
                    if common not in adjacency_cache:
                        adjacency_cache[common] = rank([normalization] +
                            [previous[k][0] for k in common]) == n - 1
                    if adjacency_cache[common]:
                        alpha = scores[i] / (scores[i] - scores[j])
                        retained.add(tuple((1 - alpha) * x + alpha * y
                                           for x, y in zip(vertices[i], vertices[j])))
        vertices = sorted(retained)
        previous.append((coefficients, bound))
        if not vertices:
            break
    return [list(v) for v in vertices]


def subsets(n):
    return [list(s) for size in range(1, n + 1)
            for s in itertools.combinations(range(n), size)]


def pure_nash(A, B):
    m, n = len(A), len(A[0])
    return [[i, j] for i in range(m) for j in range(n)
            if all(A[i][j] >= A[k][j] for k in range(m)) and
               all(B[i][j] >= B[i][k] for k in range(n))]


def support_poly(matrix, own, opponents, total):
    constraints = []
    for k in range(len(matrix[0])):
        row = [matrix[i][opponents[0]] - matrix[i][k] for i in own]
        constraints.append((row, Q(0)))
        if k in opponents:
            constraints.append(([-x for x in row], Q(0)))
    local = simplex_intersection(len(own), constraints)
    if not local or any(all(v[k] == 0 for v in local) for k in range(len(own))):
        return []
    result = []
    for v in local:
        expanded = [Q(0)] * total
        for i, x in zip(own, v):
            expanded[i] = x
        result.append(expanded)
    return sorted(result)


def solve_game(normal):
    A, B = normal["A"], normal["B"]
    m, n = len(A), len(A[0])
    At = [list(x) for x in zip(*A)]
    cells = []
    for I in subsets(m):
        for J in subsets(n):
            x = support_poly(B, I, J, m)
            y = support_poly(At, J, I, n)
            if x and y:
                cells.append({"I": I, "J": J, "x_vertices": x, "y_vertices": y,
                              "dimension": dimension(x) + dimension(y)})
    require(cells, "internal verification failure: finite game has no Nash cells")

    def closed_cell_member(x, y, cell):
        if any(x[i] != 0 for i in range(m) if i not in cell["I"]):
            return False
        if any(y[j] != 0 for j in range(n) if j not in cell["J"]):
            return False
        u = [dot(row, y) for row in A]
        v = [sum((x[i] * B[i][j] for i in range(m)), Q(0)) for j in range(n)]
        return all(u[i] == max(u) for i in cell["I"]) and all(v[j] == max(v) for j in cell["J"])

    points = sorted({(tuple(c["x_vertices"][0]), tuple(c["y_vertices"][0]))
                     for c in cells if c["dimension"] == 0})
    isolated = []
    for x, y in points:
        if any(c["dimension"] > 0 and closed_cell_member(x, y, c) for c in cells):
            continue
        joint = [a * b for a in x for b in y]
        isolated.append({"x": list(x), "y": list(y),
                         "payoffs": [dot(sum(A, []), joint), dot(sum(B, []), joint)],
                         "joint": joint})
    nash = {"cells": cells, "isolated": isolated, "pure": pure_nash(A, B),
            "cardinality": "continuum" if any(c["dimension"] for c in cells) else len(points),
            "support_pairs": [[c["I"], c["J"]] for c in cells]}

    h = [basis(m * n, k) for k in range(m * n)]
    for i in range(m):
        for k in range(m):
            if i != k:
                h.append([A[i][j] - A[k][j] if row == i else Q(0)
                          for row in range(m) for j in range(n)])
    for j in range(n):
        for k in range(n):
            if j != k:
                h.append([B[i][j] - B[i][k] if column == j else Q(0)
                          for i in range(m) for column in range(n)])
    cv = simplex_intersection(m * n, [(row, Q(0)) for row in h[m * n:]])
    require(cv, "internal verification failure: empty CE polytope")
    ce = {"inequalities": h, "vertices": cv, "dimension": dimension(cv)}

    envelopes = {"row": [], "column": []}
    for name, matrix in (("row", A), ("column", [list(x) for x in zip(*B)])):
        for i, row in enumerate(matrix):
            vertices = simplex_intersection(len(row),
                [([a - b for a, b in zip(row, other)], Q(0)) for other in matrix])
            envelopes[name].append({"strategy": i, "vertices": vertices})

    domination = []
    for player, matrix in ((0, A), (1, [list(x) for x in zip(*B)])):
        size, actions = len(matrix), len(matrix[0])
        for target in range(size):
            constraints = [(basis(size + 1, k), Q(0)) for k in range(size)]
            constraints += [([matrix[k][j] - matrix[target][j] for k in range(size)] + [Q(-1)], Q(0))
                            for j in range(actions)]
            vertices = []
            for selected in itertools.combinations(constraints, size):
                point = solve_square([[Q(1)] * size + [Q(0)]] + [r for r, b in selected],
                                     [Q(1)] + [b for r, b in selected])
                if point is not None and all(dot(row, point) >= bound for row, bound in constraints):
                    vertices.append(point)
            require(vertices, "internal verification failure: domination LP has no vertex")
            margin = max(v[-1] for v in vertices)
            if margin > 0:
                weights = min(v[:-1] for v in vertices if v[-1] == margin)
                domination.append({"player": player, "strategy": target,
                                   "weights": weights, "margin": margin})

    welfare_coefficients = [a + b for a, b in zip(sum(A, []), sum(B, []))]
    nash_max = max(dot(welfare_coefficients, [a * b for a in x for b in y])
                   for cell in cells for x in cell["x_vertices"] for y in cell["y_vertices"])
    ce_max = max(dot(welfare_coefficients, v) for v in cv)
    gap = ce_max - nash_max
    require(gap >= 0, "internal verification failure: CE excludes Nash")
    witness = next(v for v in cv if dot(welfare_coefficients, v) == ce_max) if gap > 0 else None
    welfare = {"nash_max": nash_max, "ce_max": ce_max, "witness": witness, "gap": gap}
    return {"nash": nash, "ce": ce, "envelopes": envelopes,
            "domination": domination, "welfare": welfare}


def label(value, description):
    require(type(value) is str, description + " must be an opaque string")
    return value


def players(spec):
    require(type(spec) is dict, "raw input must be a record")
    label(spec.get("id"), "game id")
    value = spec.get("players")
    require(type(value) is list and len(value) == 2, "checker contract requires exactly two players")
    for p in value:
        label(p, "player label")
    return value


def strategy_labels(spec):
    labels = spec.get("strategies")
    require(type(labels) is list and len(labels) == 2, "two strategy arrays required")
    for side in labels:
        require(type(side) is list and len(side) > 0, "strategy array must be nonempty")
        for s in side:
            label(s, "strategy label")
        require(len(set(side)) == len(side), "strategy labels must be distinct per player")
    return labels


def matrix(value, m, n, parse=raw_rational):
    require(type(value) is list and len(value) == m, "incorrect matrix row count")
    result = []
    for row in value:
        require(type(row) is list and len(row) == n, "incorrect matrix column count")
        result.append([parse(v) for v in row])
    return result


def normal_input(spec):
    p, s = players(spec), strategy_labels(spec)
    return {"players": p, "strategies": s,
            "A": matrix(spec.get("A"), len(s[0]), len(s[1])),
            "B": matrix(spec.get("B"), len(s[0]), len(s[1]))}


def tree_input(spec):
    p = players(spec)
    nodes = spec.get("nodes")
    require(type(nodes) is list and nodes, "tree must have a nonempty node array")
    by_id, info = {}, {}
    for node in nodes:
        require(type(node) is dict, "tree node must be a record")
        ident = label(node.get("id"), "node id")
        require(ident not in by_id, "duplicate node id")
        by_id[ident] = node
        kinds = ("payoffs" in node, "chance" in node,
                 any(key in node for key in ("player", "info", "edges")))
        require(sum(kinds) == 1, "node must declare exactly one kind")
        if "payoffs" in node:
            require(type(node["payoffs"]) is list and
                    len(node["payoffs"]) == 2, "malformed terminal")
            for payoff in node["payoffs"]:
                raw_rational(payoff)
        elif "chance" in node:
            require(type(node["chance"]) is list and
                    node["chance"], "malformed chance node")
            probability = Q(0)
            for edge in node["chance"]:
                require(type(edge) is dict and {"prob", "to"} <= set(edge), "malformed chance edge")
                probability += raw_rational(edge["prob"])
                require(raw_rational(edge["prob"]) >= 0, "negative chance probability")
                label(edge["to"], "chance target")
            require(probability == 1, "chance probabilities do not sum to one")
        else:
            require({"id", "player", "info", "edges"} <= set(node), "malformed decision node")
            require(type(node["player"]) is int and node["player"] in (0, 1), "invalid decision player")
            ident_info = label(node["info"], "information-set id")
            require(type(node["edges"]) is list and node["edges"], "decision has no actions")
            actions = []
            for edge in node["edges"]:
                require(type(edge) is dict and {"action", "to"} <= set(edge), "malformed action edge")
                actions.append(label(edge["action"], "action label"))
                label(edge["to"], "action target")
            require(len(set(actions)) == len(actions), "duplicate action at a decision")
            if ident_info not in info:
                info[ident_info] = {"id": ident_info, "player": node["player"],
                                    "actions": actions, "nodes": [], "own_history": None}
            record = info[ident_info]
            require(record["player"] == node["player"] and set(record["actions"]) == set(actions),
                    "information-set player/actions mismatch")
            record["nodes"].append(node["id"])
    root = label(spec.get("root"), "root id")
    require(root in by_id, "missing root node")
    indegree = {ident: 0 for ident in by_id}
    for node in nodes:
        for edge in node.get("edges", node.get("chance", [])):
            require(edge["to"] in by_id, "unknown child node")
            indegree[edge["to"]] += 1
    require(indegree[root] == 0 and all(v == 1 for k, v in indegree.items() if k != root),
            "directed graph is not a rooted tree")
    seen, descendants = set(), {}

    def visit(ident, history):
        require(ident not in seen, "tree cycle or repeated child")
        seen.add(ident)
        node = by_id[ident]
        descendants[ident] = {ident}
        if "edges" in node:
            who, current = node["player"], info[node["info"]]
            require(all(old != current["id"] for old, action in history[who]), "absentminded information set")
            if current["own_history"] is None:
                current["own_history"] = [list(x) for x in history[who]]
            require(current["own_history"] == [list(x) for x in history[who]], "imperfect recall")
            for edge in node["edges"]:
                next_history = [list(history[0]), list(history[1])]
                next_history[who].append((node["info"], edge["action"]))
                visit(edge["to"], next_history)
                descendants[ident] |= descendants[edge["to"]]
        elif "chance" in node:
            for edge in node["chance"]:
                visit(edge["to"], history)
                descendants[ident] |= descendants[edge["to"]]

    visit(root, [[], []])
    require(len(seen) == len(nodes), "unreachable node in raw tree")
    records = list(info.values())
    owned = [[r for r in records if r["player"] == who] for who in (0, 1)]
    full = [[list(x) for x in itertools.product(*(r["actions"] for r in side))] for side in owned]
    maps = [[dict(zip([r["id"] for r in owned[who]], plan)) for plan in full[who]] for who in (0, 1)]
    keys, classes, to_reduced = [[], []], [[], []], [[], []]
    for who in (0, 1):
        class_keys = []
        for index, choices in enumerate(maps[who]):
            key = [[r["id"], choices[r["id"]]] for r in owned[who]
                   if all(choices[h] == action for h, action in r["own_history"])]
            keys[who].append(key)
            if key not in class_keys:
                class_keys.append(key)
                classes[who].append([])
            group = class_keys.index(key)
            classes[who][group].append(index)
            to_reduced[who].append(group)
    terminals = [node["id"] for node in nodes if "payoffs" in node]
    terminal_index = {ident: i for i, ident in enumerate(terminals)}

    def distribution(start, choices):
        result = [Q(0)] * len(terminals)

        def walk(ident, probability):
            node = by_id[ident]
            if "payoffs" in node:
                result[terminal_index[ident]] += probability
            elif "chance" in node:
                for edge in node["chance"]:
                    walk(edge["to"], probability * raw_rational(edge["prob"]))
            else:
                action = choices[node["player"]][node["info"]]
                edge = next(e for e in node["edges"] if e["action"] == action)
                walk(edge["to"], probability)
        walk(start, Q(1))
        return result

    payoffs = [[raw_rational(by_id[t]["payoffs"][who]) for t in terminals] for who in (0, 1)]
    distributions = [[distribution(root, [maps[0][row[0]], maps[1][column[0]]])
                      for column in classes[1]] for row in classes[0]]
    normal = {"players": p,
              "strategies": [["r" + str(i) for i in range(len(classes[0]))],
                             ["c" + str(j) for j in range(len(classes[1]))]],
              "A": [[dot(v, payoffs[0]) for v in row] for row in distributions],
              "B": [[dot(v, payoffs[1]) for v in row] for row in distributions]}
    roots = []
    for node in nodes:
        if "payoffs" in node and node["id"] != root:
            continue
        if "info" in node and len(info[node["info"]]["nodes"]) != 1:
            continue
        subtree = descendants[node["id"]]
        if all(not (set(r["nodes"]) & subtree) or set(r["nodes"]) <= subtree for r in records):
            roots.append(node["id"])
    require(root in roots, "whole tree is not an information-closed subgame")
    reduction = {"information_sets": records, "full_plans": full, "realization_keys": keys,
                 "classes": classes, "full_to_reduced": to_reduced, "terminals": terminals,
                 "terminal_distributions": distributions, "subgame_roots": roots}
    subgames, restrictions = [], []
    for start in roots:
        local_info = [r for r in records if set(r["nodes"]) <= descendants[start]]
        local_owned = [[r for r in local_info if r["player"] == who] for who in (0, 1)]
        local_plans = [[list(x) for x in itertools.product(*(r["actions"] for r in side))]
                       for side in local_owned]
        local_maps = [[dict(zip([r["id"] for r in local_owned[who]], plan))
                       for plan in local_plans[who]] for who in (0, 1)]
        d = [[distribution(start, [a, b]) for b in local_maps[1]] for a in local_maps[0]]
        A = [[dot(v, payoffs[0]) for v in row] for row in d]
        B = [[dot(v, payoffs[1]) for v in row] for row in d]
        pure = pure_nash(A, B)
        subgames.append({"root": start, "information_sets": [r["id"] for r in local_info],
                         "full_plans": local_plans, "A": A, "B": B, "pure": pure})
        projections = [[local_plans[who].index([choices[r["id"]] for r in local_owned[who]])
                        for choices in maps[who]] for who in (0, 1)]
        restrictions.append((projections, pure))
    pure_full = [[i, j] for i in range(len(full[0])) for j in range(len(full[1]))
                 if all([restriction[0][i], restriction[1][j]] in pure
                        for restriction, pure in restrictions)]
    pure_reduced = [list(pair) for pair in sorted({(to_reduced[0][i], to_reduced[1][j])
                                                  for i, j in pure_full})]
    perfect = all(len(r["nodes"]) == 1 for r in records)
    backward = None
    if perfect:
        optimal_profiles = []
        for i, j in itertools.product(range(len(full[0])), range(len(full[1]))):
            choices = [maps[0][i], maps[1][j]]
            continuation = {}

            def utility(ident):
                if ident not in continuation:
                    d = distribution(ident, choices)
                    continuation[ident] = [dot(d, payoffs[who]) for who in (0, 1)]
                return continuation[ident]
            valid = True
            for node in nodes:
                if "edges" in node:
                    who = node["player"]
                    child_values = {edge["action"]: utility(edge["to"])[who] for edge in node["edges"]}
                    if child_values[choices[who][node["info"]]] != max(child_values.values()):
                        valid = False
                        break
            if valid:
                optimal_profiles.append([i, j])
        require(optimal_profiles == pure_full, "independent backward-induction/SPE disagreement")
        backward = {"pure_full": optimal_profiles}
    all_nash_spe = len(roots) == 1
    spe = {"pure_full": pure_full, "pure_reduced": pure_reduced, "subgames": subgames,
           "perfect_information": perfect, "backward_induction": backward,
           "all_nash_certified_spe": all_nash_spe,
           "mixed_scope": "all Nash equilibria are SPE because there are no proper nonterminal subgames"
                          if all_nash_spe else "complete pure SPE; mixed SPE not enumerated"}
    return normal, reduction, spe


def determinant_polynomial(rows):
    if len(rows) == 1:
        return list(rows[0][0])
    total = [Q(0)]
    for j, coefficient in enumerate(rows[0]):
        minor = [[row[k] for k in range(len(rows)) if k != j] for row in rows[1:]]
        term = pmul(coefficient, determinant_polynomial(minor))
        total = padd(total, pneg(term) if j % 2 else term)
    return trim(total)


def projection(A, B):
    m, n = len(A), len(A[0])
    polynomials = set()
    for matrix in (B, [list(x) for x in zip(*A)]):
        for own in subsets(len(matrix)):
            d = len(own)
            for pivot in range(len(matrix[0])):
                rows = [[[Q(1)]] * d]
                rows += [[[v] for v in basis(d, i)] for i in range(d)]
                rows += [[padd(matrix[i][pivot], pneg(matrix[i][k])) for i in own]
                         for k in range(len(matrix[0])) if k != pivot]
                for selected in itertools.combinations(rows, d):
                    polynomial = determinant_polynomial(selected)
                    if len(polynomial) > 1:
                        squarefree = pdiv(polynomial, pgcd(polynomial, derivative(polynomial)))[0]
                        monic = tuple(x / squarefree[-1] for x in squarefree)
                        polynomials.add(monic)
    return [list(p) for p in sorted(polynomials)]


def parse_polynomial(value):
    require(type(value) is list and value, "polynomial coefficient array must be nonempty")
    return trim([raw_rational(c) for c in value])


def family_input(spec):
    p, s = players(spec), strategy_labels(spec)
    raw = spec.get("segments")
    require(type(raw) is list and raw, "family must have polynomial segments")
    segments = []
    for value in raw:
        require(type(value) is dict and set(value) == {"lo", "hi", "A", "B"}, "invalid segment record")
        lo, hi = raw_rational(value["lo"]), raw_rational(value["hi"])
        require(lo < hi, "segment endpoints must increase")
        A = matrix(value["A"], len(s[0]), len(s[1]), parse_polynomial)
        B = matrix(value["B"], len(s[0]), len(s[1]), parse_polynomial)
        if segments:
            previous = segments[-1]
            require(previous["hi"] == lo, "family has a gap or overlapping segments")
            for name, current in (("A", A), ("B", B)):
                require(all(peval(a, lo) == peval(b, lo)
                            for a, b in zip(sum(previous[name], []), sum(current, []))),
                        "family is discontinuous at a rational knot")
        segments.append({"lo": lo, "hi": hi, "A": A, "B": B})
    return p, s, segments


def signature(solution):
    n = solution["nash"]
    return {"support_pairs": n["support_pairs"], "cardinality": n["cardinality"],
            "pure": n["pure"], "dimensions": [cell["dimension"] for cell in n["cells"]]}


def verify_family(document):
    require(set(document) == {"schema", "input", "projection", "observables", "points", "intervals", "sigma"},
            "parameter report has missing or extra fields")
    require(type(document["input"]) is dict and document["input"].get("kind") == "family",
            "strata report requires family input")
    p, s, segments = family_input(document["input"])
    expected_projection = [{"segment": i, "polynomials": projection(seg["A"], seg["B"])}
                           for i, seg in enumerate(segments)]
    compare(document["projection"], expected_projection, "projection")
    compare(document["observables"], ["positive_support_pairs", "cardinality", "pure_equilibria",
                                      "support_cell_dimensions"], "observables")
    require(type(document["points"]) is list and len(document["points"]) >= 2,
            "parameter report needs both endpoints")
    points = []
    for row in document["points"]:
        require(type(row) is dict and set(row) == {"t", "signature", "normal", "solution"},
                "invalid parameter-point record")
        point = scalar(row["t"])
        require(not isinstance(point, Algebraic) or point.coefficients == (Q(0), Q(1)),
                "algebraic parameter thresholds require the canonical field generator")
        points.append(point)
    require(points[0] == segments[0]["lo"] and points[-1] == segments[-1]["hi"],
            "parameter-domain endpoints omitted or changed")
    require(all(a < b for a, b in zip(points, points[1:])), "parameter points are not strictly ordered")
    knots = [segments[0]["lo"]] + [seg["hi"] for seg in segments]
    require(all(any(t == knot for t in points) for knot in knots), "rational segment knot omitted")
    for t in points:
        if not any(t == knot for knot in knots):
            require(any(seg["lo"] < t < seg["hi"] and
                        any(peval(poly, t) == 0 for poly in expected_projection[i]["polynomials"])
                        for i, seg in enumerate(segments)), "spurious nonprojection parameter point")
    for i, seg in enumerate(segments):
        in_segment = [t for t in points if seg["lo"] <= t <= seg["hi"]]
        for poly in expected_projection[i]["polynomials"]:
            for a, b in zip(in_segment, in_segment[1:]):
                require(roots_open(poly, a, b) == 0, "omitted projection root in parameter cell")

    def evaluate(t):
        seg = next(seg for seg in segments if seg["lo"] <= t <= seg["hi"])
        normal = {"players": p, "strategies": s,
                  "A": [[peval(poly, t) for poly in row] for row in seg["A"]],
                  "B": [[peval(poly, t) for poly in row] for row in seg["B"]]}
        solution = solve_game(normal)
        return normal, solution, signature(solution)

    point_signatures = []
    for row, t in zip(document["points"], points):
        normal, solution, sig = evaluate(t)
        compare(row["normal"], normal, "point.normal")
        compare(row["solution"], solution, "point.solution")
        compare(row["signature"], sig, "point.signature")
        point_signatures.append(sig)
    intervals = document["intervals"]
    require(type(intervals) is list and len(intervals) == len(points) - 1,
            "parameter intervals do not partition the domain")
    interval_signatures = []
    for i, row in enumerate(intervals):
        require(type(row) is dict and set(row) == {"left", "right", "sample", "signature", "normal", "solution"},
                "invalid interval record")
        compare(row["left"], points[i], "interval.left")
        compare(row["right"], points[i + 1], "interval.right")
        sample = rational(row["sample"])
        require(points[i] < sample < points[i + 1], "interval sample is not strictly between endpoints")
        normal, solution, sig = evaluate(sample)
        compare(row["normal"], normal, "interval.normal")
        compare(row["solution"], solution, "interval.solution")
        compare(row["signature"], sig, "interval.signature")
        interval_signatures.append(sig)
    sigma = [t for i, t in enumerate(points)
             if (i > 0 and point_signatures[i] != interval_signatures[i - 1]) or
                (i < len(intervals) and point_signatures[i] != interval_signatures[i])]
    compare(document["sigma"], sigma, "sigma")
    return {"accepted": True, "schema": "q66/strata1", "points": len(points),
            "intervals": len(intervals), "bifurcations": len(sigma)}


def no_floats(value):
    require(type(value) is not float, "floating-point values are forbidden")
    if type(value) is dict:
        for x in value.values():
            no_floats(x)
    elif type(value) is list:
        for x in value:
            no_floats(x)


def check(document):
    require(type(document) is dict, "certificate must be a record")
    for name, value in document.items():
        if name != "input":
            no_floats(value)
    if document.get("schema") == "q66/strata1":
        return verify_family(document)
    require(document.get("schema") == "q66/1", "unknown certificate schema")
    require(set(document) == {"schema", "input", "normal", "reduction", "nash", "ce",
                              "envelopes", "domination", "welfare", "spe"},
            "fixed-game report has missing or extra fields")
    spec = document["input"]
    require(type(spec) is dict, "raw input must be a record")
    if spec.get("kind") == "normal":
        normal, reduction, spe = normal_input(spec), None, None
    elif spec.get("kind") == "tree":
        normal, reduction, spe = tree_input(spec)
    else:
        raise ValueError("unsupported raw game kind; exact fixed-game contract is two-player normal/tree")
    compare(document["normal"], normal, "normal")
    compare(document["reduction"], reduction, "reduction")
    compare(document["spe"], spe, "spe")
    solution = solve_game(normal)
    for name, expected in solution.items():
        compare(document[name], expected, name)
    return {"accepted": True, "schema": "q66/1",
            "nash_cardinality": solution["nash"]["cardinality"],
            "ce_vertices": len(solution["ce"]["vertices"])}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate")
    args = parser.parse_args()
    try:
        with open(args.certificate, encoding="utf-8") as stream:
            document = json.load(stream, object_pairs_hook=unique_keys)
        result = check(document)
    except (ValueError, TypeError, KeyError, IndexError, OSError, ZeroDivisionError) as error:
        print(json.dumps({"accepted": False, "error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
