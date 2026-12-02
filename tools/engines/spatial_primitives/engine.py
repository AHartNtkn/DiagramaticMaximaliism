#!/usr/bin/env python3
"""Exact synthesis. No sibling imports; certificates are checked by a separate process."""
import json
import re
import sys
from fractions import Fraction
from itertools import combinations, permutations, product
from math import isqrt
from pathlib import Path


def need(value, message):
    if not value:
        raise ValueError(message)


def keys(value, required, optional=()):
    need(type(value) is dict, "expected record")
    need(set(required) <= set(value) <= set(required) | set(optional), "wrong record fields")


def nat(value, minimum=0):
    need(type(value) is int and value >= minimum, "invalid integer")
    return value


def json_pairs(items):
    answer = {}
    for key, value in items:
        need(key not in answer, "duplicate JSON key")
        answer[key] = value
    return answer


def no_float(value):
    raise ValueError("floating-point and nonfinite JSON numbers are forbidden")


class Arithmetic:
    def __init__(self, specification):
        self.p = 0 if specification == "Q" else nat(specification, 2)
        need(not self.p or all(self.p % k for k in range(2, isqrt(self.p)+1)), "nonprime field")

    def read(self, x):
        if self.p:
            need(type(x) is int, "finite-field scalar must be integer")
            return x % self.p
        need(type(x) in (int, str), "invalid rational")
        need(type(x) is int or re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", x),
             "invalid rational syntax")
        return Fraction(x)

    def q(self, x):
        return x % self.p if self.p else Fraction(x)

    def quotient(self, x, y):
        need(y != 0, "zero denominator")
        return x * pow(y, -1, self.p) % self.p if self.p else x/y

    def encode(self, x):
        return int(x % self.p) if self.p else str(x)

    def array(self, value):
        if type(value) is list:
            return [self.array(x) for x in value]
        return self.encode(value)


def plus(f, x, y):
    return [f.q(a+b) for a, b in zip(x, y)]


def minus(f, x, y):
    return [f.q(a-b) for a, b in zip(x, y)]


def times(f, a, x):
    return [f.q(a*b) for b in x]


def linear(f, matrix, x):
    return [f.q(sum(a*b for a, b in zip(row, x))) for row in matrix]


def cross(f, x, y):
    return [f.q(x[1]*y[2]-x[2]*y[1]), f.q(x[2]*y[0]-x[0]*y[2]),
            f.q(x[0]*y[1]-x[1]*y[0])]


def det(f, x, y, z):
    return f.q(sum(a*b for a, b in zip(x, cross(f, y, z))))


def projective(f, x):
    a = next((a for a in x if a != 0), None)
    need(a is not None, "zero projective vector")
    return tuple(f.quotient(b, a) for b in x)


