#!/usr/bin/env python3
"""Independent exact certificate verifier. Python 3.12 standard library only."""
import json
import re
import sys
from fractions import Fraction
from itertools import combinations, product
from math import isqrt
from pathlib import Path


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def record(value, required, optional=()):
    require(type(value) is dict, "expected a JSON record")
    require(set(required) <= set(value), "missing fields: " + str(sorted(set(required) - set(value))))
    require(set(value) <= set(required) | set(optional),
            "unknown fields: " + str(sorted(set(value) - set(required) - set(optional))))


def integer(value, low=None, high=None):
    require(type(value) is int, "expected an integer, not a Boolean")
    require(low is None or value >= low, "integer below range")
    require(high is None or value <= high, "integer above range")
    return value


def sequence(value, length=None):
    require(type(value) is list, "expected a JSON list")
    require(length is None or len(value) == length, "wrong list length")
    return value


def unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def forbidden_number(value):
    raise Invalid("floating-point and nonfinite JSON numbers are forbidden")


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_pairs,
                      parse_float=forbidden_number, parse_constant=forbidden_number)


class Field:
    def __init__(self, specification):
        if specification == "Q":
            self.p = 0
        else:
            p = integer(specification, 2)
            require(all(p % d for d in range(2, isqrt(p) + 1)), "field modulus is not prime")
            self.p = p

    def scalar(self, value):
        if self.p:
            return integer(value) % self.p
        require(type(value) in (int, str), "invalid rational scalar")
        if type(value) is str:
            require(re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value) is not None,
                    "invalid rational syntax")
        return Fraction(value)

    def red(self, value):
        return value % self.p if self.p else Fraction(value)

    def div(self, a, b):
        require(b != 0, "division by zero")
        return a * pow(b, -1, self.p) % self.p if self.p else a / b

    def vec(self, raw, dimension=None):
        return [self.scalar(x) for x in sequence(raw, dimension)]


def add(field, a, b):
    return [field.red(x + y) for x, y in zip(a, b)]


def sub(field, a, b):
    return [field.red(x - y) for x, y in zip(a, b)]


def scale(field, c, a):
    return [field.red(c * x) for x in a]


def dot(field, a, b):
    return field.red(sum(x * y for x, y in zip(a, b)))


def mv(field, matrix, vector):
    return [dot(field, row, vector) for row in matrix]


def mm(field, a, b):
    return [[dot(field, row, col) for col in zip(*b)] for row in a]


def determinant(field, x, y, z):
    return field.red(x[0]*(y[1]*z[2]-y[2]*z[1])
                     -x[1]*(y[0]*z[2]-y[2]*z[0])
                     +x[2]*(y[0]*z[1]-y[1]*z[0]))


def line_key(field, vector):
    first = next((x for x in vector if x != 0), None)
    require(first is not None, "zero vector cannot denote a projective point")
    return tuple(field.div(x, first) for x in vector)


def table(raw, n):
    return [[integer(x, 0, n-1) for x in sequence(row, n)]
            for row in sequence(raw, n)]


def check_instance(instance):
    require(type(instance) is dict, "instance must be a record")
    kind = instance.get("type")
    n = integer(instance.get("size"), 1)
    if kind == "algebra":
        record(instance, ("type", "size", "op"))
        table(instance["op"], n)
    elif kind == "lattice":
        record(instance, ("type", "size", "meet", "join"))
        meet, join = table(instance["meet"], n), table(instance["join"], n)
        for a in range(n):
            require(meet[a][a] == a and join[a][a] == a, "lattice idempotence fails")
            for b in range(n):
                require(meet[a][b] == meet[b][a] and join[a][b] == join[b][a],
                        "lattice commutativity fails")
                require(meet[a][join[a][b]] == a and join[a][meet[a][b]] == a,
                        "lattice absorption fails")
                for c in range(n):
                    require(meet[meet[a][b]][c] == meet[a][meet[b][c]]
                            and join[join[a][b]][c] == join[a][join[b][c]],
                            "lattice associativity fails")
    elif kind == "incidence":
        record(instance, ("type", "size", "collinear"))
        triples = []
        for triple in sequence(instance["collinear"]):
            row = [integer(x, 0, n-1) for x in sequence(triple, 3)]
            require(row[0] < row[1] < row[2], "incidence triple must increase strictly")
            triples.append(tuple(row))
        require(triples == sorted(set(triples)), "incidence triples must be sorted and unique")
    else:
        raise Invalid("unknown instance type")
    return n


