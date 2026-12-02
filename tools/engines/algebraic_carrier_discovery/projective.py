"""Exact synthetic coordinatization of prime-order projective planes.

The input relation is detected by its incidence axioms.  A quadrangle produces
a planar ternary ring; repeated addition of its unit assigns prime-field labels.
No coordinate-pool assignment search is performed.
"""
from itertools import combinations, product
from math import gcd, isqrt
from time import perf_counter_ns


def _prime(p):
    return p >= 2 and all(p % d for d in range(2, isqrt(p)+1))


def _plane(rel, n):
    root = isqrt(4*n-3)
    q = (root-1)//2
    if q*q+q+1 != n or not _prime(q) or len(rel["table"]) != n**3:
        return None
    table = rel["table"]
    line_sets = {}
    for a in range(n):
        for b in range(a+1, n):
            line = frozenset(c for c in range(n) if table[(a*n+b)*n+c])
            if len(line) != q+1 or a not in line or b not in line:
                return None
            line_sets[line] = None
    lines = sorted(line_sets, key=lambda s: tuple(sorted(s)))
    if len(lines) != n:
        return None
    pair = [[-1]*n for _ in range(n)]
    for i, line in enumerate(lines):
        for a, b in combinations(sorted(line), 2):
            if pair[a][b] != -1:
                return None
            pair[a][b] = pair[b][a] = i
    for a in range(n):
        for b in range(n):
            for c in range(n):
                expected = a == b or (pair[a][b] >= 0 and c in lines[pair[a][b]])
                if bool(table[(a*n+b)*n+c]) != expected:
                    return None
    meet = [[-1]*n for _ in range(n)]
    for i in range(n):
        for j in range(i):
            intersection = lines[i] & lines[j]
            if len(intersection) != 1:
                return None
            meet[i][j] = meet[j][i] = next(iter(intersection))
    return q, lines, pair, meet


def _coordinate(q, lines, pair, meet):
    n = len(lines)
    xinf, yinf = 0, 1
    infinity = pair[xinf][yinf]
    origin = next(a for a in range(n) if a not in lines[infinity])
    xaxis, yaxis = pair[origin][xinf], pair[origin][yinf]
    unit = next(a for a in range(n) if a not in lines[infinity]
                and a not in lines[xaxis] and a not in lines[yaxis])
    diagonal = pair[origin][unit]
    axis = sorted(lines[xaxis]-{xinf})
    one = meet[pair[unit][yinf]][xaxis]
    ypoint = {}
    for a in axis:
        diagonal_point = meet[pair[a][yinf]][diagonal]
        ypoint[a] = meet[pair[diagonal_point][xinf]][yaxis]
    if len(set(ypoint.values())) != q:
        return None
    inverse_y = {v: k for k, v in ypoint.items()}
    slopes = {}
    for a in axis:
        at_one = meet[pair[one][yinf]][pair[ypoint[a]][xinf]]
        slopes[a] = meet[pair[origin][at_one]][infinity]
    if len(set(slopes.values())) != q:
        return None
    def ternary(x, m, b):
        p = meet[pair[x][yinf]][pair[ypoint[b]][slopes[m]]]
        return inverse_y[meet[pair[p][xinf]][yaxis]]
    labels, current = [], origin
    for _ in range(q):
        if current in labels:
            return None
        labels.append(current)
        current = ternary(current, one, one)
    if current != origin or labels[1] != one:
        return None
    for x in range(q):
        for m in range(q):
            for b in range(q):
                if ternary(labels[x], labels[m], labels[b]) != labels[(x*m+b) % q]:
                    return None
    number = {a: i for i, a in enumerate(labels)}
    slope_number = {slopes[a]: number[a] for a in axis}
    coordinates = []
    for p in range(n):
        if p == yinf:
            v = [0, 1, 0]
        elif p in lines[infinity]:
            v = [1, slope_number[p], 0]
        else:
            xpoint = meet[pair[p][yinf]][xaxis]
            yp = meet[pair[p][xinf]][yaxis]
            v = [number[xpoint], number[inverse_y[yp]], 1]
        scale = pow(next(a for a in v if a), -1, q)
        coordinates.append([(a*scale) % q for a in v])
    return coordinates, {"origin": origin, "horizontal_infinity": xinf,
                         "vertical_infinity": yinf, "unit": unit}, labels


def _relations(spec, coordinates, p):
    n = len(coordinates)
    output = []
    for rel in spec.get("relations", []):
        arity, table = rel["arity"], rel["table"]
        desc = {"symbol": rel["symbol"], "arity": arity}
        if all(table):
            desc["kind"] = "true"
        elif not any(table):
            desc["kind"] = "false"
        elif arity == 3 and table == [int(_det(coordinates[a], coordinates[b], coordinates[c]) % p == 0)
                                     for a in range(n) for b in range(n) for c in range(n)]:
            desc["kind"] = "projective_collinear"
        else:
            args = list(product(range(n), repeat=arity))
            found = False
            for i in range(arity):
                for j in range(i+1, arity):
                    if table == [int(a[i] == a[j]) for a in args]:
                        desc.update(kind="equality", arguments=[i, j])
                        found = True
                        break
                if found:
                    break
            if not found:
                if table == [int(len(set(a)) == 1) for a in args]:
                    desc["kind"] = "all_equal"
                else:
                    return None
        output.append(desc)
    return output


