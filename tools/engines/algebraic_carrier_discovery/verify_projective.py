"""Independent exact checks of projective embeddings and determinant witnesses."""
from itertools import combinations, product
from math import gcd, isqrt


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _prime(p):
    return type(p) is int and p >= 2 and all(p % d for d in range(2, isqrt(p)+1))


def _det(a, b, c):
    return (a[0]*b[1]*c[2]+a[1]*b[2]*c[0]+a[2]*b[0]*c[1]
            -a[0]*b[2]*c[1]-a[1]*b[0]*c[2]-a[2]*b[1]*c[0])


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _primitive(v):
    d = 0
    for a in v:
        d = gcd(d, abs(a))
    _require(d != 0, "Degenerate rational incidence construction")
    if next(a for a in v if a) < 0:
        d = -d
    return tuple(a//d for a in v)


def _relation(spec, symbol):
    rs = [r for r in spec.get("relations", []) if r["symbol"] == symbol and r["arity"] == 3]
    _require(len(rs) == 1, "No unique ternary incidence relation")
    n, table = len(spec["elements"]), rs[0]["table"]
    _require(len(table) == n**3, "Incorrect incidence-table size")
    return lambda a, b, c: bool(table[(a*n+b)*n+c])


def _obstruction(spec, proof):
    if proof.get("kind") == "characteristic_addition_cycle":
        return _addition_obstruction(spec, proof)
    _require(proof.get("kind") == "characteristic_determinant"
             and proof.get("family") == "projective_Q", "Unknown projective obstruction")
    n = len(spec["elements"])
    collinear = _relation(spec, proof["relation"])
    frame = proof["frame"]
    _require(len(frame) == 4 and len(set(frame)) == 4 and all(type(a) is int and 0 <= a < n for a in frame), "Invalid frame")
    _require(all(not collinear(*t) for t in combinations(frame, 3)), "Frame has three collinear points")
    a, b, c, d = frame
    vectors = {a: (1, 0, 0), b: (0, 1, 0), c: (0, 0, 1), d: (1, 1, 1)}
    for step in proof["construction"]:
        left, right, p = step["left"], step["right"], step["point"]
        _require(len(left) == len(right) == 2 and left[0] != left[1] and right[0] != right[1], "Invalid joining pair")
        _require(all(x in vectors for x in left+right) and type(p) is int and 0 <= p < n, "Construction uses an unavailable point")
        intersection = [x for x in range(n) if collinear(*left, x) and collinear(*right, x)]
        _require(intersection == [p], "Claimed meet is not the unique source intersection")
        line1 = _cross(*(vectors[x] for x in left))
        line2 = _cross(*(vectors[x] for x in right))
        v = _primitive(_cross(line1, line2))
        _require(p not in vectors or vectors[p] == v, "Construction assigns inconsistent coordinates")
        vectors[p] = v
    triple = proof["triple"]
    _require(len(triple) == 3 and all(x in vectors for x in triple) and collinear(*triple), "Final source collinearity is absent")
    determinant = _det(*(vectors[x] for x in triple))
    _require(determinant != 0 and proof.get("determinant") == determinant, "Incorrect nonzero determinant")
    p = proof["characteristic"]
    _require(_prime(p) and abs(determinant) == p, "Determinant does not force the claimed prime characteristic")


def _addition_obstruction(spec, proof):
    _require(proof.get("family") == "projective_Q", "Unknown addition-cycle obstruction family")
    n, p = len(spec["elements"]), proof["characteristic"]
    _require(_prime(p) and len(proof["steps"]) == p, "Incorrect prime addition-cycle length")
    collinear = _relation(spec, proof["relation"])
    frame = proof["frame"]
    _require(set(frame) == {"origin", "horizontal_infinity", "vertical_infinity", "unit"}, "Invalid addition-cycle frame")
    o, x, y, i = (frame["origin"], frame["horizontal_infinity"],
                  frame["vertical_infinity"], frame["unit"])
    _require(len({o, x, y, i}) == 4 and all(type(a) is int and 0 <= a < n for a in (o, x, y, i))
             and all(not collinear(*t) for t in combinations((o, x, y, i), 3)), "Addition-cycle frame is not a quadrangle")
    vectors = {o: (0, 0, 1), x: (1, 0, 0), y: (0, 1, 0), i: (1, 1, 1)}
    def construct(left, right, point, final=False):
        _require(left[0] != left[1] and right[0] != right[1]
                 and all(a in vectors for a in left+right), "Invalid addition-cycle joining points")
        actual = [a for a in range(n) if collinear(*left, a) and collinear(*right, a)]
        _require(actual == [point], "Addition-cycle meet is not the unique source intersection")
        v = _primitive(_cross(_cross(*(vectors[a] for a in left)),
                              _cross(*(vectors[a] for a in right))))
        if final:
            return v
        _require(point not in vectors or vectors[point] == v, "Premature inconsistent addition coordinate")
        vectors[point] = v
        return v
    u, v, diagonal = proof["unit_x"], proof["unit_y"], proof["diagonal_infinity"]
    _require(construct([i, y], [o, x], u) == (1, 0, 1), "Incorrect horizontal unit")
    _require(construct([i, x], [o, y], v) == (0, 1, 1), "Incorrect vertical unit")
    _require(construct([u, v], [x, y], diagonal) == (1, -1, 0), "Incorrect diagonal direction")
    current, visited = o, {o}
    forced = None
    for t, step in enumerate(proof["steps"]):
        upper, next_point = step["upper"], step["next"]
        expected_upper = _primitive((t, 1, 1))
        _require(construct([current, y], [v, x], upper) == expected_upper, "Incorrect lifted addition point")
        final = t == p-1
        forced = construct([upper, diagonal], [o, x], next_point, final=final)
        _require(forced == (t+1, 0, 1), "Incorrect synthetic increment")
        if final:
            _require(next_point == o, "Addition cycle does not return to zero")
        else:
            _require(next_point not in visited, "Addition cycle returns prematurely")
            visited.add(next_point)
        current = next_point
    minors = _cross(forced, vectors[o])
    difference = 0
    for a in minors:
        difference = gcd(difference, abs(a))
    _require(difference == p == proof.get("difference_gcd"), "Incorrect characteristic-forcing coordinate difference")


def _candidate(spec, candidate):
    n = len(spec["elements"])
    domain = candidate["domain"]
    p = domain["characteristic"]
    _require(candidate["family"] == "projective" and candidate["dimension"] == 3 < n, "Incorrect projective scalar dimension")
    _require(_prime(p) and n == p*p+p+1, "Invalid prime-plane cardinality")
    _require(domain == {"kind": "projective", "field": "Fp", "characteristic": p,
        "vector_dimension": 3, "projective_dimension": 2, "normalization": "first_nonzero_one"}, "Incorrect projective domain")
    rows = candidate["coordinates"]
    _require(len(rows) == n, "Incorrect number of projective coordinates")
    for row in rows:
        _require(len(row) == 3 and all(type(x) is int and 0 <= x < p for x in row)
                 and any(row) and next(x for x in row if x) == 1, "Noncanonical projective coordinate")
    coordinates = [tuple(row) for row in rows]
    _require(len(set(coordinates)) == n, "Nonfaithful projective coordinates")
    proof = candidate["proof"]
    _require(proof.get("kind") == "planar_ternary_ring", "Unknown coordination proof")
    frame = proof["frame"]
    required = {"origin": (0, 0, 1), "horizontal_infinity": (1, 0, 0),
                "vertical_infinity": (0, 1, 0), "unit": (1, 1, 1)}
    _require(set(frame) == set(required), "Invalid coordination frame fields")
    for key, v in required.items():
        _require(0 <= frame[key] < n and coordinates[frame[key]] == v, "Frame coordinates mismatch")
    labels = proof["field_labels"]
    _require(len(labels) == p and len(set(labels)) == p, "Incorrect number of prime-field labels")
    for x, source in enumerate(labels):
        v = (0, 0, 1) if x == 0 else (1, 0, pow(x, -1, p))
        _require(type(source) is int and 0 <= source < n and coordinates[source] == v, "Incorrect synthetic field label")
    # Every source tuple is evaluated against the declared native predicate.
    _require(len(candidate["relations"]) == len(spec["relations"]), "Missing native relation")
    witnessed_plane = False
    for source, native in zip(spec["relations"], candidate["relations"]):
        _require((source["symbol"], source["arity"]) == (native["symbol"], native["arity"]), "Relation symbol/arity mismatch")
        kind = native["kind"]
        actual = []
        for args in product(range(n), repeat=source["arity"]):
            vs = [coordinates[a] for a in args]
            if kind == "projective_collinear":
                _require(source["arity"] == 3, "Collinearity has incorrect arity")
                value = _det(*vs) % p == 0
            elif kind == "true":
                value = True
            elif kind == "false":
                value = False
            elif kind == "equality":
                i, j = native["arguments"]
                value = vs[i] == vs[j]
            elif kind == "all_equal":
                value = len(set(vs)) == 1
            else:
                raise ValueError("Unknown projective native relation")
            actual.append(int(value))
        _require(actual == source["table"], "Native projective relation mismatch")
        if source["symbol"] == proof["relation"] and kind == "projective_collinear":
            witnessed_plane = True
    _require(witnessed_plane, "No incidence predicate matches the coordination proof")
    # Faithfulness and the known size p²+p+1 show that these coordinates exhaust
    # P²(Fp); equations below therefore concern its full native domain.
    _require(len(candidate["operations"]) == len(spec["operations"]), "Missing native operation")
    normal_ops = {}
    for source, native in zip(spec["operations"], candidate["operations"]):
        _require((source["symbol"], source["arity"]) == (native["symbol"], native["arity"]), "Operation symbol/arity mismatch")
        if native["kind"] == "constant":
            _require(tuple(native["value"]) in coordinates, "Invalid projective constant")
            expected = [tuple(native["value"])] * n**source["arity"]
            normal_ops[source["symbol"]] = ("c", source["table"][0])
        elif native["kind"] == "projection":
            j = native["argument"]
            _require(type(j) is int and 0 <= j < source["arity"], "Invalid projection argument")
            expected = [coordinates[a[j]] for a in product(range(n), repeat=source["arity"])]
            normal_ops[source["symbol"]] = ("p", j)
        else:
            raise ValueError("Unknown projective native operation")
        _require(expected == [coordinates[a] for a in source["table"]], "Native projective operation mismatch")
    def normal(term):
        if term[0] == "v":
            return tuple(term)
        kind, value = normal_ops[term[1]]
        return ("c", value) if kind == "c" else normal(term[value+2])
    equations = spec.get("equations", [])
    _require(candidate["absorbed"] == list(range(len(equations))) and len(proof["laws"]) == len(equations), "Missing projective law proof")
    for eq, law in zip(equations, proof["laws"]):
        left, right = normal(eq["left"]), normal(eq["right"])
        _require(law.get("method") == "projection_constant_normal_form" and left == right
                 and law.get("normal_form") == list(left), "Invalid ambient projection/constant law")
    _require(candidate.get("structural_cost") == {"scalar_slots": 3, "relation_multiplications": 9,
                                       "field_bits_per_scalar": (p-1).bit_length()}, "Incorrect projective cost metadata")


def verify(spec, report):
    summary = report.get("summary", {})
    if "relation" in summary:
        n, p = len(spec["elements"]), summary["order"]
        _require(_prime(p) and n == p*p+p+1, "Invalid plane summary order")
        collinear = _relation(spec, summary["relation"])
        actual = sorted({tuple(c for c in range(n) if collinear(a, b, c))
                         for a in range(n) for b in range(a+1, n)})
        lines = [tuple(line) for line in summary["lines"]]
        _require(lines == actual and len(lines) == n and all(len(line) == p+1 for line in lines), "Incorrect projective lines")
        _require(summary.get("line_count") == n and summary.get("line_size") == p+1, "Incorrect plane summary sizes")
        for a in range(n):
            for b in range(a+1, n):
                _require(sum(a in line and b in line for line in lines) == 1, "Pair does not have a unique line")
        _require(all(len(set(a) & set(b)) == 1 for a, b in combinations(lines, 2)), "Lines do not have unique intersections")
        pair_line = {}
        for line in lines:
            for a, b in combinations(line, 2):
                pair_line[a, b] = pair_line[b, a] = set(line)
        for a in range(n):
            for b in range(n):
                for c in range(n):
                    expected = a == b or c in pair_line[a, b]
                    _require(collinear(a, b, c) == expected,
                             "Full ternary relation disagrees with certified plane incidence")
    for candidate in report.get("candidates", []):
        _candidate(spec, candidate)
    for obstruction in report.get("obstructions", []):
        _obstruction(spec, obstruction)
    return True