def check_target(target, instance):
    require(type(target) is dict, "target must be a record")
    primitive = target.get("primitive")
    extra = {"scalar_affine": ("coefficients",), "matrix_affine": ("commuting",),
             "point_reflection": (), "hyperplane_reflection": (),
             "minmax": (), "incidence": ()}
    require(primitive in extra, "unknown primitive")
    record(target, ("primitive", "field") + extra[primitive])
    field = Field(target["field"])
    expected = "lattice" if primitive == "minmax" else "incidence" if primitive == "incidence" else "algebra"
    require(instance["type"] == expected, "primitive and instance signature disagree")
    if primitive == "scalar_affine" and target["coefficients"] is not None:
        field.vec(target["coefficients"], 2)
    if primitive == "matrix_affine":
        require(type(target["commuting"]) is bool, "commuting must be Boolean")
    if primitive == "minmax":
        require(field.p == 0, "min/max target uses ordered rational coordinates")
    if primitive == "hyperplane_reflection":
        require(field.p != 2, "orthogonal reflection grammar excludes characteristic 2")
    return primitive, field


def optimal_lattice(instance, coordinates, witness):
    record(witness, ("join_irreducibles", "chains", "antichain"))
    n, meet, join = instance["size"], instance["meet"], instance["join"]
    leq = lambda a, b: meet[a][b] == a
    bottom = next(x for x in range(n) if all(leq(x, y) for y in range(n)))
    ji = [a for a in range(n) if a != bottom and not any(
        join[b][c] == a for b in range(n) for c in range(n) if b != a and c != a)]
    supplied = [integer(x, 0, n-1) for x in sequence(witness["join_irreducibles"])]
    require(supplied == ji, "incorrect join-irreducible list")
    chains = sequence(witness["chains"])
    flat = []
    for chain in chains:
        row = [integer(x, 0, n-1) for x in sequence(chain)]
        require(len(row) > 0, "empty chain")
        require(all(leq(a, b) and a != b for a, b in zip(row, row[1:])), "not a strict chain")
        flat.extend(row)
    require(sorted(flat) == ji, "chains do not partition the join-irreducibles")
    anti = [integer(x, 0, n-1) for x in sequence(witness["antichain"])]
    require(len(anti) == len(set(anti)) == len(chains), "wrong antichain size")
    require(set(anti) <= set(ji), "antichain element not join-irreducible")
    require(all(not leq(a, b) and not leq(b, a) for a, b in combinations(anti, 2)),
            "antichain has comparable elements")
    dimension = len(coordinates[0])
    require(dimension == max(1, len(chains)), "coordinates do not have the certified minimum dimension")
    return dimension