def _operations(spec, coordinates):
    n = len(coordinates)
    native, abstract = [], {}
    for op in spec.get("operations", []):
        desc = {"symbol": op["symbol"], "arity": op["arity"]}
        table = op["table"]
        if len(set(table)) == 1:
            desc.update(kind="constant", value=coordinates[table[0]])
            abstract[op["symbol"]] = ("c", table[0])
        else:
            for j in range(op["arity"]):
                if table == [a[j] for a in product(range(n), repeat=op["arity"])]:
                    desc.update(kind="projection", argument=j)
                    abstract[op["symbol"]] = ("p", j)
                    break
            else:
                return None
        native.append(desc)
    def normal(term):
        if term[0] == "v":
            return tuple(term)
        kind, value = abstract[term[1]]
        return ("c", value) if kind == "c" else normal(term[value+2])
    laws = []
    for eq in spec.get("equations", []):
        left, right = normal(eq["left"]), normal(eq["right"])
        if left != right:
            return None
        laws.append({"method": "projection_constant_normal_form", "normal_form": list(left)})
    return native, laws


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _normalize(v):
    divisor = 0
    for a in v:
        divisor = gcd(divisor, abs(a))
    if divisor == 0:
        raise ValueError("Degenerate rational projective construction")
    if next(a for a in v if a) < 0:
        divisor = -divisor
    return tuple(a//divisor for a in v)


def _det(a, b, c):
    return sum(x*y for x, y in zip(a, _cross(b, c)))


def _characteristic(rel, frame, pair, meet):
    a, b, c, d = (frame["horizontal_infinity"], frame["vertical_infinity"],
                  frame["origin"], frame["unit"])
    known = {a: (1, 0, 0), b: (0, 1, 0), c: (0, 0, 1), d: (1, 1, 1)}
    construction = []
    def step(u, v, w, z):
        point = meet[pair[u][v]][pair[w][z]]
        coord = _normalize(_cross(_cross(known[u], known[v]), _cross(known[w], known[z])))
        if point in known and known[point] != coord:
            raise ValueError("Unexpected early characteristic conflict")
        known[point] = coord
        construction.append({"point": point, "left": [u, v], "right": [w, z]})
        return point
    e = step(a, b, c, d)
    f = step(a, c, b, d)
    g = step(b, c, a, d)
    n = len(pair)
    def collinear(x, y, z):
        return bool(rel["table"][(x*n+y)*n+z])
    if collinear(e, f, g):
        triple, characteristic = [e, f, g], 2
    else:
        h = step(a, b, f, g)
        i = step(a, c, e, g)
        j = step(c, h, b, i)
        if not collinear(e, f, j):
            return None
        triple, characteristic = [e, f, j], 3
    determinant = _det(*(known[x] for x in triple))
    return {"family": "projective_Q", "kind": "characteristic_determinant",
            "relation": rel["symbol"], "characteristic": characteristic,
            "frame": [a, b, c, d], "construction": construction,
            "triple": triple, "determinant": determinant}


def _addition_characteristic(rel, p, frame, pair, meet):
    o, x, y, i = (frame["origin"], frame["horizontal_infinity"],
                  frame["vertical_infinity"], frame["unit"])
    axis = pair[o][x]
    u = meet[pair[i][y]][axis]
    v = meet[pair[i][x]][pair[o][y]]
    diagonal_infinity = meet[pair[u][v]][pair[x][y]]
    current, steps = o, []
    for _ in range(p):
        upper = meet[pair[current][y]][pair[v][x]]
        next_point = meet[pair[upper][diagonal_infinity]][axis]
        steps.append({"upper": upper, "next": next_point})
        current = next_point
    if current != o or len({o, *[s["next"] for s in steps[:-1]]}) != p:
        return None
    return {"family": "projective_Q", "kind": "characteristic_addition_cycle",
            "relation": rel["symbol"], "characteristic": p, "frame": frame,
            "unit_x": u, "unit_y": v, "diagonal_infinity": diagonal_infinity,
            "steps": steps, "difference_gcd": p}


def discover(spec):
    start = perf_counter_ns()
    report = {"summary": {}, "candidates": [], "obstructions": [], "notes": []}
    n = len(spec["elements"])
    for rel in spec.get("relations", []):
        if rel["arity"] != 3:
            continue
        plane = _plane(rel, n)
        if plane is None:
            continue
        p, lines, pair, meet = plane
        coordinated = _coordinate(*plane)
        report["summary"] = {"relation": rel["symbol"], "order": p,
                             "line_count": len(lines), "line_size": p+1,
                             "lines": [sorted(line) for line in lines]}
        if coordinated is None:
            report["notes"].append("This frame's planar ternary ring did not identify with the prime field; no general nonrealizability claim is made.")
            continue
        coordinates, frame, labels = coordinated
        obstruction = _characteristic(rel, frame, pair, meet)
        if obstruction is None:
            obstruction = _addition_characteristic(rel, p, frame, pair, meet)
        if obstruction:
            report["obstructions"].append(obstruction)
        relations = _relations(spec, coordinates, p)
        operations = _operations(spec, coordinates)
        if relations is None or operations is None:
            report["notes"].append("An extra operation, relation, or law has no expression in the declared projective grammar.")
            break
        ops, laws = operations
        report["candidates"].append({"family": "projective", "dimension": 3,
            "domain": {"kind": "projective", "field": "Fp", "characteristic": p,
                       "vector_dimension": 3, "projective_dimension": 2,
                       "normalization": "first_nonzero_one"},
            "coordinates": coordinates, "operations": ops, "relations": relations,
            "absorbed": list(range(len(laws))),
            "proof": {"kind": "planar_ternary_ring", "relation": rel["symbol"],
                      "frame": frame, "field_labels": labels, "laws": laws},
            "structural_cost": {"scalar_slots": 3, "relation_multiplications": 9,
                     "field_bits_per_scalar": (p-1).bit_length()}})
        break
    if not report["summary"]:
        report["notes"].append("No full prime-order projective-plane collinearity relation was recognized.")
    report["summary"]["runtime_ns"] = perf_counter_ns()-start
    return report