def rref(f, matrix, columns):
    a = [[f.q(x) for x in row] for row in matrix]
    pivots = []
    row = 0
    for col in range(columns):
        pivot = next((j for j in range(row, len(a)) if a[j][col] != 0), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        divisor = a[row][col]
        a[row] = [f.quotient(v, divisor) for v in a[row]]
        for j in range(len(a)):
            if j != row and a[j][col] != 0:
                ratio = a[j][col]
                a[j] = [f.q(x-ratio*y) for x, y in zip(a[j], a[row])]
        pivots.append(col)
        row += 1
        if row == len(a):
            break
    return a, pivots


def kernel(f, matrix, columns):
    a, pivots = rref(f, matrix, columns)
    free = [j for j in range(columns) if j not in pivots]
    answer = []
    for col in free:
        vector = [f.q(0) for _ in range(columns)]
        vector[col] = f.q(1)
        for j, pivot in enumerate(pivots):
            vector[pivot] = f.q(-a[j][col])
        answer.append(vector)
    return answer


def solve_linear(f, a, b, columns):
    aug, pivots = rref(f, [row+[value] for row, value in zip(a, b)], columns)
    need(not any(all(x == 0 for x in row[:columns]) and row[columns] != 0 for row in aug),
         "internal inconsistent linear problem")
    result = [f.q(0) for _ in range(columns)]
    for row, pivot in zip(aug, pivots):
        result[pivot] = row[-1]
    return result


def row_dual(f, rows, vector):
    transpose = [[row[j] for row in rows] for j in range(len(vector))]
    return solve_linear(f, transpose, vector, len(rows))


def scalar_fixed(instance, f, alpha, beta):
    n, op = instance["size"], instance["op"]
    rows = []
    for i, j in product(range(n), repeat=2):
        row = [f.q(0) for _ in range(n+1)]
        row[op[i][j]] += 1
        row[i] -= alpha
        row[j] -= beta
        row[-1] -= 1
        rows.append([f.q(x) for x in row])
    null = kernel(f, rows, n+1)
    vectors = [[basis[i] for basis in null] for i in range(n+1)]
    for i, j in combinations(range(n), 2):
        if vectors[i] == vectors[j]:
            difference = [f.q(0) for _ in range(n+1)]
            difference[i], difference[j] = f.q(1), f.q(-1)
            return {"kind": "scalar_collision", "pair": [i, j],
                    "dual": f.array(row_dual(f, rows, difference))}
    if not null:
        # Only possible for a singleton; the zero assignment realizes it.
        vectors = [[f.q(0)] for _ in range(n+1)]
    elif not f.p:
        # A finite union of proper rational hyperplanes cannot exhaust Q^r.
        t = 0
        while True:
            weights = [Fraction(t**j) for j in range(len(null))]
            trial = [[sum(a*b for a, b in zip(row, weights))] for row in vectors]
            if len({tuple(row) for row in trial[:n]}) == n:
                vectors = trial
                break
            t += 1
    return {"kind": "realization", "coordinates": f.array(vectors[:n]),
            "parameters": {"alpha": f.encode(alpha), "beta": f.encode(beta),
                           "c": f.array(vectors[-1])}}


def medial_witness(op):
    n = len(op)
    for x, y, z, w in product(range(n), repeat=4):
        if op[op[x][y]][op[z][w]] != op[op[x][z]][op[y][w]]:
            return {"kind": "law", "law": "medial", "tuple": [x, y, z, w]}
    return None


def kei_witness(op):
    n = len(op)
    for x in range(n):
        if op[x][x] != x:
            return {"kind": "law", "law": "idempotence", "tuple": [x]}
    for x, y in product(range(n), repeat=2):
        if op[x][op[x][y]] != y:
            return {"kind": "law", "law": "involutivity", "tuple": [x, y]}
    for x, y, z in product(range(n), repeat=3):
        if op[x][op[y][z]] != op[op[x][y]][op[x][z]]:
            return {"kind": "law", "law": "left_distributivity", "tuple": [x, y, z]}
    return None


def scalar_synthesis(instance, target, f):
    failed_law = medial_witness(instance["op"])
    if failed_law is not None:
        return failed_law
    if target["coefficients"] is not None:
        alpha, beta = [f.read(v) for v in target["coefficients"]]
        if (not f.p and alpha == beta == Fraction(1,2) and instance["size"] > 1
                and all(instance["op"][i][i] == i for i in range(instance["size"]))):
            return {"kind": "finite_midpoint", "pair": [0, 1]}
        return scalar_fixed(instance, f, alpha, beta)
    candidates = product(range(f.p), repeat=2) if f.p else [
        (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
    branches = []
    for a, b in candidates:
        alpha, beta = f.q(a), f.q(b)
        result = scalar_fixed(instance, f, alpha, beta)
        if result["kind"] == "realization":
            return result
        branches.append({"coefficients": [f.encode(alpha), f.encode(beta)],
                         "pair": result["pair"], "dual": result["dual"]})
    return {"kind": "scalar_exhaustion", "branches": branches}


def matrix_synthesis(instance, target, f):
    op, n = instance["op"], instance["size"]
    if target["commuting"]:
        failed_law = medial_witness(op)
        if failed_law is not None:
            return failed_law
    k = n-1
    if n == 1:
        zero = f.encode(f.q(0))
        return {"kind": "realization", "coordinates": [[zero]],
                "parameters": {"A": [[zero]], "B": [[zero]], "c": [zero]}}
    basis = [[f.q(int(i == j+1)) for j in range(k)] for i in range(n)]
    acols = [minus(f, basis[op[i][0]], basis[op[0][0]]) for i in range(1, n)]
    bcols = [minus(f, basis[op[0][i]], basis[op[0][0]]) for i in range(1, n)]
    a = [list(row) for row in zip(*acols)]
    b = [list(row) for row in zip(*bcols)]
    rows, steps, independent = [], [], []

    def append(row, step):
        prior_rank = len(independent)
        rows.append(row)
        steps.append(step)
        if len(rref(f, [rows[j] for j in independent]+[row], k)[1]) > prior_rank:
            independent.append(len(rows)-1)

    for i, j in product(range(n), repeat=2):
        row = plus(f, minus(f, minus(f, basis[op[i][j]], basis[op[i][0]]),
                                 basis[op[0][j]]), basis[op[0][0]])
        append(row, {"kind": "mixed", "pair": [i, j]})
    if target["commuting"]:
        for i in range(1, n):
            append(minus(f, linear(f, a, linear(f, b, basis[i])),
                         linear(f, b, linear(f, a, basis[i]))),
                   {"kind": "commutator", "index": i})
    cursor = 0
    while cursor < len(independent):
        source = independent[cursor]
        for operator, matrix in (("A", a), ("B", b)):
            append(linear(f, matrix, rows[source]),
                   {"kind": "image", "operator": operator, "source": source})
        cursor += 1
    reduced, pivots = rref(f, [rows[i] for i in independent], k)
    free = [j for j in range(k) if j not in pivots]

    def quotient(vector):
        v = list(vector)
        for row, pivot in zip(reduced, pivots):
            v = [f.q(x-v[pivot]*y) for x, y in zip(v, row)]
        return [v[j] for j in free]

    coordinates = [quotient(vector) for vector in basis]
    for i, j in combinations(range(n), 2):
        if coordinates[i] == coordinates[j]:
            return {"kind": "matrix_collapse", "pair": [i, j], "steps": steps,
                    "dual": f.array(row_dual(f, rows, minus(f, basis[i], basis[j])))}
    aqcols = [quotient(linear(f, a, basis[j+1])) for j in free]
    bqcols = [quotient(linear(f, b, basis[j+1])) for j in free]
    aq = [list(row) for row in zip(*aqcols)]
    bq = [list(row) for row in zip(*bqcols)]
    return {"kind": "realization", "coordinates": f.array(coordinates),
            "parameters": {"A": f.array(aq), "B": f.array(bq),
                           "c": f.array(quotient(basis[op[0][0]]))}}


def standard_lattice(shape):
    order = [[i == j or i == 0 or j == 4 or (shape == "N5" and i == 1 and j == 2)
              for j in range(5)] for i in range(5)]
    low, high = [], []
    for i in range(5):
        lr, hr = [], []
        for j in range(5):
            lower = [x for x in range(5) if order[x][i] and order[x][j]]
            upper = [x for x in range(5) if order[i][x] and order[j][x]]
            lr.append(next(x for x in lower if all(order[y][x] for y in lower)))
            hr.append(next(x for x in upper if all(order[x][y] for y in upper)))
        low.append(lr)
        high.append(hr)
    return low, high


def lattice_synthesis(instance, f):
    n, meet, join = instance["size"], instance["meet"], instance["join"]
    leq = lambda a, b: meet[a][b] == a
    distributed = all(meet[a][join[b][c]] == join[meet[a][b]][meet[a][c]]
                      for a, b, c in product(range(n), repeat=3))
    if not distributed:
        for shape in ("M3", "N5"):
            low, high = standard_lattice(shape)
            for bottom in range(n):
                for top in range(n):
                    if bottom == top or not leq(bottom, top):
                        continue
                    between = [x for x in range(n) if x not in (bottom, top)
                               and leq(bottom, x) and leq(x, top)]
                    for middle in permutations(between, 3):
                        chosen = (bottom,)+middle+(top,)
                        if all(meet[chosen[i]][chosen[j]] == chosen[low[i][j]]
                               and join[chosen[i]][chosen[j]] == chosen[high[i][j]]
                               for i, j in product(range(5), repeat=2)):
                            return {"kind": "sublattice", "shape": shape, "elements": list(chosen)}
        raise ValueError("internal failure: finite nondistributive lattice has no forbidden sublattice")
    bottom = next(x for x in range(n) if all(leq(x, y) for y in range(n)))
    ji = [a for a in range(n) if a != bottom and not any(join[b][c] == a
          for b in range(n) for c in range(n) if b != a and c != a)]
    adjacency = {a: [b for b in ji if a != b and leq(a, b)] for a in ji}
    right_match = {}

    def augment(a, seen):
        for b in adjacency[a]:
            if b in seen:
                continue
            seen.add(b)
            if b not in right_match or augment(right_match[b], seen):
                right_match[b] = a
                return True
        return False

    for a in ji:
        augment(a, set())
    left_match = {a: b for b, a in right_match.items()}
    chains = []
    for a in ji:
        if a not in right_match:
            chain = [a]
            while chain[-1] in left_match:
                chain.append(left_match[chain[-1]])
            chains.append(chain)
    # Konig alternating reachability yields a maximum antichain in the poset.
    zl = {a for a in ji if a not in left_match}
    zr = set()
    queue = list(sorted(zl))
    cursor = 0
    while cursor < len(queue):
        a = queue[cursor]
        for b in adjacency[a]:
            if left_match.get(a) == b or b in zr:
                continue
            zr.add(b)
            if b in right_match and right_match[b] not in zl:
                zl.add(right_match[b])
                queue.append(right_match[b])
        cursor += 1
    anti = [a for a in ji if a in zl and a not in zr]
    need(len(anti) == len(chains), "internal chain-antichain mismatch")
    coordinates = [[sum(leq(p, x) for p in chain) for chain in chains] for x in range(n)]
    if not chains:
        coordinates = [[0] for _ in range(n)]
    return {"kind": "realization", "coordinates": f.array(coordinates), "parameters": {},
            "optimality": {"join_irreducibles": ji, "chains": chains, "antichain": anti}}


def pattern(kind):
    if kind == "fano":
        bits = [4, 2, 1, 6, 5, 3, 7]
        return 7, {t for t in combinations(range(7), 3) if bits[t[0]] ^ bits[t[1]] ^ bits[t[2]] == 0}
    return 9, {(0,1,2), (3,4,5), (0,4,6), (1,3,6),
               (0,5,7), (2,3,7), (1,5,8), (2,4,8)}


def find_pattern(instance, kind):
    count, zero = pattern(kind)
    n = instance["size"]
    if n < count:
        return None
    actual = {tuple(t) for t in instance["collinear"]}
    assignment = []

    def visit():
        index = len(assignment)
        if index == count:
            return list(assignment)
        for value in range(n):
            if value in assignment:
                continue
            if all(((i, j, index) in zero) ==
                   (tuple(sorted((assignment[i], assignment[j], value))) in actual)
                   for i, j in combinations(range(index), 2)):
                assignment.append(value)
                found = visit()
                if found is not None:
                    return found
                assignment.pop()
        return None
    return visit()


def finite_incidence(instance, f):
    n, p = instance["size"], f.p
    if n > p*p+p+1:
        return {"kind": "projective_capacity"}
    zero = {tuple(t) for t in instance["collinear"]}
    points = [(1, a, b) for a, b in product(range(p), repeat=2)]
    points += [(0, 1, a) for a in range(p)] + [(0, 0, 1)]
    independent = next((t for t in combinations(range(n), 3) if t not in zero), None)
    if independent is None:
        if n > p+1:
            return {"kind": "finite_projective_exhaustion"}
        values = [(1, a, 0) for a in range(p)]+[(0, 1, 0)]
        return {"kind": "realization", "coordinates": [list(x) for x in values[:n]], "parameters": {}}
    assignment = {independent[0]: (1,0,0), independent[1]: (0,1,0), independent[2]: (0,0,1)}
    order = [i for i in range(n) if i not in assignment]

    def visit(cursor):
        if cursor == len(order):
            return [list(assignment[i]) for i in range(n)]
        i = order[cursor]
        for value in points:
            if value in assignment.values():
                continue
            if all((det(f, assignment[a], assignment[b], value) == 0) ==
                   (tuple(sorted((a,b,i))) in zero)
                   for a, b in combinations(sorted(assignment), 2)):
                assignment[i] = value
                found = visit(cursor+1)
                if found is not None:
                    return found
                del assignment[i]
        return None
    coordinates = visit(0)
    return ({"kind": "realization", "coordinates": coordinates, "parameters": {}}
            if coordinates is not None else {"kind": "finite_projective_exhaustion"})


def verify_hint(instance, target, hint, f):
    keys(hint, ("kind", "coordinates", "parameters"))
    need(hint["kind"] == "realization", "hint must propose a realization")
    need(type(hint["coordinates"]) is list and len(hint["coordinates"]) == instance["size"],
         "wrong coordinate count")
    raw = hint["coordinates"]
    need(raw and type(raw[0]) is list and len(raw[0]) >= 1, "empty coordinates")
    d = len(raw[0])
    need(all(type(row) is list and len(row) == d for row in raw), "ragged coordinates")
    coords = [[f.read(x) for x in row] for row in raw]
    primitive, params = target["primitive"], hint["parameters"]
    is_projective = primitive in ("incidence", "hyperplane_reflection")
    normalized = [projective(f, row) if is_projective else tuple(row) for row in coords]
    need(len(set(normalized)) == len(coords), "noninjective candidate")
    if primitive == "incidence":
        keys(params, ())
        need(d == 3, "incidence coordinate length must be 3")
        zero = {tuple(t) for t in instance["collinear"]}
        need(all((det(f, coords[a], coords[b], coords[c]) == 0) == ((a,b,c) in zero)
                 for a,b,c in combinations(range(len(coords)),3)), "candidate incidence mismatch")
    elif primitive == "hyperplane_reflection":
        keys(params, ())
        def inner(x, y):
            return f.q(sum(a*b for a, b in zip(x,y)))
        need(all(inner(x,x) != 0 for x in coords), "isotropic candidate normal")
        for i, j in product(range(len(coords)), repeat=2):
            factor = f.quotient(f.q(2*inner(coords[i],coords[j])), inner(coords[i],coords[i]))
            value = minus(f, coords[j], times(f, factor, coords[i]))
            need(projective(f,value) == normalized[instance["op"][i][j]], "candidate reflection mismatch")
    else:
        raise ValueError("hints are used only for incidence and hyperplane-reflection witnesses")
    return {"kind": "realization", "coordinates": f.array(coords), "parameters": {}}


def validate_request(request):
    keys(request, ("schema", "instance", "target"), ("hint",))
    need(request["schema"] == "q92.request/1", "wrong request schema")
    s, t = request["instance"], request["target"]
    need(type(s) is dict and type(t) is dict, "instance and target must be records")
    n = nat(s.get("size"), 1)
    typ = s.get("type")
    if typ == "algebra":
        keys(s, ("type", "size", "op"))
        names = ("op",)
    elif typ == "lattice":
        keys(s, ("type", "size", "meet", "join"))
        names = ("meet", "join")
    elif typ == "incidence":
        keys(s, ("type", "size", "collinear"))
        names = ()
        need(type(s["collinear"]) is list, "invalid incidence list")
        seen = []
        for triple in s["collinear"]:
            need(type(triple) is list and len(triple) == 3, "invalid triple")
            need(all(type(x) is int and 0 <= x < n for x in triple), "invalid point index")
            need(triple[0] < triple[1] < triple[2], "nonincreasing incidence triple")
            seen.append(tuple(triple))
        need(seen == sorted(set(seen)), "incidence list must be sorted and unique")
    else:
        raise ValueError("unknown instance type")
    for name in names:
        matrix = s[name]
        need(type(matrix) is list and len(matrix) == n, "table row count mismatch")
        for row in matrix:
            need(type(row) is list and len(row) == n, "table column count mismatch")
            need(all(type(x) is int and 0 <= x < n for x in row), "invalid table index")
    if typ == "lattice":
        m, j = s["meet"], s["join"]
        need(all(m[a][a] == a and j[a][a] == a for a in range(n)), "lattice idempotence")
        need(all(m[a][b] == m[b][a] and j[a][b] == j[b][a]
                 and m[a][j[a][b]] == a and j[a][m[a][b]] == a
                 for a,b in product(range(n),repeat=2)), "lattice commutativity/absorption")
        need(all(m[m[a][b]][c] == m[a][m[b][c]] and j[j[a][b]][c] == j[a][j[b][c]]
                 for a,b,c in product(range(n),repeat=3)), "lattice associativity")
    primitive = t.get("primitive")
    extras = {"scalar_affine": ("coefficients",), "matrix_affine": ("commuting",),
              "point_reflection": (), "hyperplane_reflection": (), "minmax": (), "incidence": ()}
    need(primitive in extras, "unknown primitive")
    keys(t, ("primitive", "field") + extras[primitive])
    f = Arithmetic(t["field"])
    expected = "lattice" if primitive == "minmax" else "incidence" if primitive == "incidence" else "algebra"
    need(typ == expected, "signature mismatch")
    if primitive == "scalar_affine" and t["coefficients"] is not None:
        need(type(t["coefficients"]) is list and len(t["coefficients"]) == 2, "invalid coefficients")
        for value in t["coefficients"]:
            f.read(value)
    if primitive == "matrix_affine":
        need(type(t["commuting"]) is bool, "invalid commuting flag")
    if primitive == "minmax":
        need(not f.p, "min/max uses Q")
    if primitive == "hyperplane_reflection":
        need(f.p != 2, "orthogonal reflection requires characteristic different from 2")
    if "hint" in request:
        need(primitive in ("hyperplane_reflection", "incidence"), "unused hint is forbidden")
    return s, t, f


def synthesize(request):
    instance, target, f = validate_request(request)
    primitive, n = target["primitive"], instance["size"]
    if "hint" in request:
        certificate = verify_hint(instance, target, request["hint"], f)
    elif primitive == "scalar_affine":
        certificate = scalar_synthesis(instance, target, f)
    elif primitive == "matrix_affine":
        certificate = matrix_synthesis(instance, target, f)
    elif primitive == "minmax":
        certificate = lattice_synthesis(instance, f)
    elif primitive == "point_reflection":
        certificate = kei_witness(instance["op"])
        if certificate is None:
            if n > 1 and not f.p:
                certificate = {"kind": "finite_point_reflection", "pair": [0, 1]}
            else:
                certificate = scalar_fixed(instance, f, f.q(2), f.q(-1))
                if certificate["kind"] == "realization":
                    need(all(f.read(x) == 0 for x in certificate["parameters"]["c"]),
                         "idempotent reflection table did not force zero translation")
                    certificate["parameters"] = {}
    elif primitive == "hyperplane_reflection":
        certificate = kei_witness(instance["op"])
        if certificate is None and n == 1:
            certificate = {"kind": "realization", "coordinates": [[f.encode(f.q(1))]],
                           "parameters": {}}
    else:
        certificate = None
        for kind in ("fano", "non_pappus"):
            if kind == "fano" and f.p == 2:
                continue
            witness = find_pattern(instance, kind)
            if witness is not None:
                certificate = {"kind": kind, "points": witness}
                break
        if certificate is None and f.p:
            certificate = finite_incidence(instance, f)
    if certificate is None:
        return {"schema": "q92.result/1", "status": "unknown",
                "reason": "No complete recognition method applies; supply an exact candidate for verification.",
                "request": request}
    return {"schema": "q92.certificate/1", "instance": instance,
            "target": target, "certificate": certificate}


def main():
    sys.set_int_max_str_digits(0)
    try:
        need(len(sys.argv) <= 2, "usage: python3 -I engine.py [request.json]")
        text = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) == 2 else sys.stdin.read()
        request = json.loads(text, object_pairs_hook=json_pairs,
                             parse_float=no_float, parse_constant=no_float)
        result = synthesize(request)
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, OSError) as exc:
        print(json.dumps({"schema": "q92.result/1", "status": "error", "reason": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