def realization(instance, target, certificate, primitive, field):
    optional = ("optimality",) if primitive == "minmax" else ()
    record(certificate, ("kind", "coordinates", "parameters"), optional)
    n = instance["size"]
    raw = sequence(certificate["coordinates"], n)
    dimension = len(sequence(raw[0]))
    require(dimension >= 1, "vector dimension must be positive")
    coordinates = [field.vec(v, dimension) for v in raw]
    projective = primitive in ("incidence", "hyperplane_reflection")
    keys = [line_key(field, v) if projective else tuple(v) for v in coordinates]
    require(len(set(keys)) == n, "coordinate map is not injective")
    params = certificate["parameters"]
    if primitive == "scalar_affine":
        record(params, ("alpha", "beta", "c"))
        alpha, beta = field.scalar(params["alpha"]), field.scalar(params["beta"])
        c = field.vec(params["c"], dimension)
        if target["coefficients"] is not None:
            require([alpha, beta] == field.vec(target["coefficients"], 2),
                    "certificate changes fixed scalar coefficients")
        def evaluate(x, y):
            return add(field, add(field, scale(field, alpha, x), scale(field, beta, y)), c)
    elif primitive == "matrix_affine":
        record(params, ("A", "B", "c"))
        a = [field.vec(row, dimension) for row in sequence(params["A"], dimension)]
        b = [field.vec(row, dimension) for row in sequence(params["B"], dimension)]
        c = field.vec(params["c"], dimension)
        require(not target["commuting"] or mm(field, a, b) == mm(field, b, a),
                "matrix parameters do not commute on the ambient vector space")
        def evaluate(x, y):
            return add(field, add(field, mv(field, a, x), mv(field, b, y)), c)
    else:
        record(params, ())
        if primitive == "point_reflection":
            def evaluate(x, y):
                return sub(field, scale(field, 2, x), y)
        elif primitive == "hyperplane_reflection":
            require(all(dot(field, x, x) != 0 for x in coordinates), "isotropic reflection normal")
            def evaluate(x, y):
                return sub(field, y, scale(field, field.div(field.red(2*dot(field, x, y)),
                                                               dot(field, x, x)), x))
    entries = 0
    triples = 0
    if instance["type"] == "algebra":
        for i, j in product(range(n), repeat=2):
            value = evaluate(coordinates[i], coordinates[j])
            key = line_key(field, value) if projective else tuple(value)
            require(key == keys[instance["op"][i][j]],
                    "operation preservation fails at " + str([i, j]))
            entries += 1
    elif primitive == "minmax":
        for i, j in product(range(n), repeat=2):
            low = tuple(min(a, b) for a, b in zip(coordinates[i], coordinates[j]))
            high = tuple(max(a, b) for a, b in zip(coordinates[i], coordinates[j]))
            require(low == keys[instance["meet"][i][j]], "minimum preservation fails")
            require(high == keys[instance["join"][i][j]], "maximum preservation fails")
            entries += 2
    else:
        require(dimension == 3, "projective plane requires three homogeneous coordinates")
        declared = {tuple(t) for t in instance["collinear"]}
        for i, j, k in combinations(range(n), 3):
            zero = determinant(field, coordinates[i], coordinates[j], coordinates[k]) == 0
            require(zero == ((i, j, k) in declared),
                    "incidence or nonincidence fails at " + str([i, j, k]))
            triples += 1
    result = {"accepted": True, "status": "realizable", "primitive": primitive,
              "dimension": dimension, "checked_operation_entries": entries,
              "checked_relation_triples": triples}
    if "optimality" in certificate:
        result["minimum_dimension"] = optimal_lattice(instance, coordinates, certificate["optimality"])
    return result


def indices(raw, length, n, distinct=False):
    values = [integer(x, 0, n-1) for x in sequence(raw, length)]
    require(not distinct or len(set(values)) == length, "witness indices must be distinct")
    return values


def law_obstruction(instance, target, cert):
    record(cert, ("kind", "law", "tuple"))
    law, primitive, n = cert["law"], target["primitive"], instance["size"]
    if law == "medial":
        require(primitive == "scalar_affine" or primitive == "point_reflection"
                or (primitive == "matrix_affine" and target["commuting"]),
                "mediality is not forced by this target")
        x, y, z, w = indices(cert["tuple"], 4, n)
        t = instance["op"]
        left, right = t[t[x][y]][t[z][w]], t[t[x][z]][t[y][w]]
    elif law in ("idempotence", "involutivity", "left_distributivity"):
        require(primitive in ("point_reflection", "hyperplane_reflection"),
                "kei law not universally forced by this target")
        t = instance["op"]
        arity = {"idempotence": 1, "involutivity": 2, "left_distributivity": 3}[law]
        args = indices(cert["tuple"], arity, n)
        if law == "idempotence":
            x, = args
            left, right = t[x][x], x
        elif law == "involutivity":
            x, y = args
            left, right = t[x][t[x][y]], y
        else:
            x, y, z = args
            left, right = t[x][t[y][z]], t[t[x][y]][t[x][z]]
    elif law in ("meet_distributivity", "join_distributivity"):
        require(primitive == "minmax", "distributive lattice law not forced by this target")
        x, y, z = indices(cert["tuple"], 3, n)
        m, j = instance["meet"], instance["join"]
        if law == "join_distributivity":
            m, j = j, m
        left, right = m[x][j[y][z]], j[m[x][y]][m[x][z]]
    else:
        raise Invalid("unsupported forced law")
    require(left != right, "claimed counterassignment satisfies the law")


def scalar_rows(instance, field, alpha, beta):
    n = instance["size"]
    rows = []
    for a, b in product(range(n), repeat=2):
        row = [field.red(0) for _ in range(n+1)]
        row[instance["op"][a][b]] += 1
        row[a] -= alpha
        row[b] -= beta
        row[-1] -= 1
        rows.append([field.red(x) for x in row])
    return rows


def dual_equality(field, rows, raw_dual, wanted):
    dual = field.vec(raw_dual, len(rows))
    actual = [field.red(sum(weight*row[j] for weight, row in zip(dual, rows)))
              for j in range(len(wanted))]
    require(actual == wanted, "dual row combination does not prove the claimed equality")


def scalar_branch(instance, field, coefficients, pair, dual):
    n = instance["size"]
    alpha, beta = field.vec(coefficients, 2)
    i, j = indices(pair, 2, n, True)
    wanted = [field.red(0) for _ in range(n+1)]
    wanted[i], wanted[j] = field.red(1), field.red(-1)
    dual_equality(field, scalar_rows(instance, field, alpha, beta), dual, wanted)


def scalar_obstruction(instance, target, cert, field):
    require(target["primitive"] in ("scalar_affine", "point_reflection"),
            "scalar certificate for different primitive")
    if cert["kind"] == "scalar_collision":
        record(cert, ("kind", "pair", "dual"))
        coefficients = [2, -1] if target["primitive"] == "point_reflection" else target["coefficients"]
        require(coefficients is not None, "collision requires fixed coefficients")
        scalar_branch(instance, field, coefficients, cert["pair"], cert["dual"])
    else:
        record(cert, ("kind", "branches"))
        require(target["primitive"] == "scalar_affine", "exhaustion is specific to scalar affine")
        require(target["coefficients"] is None, "exhaustion requires unrestricted coefficients")
        require(instance["size"] > 1, "singleton has a scalar realization")
        candidates = list(product(range(field.p), repeat=2)) if field.p else [
            (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
        branches = sequence(cert["branches"], len(candidates))
        for branch, candidate in zip(branches, candidates):
            record(branch, ("coefficients", "pair", "dual"))
            require(field.vec(branch["coefficients"], 2) == [field.red(x) for x in candidate],
                    "coefficient exhaustion skips, duplicates, or changes a candidate")
            scalar_branch(instance, field, branch["coefficients"], branch["pair"], branch["dual"])


def matrix_base(instance, field):
    n = instance["size"]
    k = n-1
    basis = [[field.red(int(a == j+1)) for j in range(k)] for a in range(n)]
    t = instance["op"]
    acols = [sub(field, basis[t[i][0]], basis[t[0][0]]) for i in range(1, n)]
    bcols = [sub(field, basis[t[0][i]], basis[t[0][0]]) for i in range(1, n)]
    a = [list(row) for row in zip(*acols)] if k else []
    b = [list(row) for row in zip(*bcols)] if k else []
    return basis, a, b


def matrix_obstruction(instance, target, cert, field):
    record(cert, ("kind", "pair", "steps", "dual"))
    require(target["primitive"] == "matrix_affine", "matrix certificate for different primitive")
    n = instance["size"]
    i, j = indices(cert["pair"], 2, n, True)
    basis, a, b = matrix_base(instance, field)
    t = instance["op"]
    rows = []
    for step in sequence(cert["steps"]):
        require(type(step) is dict, "matrix derivation step must be a record")
        kind = step.get("kind")
        if kind == "mixed":
            record(step, ("kind", "pair"))
            x, y = indices(step["pair"], 2, n)
            row = add(field, sub(field, sub(field, basis[t[x][y]], basis[t[x][0]]),
                                     basis[t[0][y]]), basis[t[0][0]])
        elif kind == "commutator":
            record(step, ("kind", "index"))
            require(target["commuting"], "commutator vanishing is not forced")
            index = integer(step["index"], 1, n-1)
            row = sub(field, mv(field, a, mv(field, b, basis[index])),
                      mv(field, b, mv(field, a, basis[index])))
        elif kind == "image":
            record(step, ("kind", "operator", "source"))
            source = integer(step["source"], 0, len(rows)-1)
            require(step["operator"] in ("A", "B"), "unknown image operator")
            row = mv(field, a if step["operator"] == "A" else b, rows[source])
        else:
            raise Invalid("unknown matrix derivation step")
        rows.append(row)
    dual_equality(field, rows, cert["dual"], sub(field, basis[i], basis[j]))


def small_lattice(shape):
    if shape == "M3":
        order = [[a == 0 or b == 4 or a == b for b in range(5)] for a in range(5)]
    elif shape == "N5":
        order = [[a == 0 or b == 4 or a == b or (a == 1 and b == 2)
                  for b in range(5)] for a in range(5)]
    else:
        raise Invalid("unsupported sublattice shape")
    meet, join = [], []
    for a in range(5):
        mr, jr = [], []
        for b in range(5):
            lower = [x for x in range(5) if order[x][a] and order[x][b]]
            upper = [x for x in range(5) if order[a][x] and order[b][x]]
            mr.append(next(x for x in lower if all(order[y][x] for y in lower)))
            jr.append(next(x for x in upper if all(order[x][y] for y in upper)))
        meet.append(mr)
        join.append(jr)
    return meet, join


def incidence_pattern(kind):
    if kind == "fano":
        bits = [4, 2, 1, 6, 5, 3, 7]
        return 7, {t for t in combinations(range(7), 3) if bits[t[0]] ^ bits[t[1]] ^ bits[t[2]] == 0}
    return 9, {(0,1,2), (3,4,5), (0,4,6), (1,3,6),
               (0,5,7), (2,3,7), (1,5,8), (2,4,8)}


def finite_projective_feasible(instance, field):
    """Independent complete search modulo a projective choice of frame."""
    n, p = instance["size"], field.p
    declared = {tuple(t) for t in instance["collinear"]}
    frame = next((triple for triple in combinations(range(n), 3)
                  if triple not in declared), None)
    if frame is None:
        return n <= p+1
    if n > p*p+p+1:
        return False
    values = [(0,0,1)] + [(0,1,z) for z in range(p)]
    values += [(1,y,z) for y in range(p) for z in range(p)]
    selected = {frame[0]: (1,0,0), frame[1]: (0,1,0), frame[2]: (0,0,1)}
    remaining = [i for i in range(n) if i not in selected]

    def visit(position):
        if position == len(remaining):
            return True
        index = remaining[position]
        for value in values:
            if value in selected.values():
                continue
            valid = True
            for a, b in combinations(selected, 2):
                collinear = determinant(field, selected[a], selected[b], value) == 0
                if collinear != (tuple(sorted((a,b,index))) in declared):
                    valid = False
                    break
            if valid:
                selected[index] = value
                if visit(position+1):
                    return True
                del selected[index]
        return False
    return visit(0)


def obstruction(instance, target, cert, primitive, field):
    require(type(cert) is dict, "certificate must be a record")
    kind = cert.get("kind")
    n = instance["size"]
    if kind == "law":
        law_obstruction(instance, target, cert)
    elif kind in ("scalar_collision", "scalar_exhaustion"):
        scalar_obstruction(instance, target, cert, field)
    elif kind == "matrix_collapse":
        matrix_obstruction(instance, target, cert, field)
    elif kind in ("finite_midpoint", "finite_point_reflection"):
        record(cert, ("kind", "pair"))
        indices(cert["pair"], 2, n, True)
        require(field.p == 0, "finite Euclidean obstruction requires characteristic zero")
        if kind == "finite_midpoint":
            require(primitive == "scalar_affine" and target["coefficients"] is not None
                    and field.vec(target["coefficients"], 2) == [Fraction(1,2), Fraction(1,2)],
                    "midpoint theorem requires the fixed midpoint coefficients")
            # Idempotence of the input forces c=0 in any realization.
            require(all(instance["op"][i][i] == i for i in range(n)),
                    "midpoint theorem here requires idempotent input to force c=0")
        else:
            require(primitive == "point_reflection", "wrong target for point-reflection theorem")
    elif kind == "sublattice":
        record(cert, ("kind", "shape", "elements"))
        require(primitive == "minmax", "sublattice obstruction needs min/max target")
        elements = indices(cert["elements"], 5, n, True)
        meet, join = small_lattice(cert["shape"])
        for i, j in product(range(5), repeat=2):
            require(instance["meet"][elements[i]][elements[j]] == elements[meet[i][j]]
                    and instance["join"][elements[i]][elements[j]] == elements[join[i][j]],
                    "selected elements are not the claimed sublattice")
    elif kind in ("fano", "non_pappus"):
        record(cert, ("kind", "points"))
        require(primitive == "incidence", "incidence obstruction for different primitive")
        require(kind != "fano" or field.p != 2, "Fano is realizable in characteristic 2")
        size, zeros = incidence_pattern(kind)
        points = indices(cert["points"], size, n, True)
        declared = {tuple(t) for t in instance["collinear"]}
        for triple in combinations(range(size), 3):
            actual = tuple(sorted(points[x] for x in triple)) in declared
            require(actual == (triple in zeros), "incidence obstruction premise is missing")
    elif kind == "projective_capacity":
        record(cert, ("kind",))
        require(primitive == "incidence" and field.p != 0, "capacity needs a finite projective plane")
        require(n > field.p*field.p + field.p + 1, "projective capacity is not exceeded")
    elif kind == "finite_projective_exhaustion":
        record(cert, ("kind",))
        require(primitive == "incidence" and field.p != 0,
                "finite exhaustive search requires a prime-field projective plane")
        require(not finite_projective_feasible(instance, field),
                "claimed exhaustion has a projective realization")
    else:
        raise Invalid("unknown or unsupported certificate kind")
    projective = primitive == "incidence"
    return {"accepted": True, "status": "impossible", "primitive": primitive,
            "obstruction": kind, "characteristic": field.p,
            "dimension_scope": "projective_dimension_2" if projective else "all_positive_dimensions"}


def verify(data):
    record(data, ("schema", "instance", "target", "certificate"))
    require(data["schema"] == "q92.certificate/1", "unsupported certificate schema")
    check_instance(data["instance"])
    primitive, field = check_target(data["target"], data["instance"])
    require(type(data["certificate"]) is dict, "certificate must be a record")
    if data["certificate"].get("kind") == "realization":
        return realization(data["instance"], data["target"], data["certificate"], primitive, field)
    return obstruction(data["instance"], data["target"], data["certificate"], primitive, field)


def main():
    sys.set_int_max_str_digits(0)
    try:
        require(len(sys.argv) <= 2, "usage: python3 -I checker.py [packet.json]")
        text = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) == 2 else sys.stdin.read()
        result = verify(parse_json(text))
    except (Invalid, ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, OSError) as exc:
        print(json.dumps({"accepted": False, "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
