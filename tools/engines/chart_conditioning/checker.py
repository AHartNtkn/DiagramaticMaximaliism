#!/usr/bin/env python3
"""Independent, isolated, exact Q75 certificate checker (Python standard library).

No producer modules are imported. Geometry is reconstructed from the instance.
Continuous optima are checked by feasible primal/dual equality, not optimization.
The small vertex enumerator below is used only for geometric L-infinity distances.
"""

from fractions import Fraction
from itertools import combinations
import hashlib
import json
import re
import sys


class Rejection(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Rejection(message)


def record(value, required, optional=()):
    need(type(value) is dict, "expected a JSON record")
    required, optional = set(required), set(optional)
    need(required <= value.keys() and value.keys() <= required | optional,
         "missing or unknown record fields: " + ",".join(sorted(set(value) ^ required)))


def sequence(value, length=None, minimum=0):
    need(type(value) is list, "expected a JSON list")
    need(len(value) >= minimum and (length is None or len(value) == length),
         "incorrect list length")
    return value


def integer(value, minimum=None):
    need(type(value) is int, "expected an integer, not a boolean or float")
    need(minimum is None or value >= minimum, "integer below permitted minimum")
    return value


def identifier(value):
    need(type(value) is str and value != "", "expected a nonempty identifier")
    return value


def rational(value):
    need(type(value) is str and re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", value),
         "expected a canonical rational string")
    result = Fraction(value)
    need(str(result) == value, "noncanonical rational: " + value)
    return result


def vector(value, length):
    return tuple(rational(x) for x in sequence(value, length))


def matrix(value, rows, columns):
    return tuple(vector(row, columns) for row in sequence(value, rows))


def unique(values, message="duplicate identifiers"):
    need(len(values) == len(set(values)), message)


def by_id(records):
    ids = [identifier(item.get("id")) if type(item) is dict else identifier(None)
           for item in sequence(records)]
    unique(ids)
    return dict(zip(ids, records))


def references(value, available, length=None, minimum=0, distinct=True):
    result = [identifier(x) for x in sequence(value, length, minimum)]
    need(all(x in available for x in result), "unknown point or line reference")
    if distinct:
        unique(result, "duplicate references")
    return result


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False)


def input_hash(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def reject_float(value):
    raise Rejection("JSON floats and nonfinite constants are forbidden: " + value)


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object key: " + key)
        result[key] = value
    return result


def read_json(path):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream, parse_float=reject_float, parse_constant=reject_float,
                         object_pairs_hook=reject_duplicate_keys)


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def det2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def solve_square(rows, rhs):
    """Rational Gauss-Jordan elimination; None denotes a singular matrix."""
    n = len(rhs)
    a = [list(row) + [b] for row, b in zip(rows, rhs)]
    for col in range(n):
        pivot = next((row for row in range(col, n) if a[row][col]), None)
        if pivot is None:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        a[col] = [entry / divisor for entry in a[col]]
        for row in range(n):
            if row != col and a[row][col]:
                factor = a[row][col]
                a[row] = [entry - factor * source for entry, source in zip(a[row], a[col])]
    return tuple(row[-1] for row in a)


def minimum_distance_variable(rows, bounds, dimension):
    """Minimize the final variable in a 2D/3D geometric distance LP."""
    best = None
    for indices in combinations(range(len(rows)), dimension):
        point = solve_square([rows[i] for i in indices], [bounds[i] for i in indices])
        if point is not None and all(dot(row, point) <= bound for row, bound in zip(rows, bounds)):
            if best is None or point[-1] < best:
                best = point[-1]
    need(best is not None, "internal geometric distance problem has no vertex")
    return best


def point_segment_distance(point, a, b):
    # Variables s,t: ||point - (a + s*(b-a))||_infinity <= t, 0<=s<=1.
    direction = subtract(b, a)
    rows = [(Fraction(-1), Fraction(0)), (Fraction(1), Fraction(0)),
            (Fraction(0), Fraction(-1))]
    bounds = [Fraction(0), Fraction(1), Fraction(0)]
    for axis in range(2):
        rows.extend([(-direction[axis], Fraction(-1)), (direction[axis], Fraction(-1))])
        bounds.extend([a[axis] - point[axis], point[axis] - a[axis]])
    return minimum_distance_variable(rows, bounds, 2)


def segment_distance(a, b, c, d):
    # Variables s,r,t compare a+s*(b-a) with c+r*(d-c).
    da, db = subtract(b, a), subtract(d, c)
    rows = [(Fraction(-1), Fraction(0), Fraction(0)),
            (Fraction(1), Fraction(0), Fraction(0)),
            (Fraction(0), Fraction(-1), Fraction(0)),
            (Fraction(0), Fraction(1), Fraction(0)),
            (Fraction(0), Fraction(0), Fraction(-1))]
    bounds = [Fraction(0), Fraction(1), Fraction(0), Fraction(1), Fraction(0)]
    for axis in range(2):
        rows.extend([(da[axis], -db[axis], Fraction(-1)),
                     (-da[axis], db[axis], Fraction(-1))])
        bounds.extend([c[axis] - a[axis], a[axis] - c[axis]])
    return minimum_distance_variable(rows, bounds, 3)


def predicate_radius(predicate, points, lines):
    """Uncapped exact distance to failure; nonpositive means baseline false."""
    kind = predicate["kind"]
    if kind == "line_side":
        x, y = points[predicate["point"]]
        a, b, c = lines[predicate["line"]]
        return predicate["sign"] * (a * x + b * y + c) / (abs(a) + abs(b))
    if kind == "order":
        axis = predicate["axis"]
        return (points[predicate["right"]][axis] - points[predicate["left"]][axis]) / 2
    if kind == "orientation":
        triangle = [points[key] for key in predicate["points"]]
        if predicate["sign"] * det2(subtract(triangle[1], triangle[0]),
                                    subtract(triangle[2], triangle[0])) <= 0:
            return Fraction(0)
        normals = [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]
        for a, b in combinations(triangle, 2):
            dx, dy = subtract(b, a)
            normals.append((-dy, dx))
        widths = []
        for normal in normals:
            norm = abs(normal[0]) + abs(normal[1])
            if norm:
                values = [dot(normal, point) for point in triangle]
                widths.append((max(values) - min(values)) / (2 * norm))
        return min(widths)
    if kind == "vertex_edge":
        a, b = [points[key] for key in predicate["edge"]]
        return point_segment_distance(points[predicate["point"]], a, b) / 2
    if kind == "edge_edge":
        a, b, c, d = [points[key] for edge in predicate["edges"] for key in edge]
        return segment_distance(a, b, c, d) / 2
    if kind == "d2":
        result = None
        for a, b in combinations([points[key] for key in predicate["sites"]], 2):
            delta = subtract(a, b)
            norm = abs(delta[0]) + abs(delta[1])
            if not norm:
                return Fraction(0)
            radius = dot(delta, delta) / (2 * norm)
            result = radius if result is None else min(result, radius)
        return result
    raise Rejection("unknown predicate kind")


def snapped_failures(predicates, points, lines, resolution):
    snapped = {}
    for key, point in points.items():
        coordinates = []
        for coordinate in point:
            shifted = resolution * coordinate + Fraction(1, 2)
            coordinates.append(Fraction(shifted.numerator // shifted.denominator, resolution))
        snapped[key] = tuple(coordinates)
    return [predicate["id"] for predicate in predicates
            if predicate_radius(predicate, snapped, lines) <= 0]


LAWS = frozenset({"incidence", "collinearity", "convexity", "face_lattice",
                  "affine_combination", "segment_topology", "order_x", "root_order",
                  "orientation", "euclidean_similarity", "log_product"})
PROJECTIVE_LAWS = frozenset({"incidence", "collinearity", "convexity", "face_lattice", "segment_topology"})


def validate_predicate(predicate, points, lines):
    need(type(predicate) is dict, "predicate must be a record")
    kind = predicate.get("kind")
    fields = {
        "line_side": ["point", "line", "sign"],
        "order": ["left", "right", "axis"],
        "orientation": ["points", "sign"],
        "vertex_edge": ["point", "edge"],
        "edge_edge": ["edges"],
        "d2": ["sites"],
    }
    need(kind in fields, "unknown predicate kind")
    record(predicate, ["id", "kind"] + fields[kind])
    if kind == "line_side":
        references([predicate["point"]], points)
        references([predicate["line"]], lines)
    if "sign" in predicate:
        need(integer(predicate["sign"]) in {-1, 1}, "sign must be -1 or 1")
    if kind == "order":
        references([predicate["left"], predicate["right"]], points)
        need(integer(predicate["axis"]) in {0, 1}, "axis must be 0 or 1")
    if kind == "orientation":
        references(predicate["points"], points, length=3)
    if kind == "vertex_edge":
        edge = references(predicate["edge"], points, length=2)
        references([predicate["point"]], points)
        need(predicate["point"] not in edge, "vertex-edge endpoints must be distinct")
    if kind == "edge_edge":
        sequence(predicate["edges"], 2)
        all_ids = []
        for edge in predicate["edges"]:
            all_ids.extend(references(edge, points, length=2))
        unique(all_ids, "edge-edge requires four distinct endpoints")
    if kind == "d2":
        references(predicate["sites"], points, minimum=2)


def validate_structure(structure, points, lines):
    need(type(structure) is dict, "structure must be a record")
    kind = structure.get("kind")
    if kind == "incidences":
        record(structure, ["kind", "pairs"])
        pairs = sequence(structure["pairs"])
        seen = set()
        for pair in pairs:
            sequence(pair, 2)
            references(pair[:1], points)
            references(pair[1:], lines)
            need(tuple(pair) not in seen, "duplicate incidence declaration")
            seen.add(tuple(pair))
            a, b, c = lines[pair[1]]
            x, y = points[pair[0]]
            need(a * x + b * y + c == 0, "false structural incidence")
    elif kind == "affine_chain":
        record(structure, ["kind", "origin", "points", "ratio"])
        references([structure["origin"]], points)
        ids = references(structure["points"], points, minimum=1)
        ratio = rational(structure["ratio"])
        need(0 < ratio < 1, "affine-chain ratio must lie strictly between 0 and 1")
        origin = points[structure["origin"]]
        need(points[ids[0]] != origin, "affine chain must start away from its origin")
        for left, right in zip(ids, ids[1:]):
            need(all(points[right][axis] == origin[axis] + ratio * (points[left][axis] - origin[axis])
                     for axis in range(2)), "false affine-chain equation")
    elif kind == "polynomial_roots":
        record(structure, ["kind", "points", "coefficients"])
        ids = references(structure["points"], points, minimum=1)
        roots = [points[key][0] for key in ids]
        need(all(a < b for a, b in zip(roots, roots[1:])), "polynomial roots must increase strictly")
        coefficients = vector(structure["coefficients"], len(roots) + 1)
        product = [Fraction(1)]
        for root in roots:
            updated = [Fraction(0)] * (len(product) + 1)
            for degree, coefficient in enumerate(product):
                updated[degree] -= root * coefficient
                updated[degree + 1] += coefficient
            product = updated
        need(coefficients == tuple(product), "polynomial coefficients do not equal the declared root product")
    elif kind == "geometric_sequence":
        record(structure, ["kind", "points", "base", "exponents"])
        ids = references(structure["points"], points, minimum=1)
        base = rational(structure["base"])
        exponents = [integer(e) for e in sequence(structure["exponents"], len(ids))]
        need(base > 1, "geometric-sequence base must exceed 1")
        need(all(a < b for a, b in zip(exponents, exponents[1:])), "geometric exponents must increase strictly")
        need(all(points[key][0] == base ** exponent for key, exponent in zip(ids, exponents)),
             "false geometric-sequence equation")
    elif kind == "boolean_hull":
        record(structure, ["kind", "points", "bits", "origin", "basis", "primitive_faces"])
        ids = references(structure["points"], points, minimum=1)
        origin = vector(structure["origin"], 2)
        basis = matrix(structure["basis"], 2, 2)
        need(det2(*basis) != 0, "singular Boolean-hull basis")
        primitive_faces = references(structure["primitive_faces"], lines, length=2)
        for bit, line_id in enumerate(primitive_faces):
            a, b, c = lines[line_id]
            normal = (a, b)
            scale = dot(normal, basis[bit])
            need(dot(normal, basis[1 - bit]) == 0 and scale != 0 and dot(normal, origin) + c + scale == 0,
                 "Boolean primitive face does not bind its named bit")
        bits = []
        for bit_pair in sequence(structure["bits"], len(ids)):
            pair = tuple(integer(bit) for bit in sequence(bit_pair, 2))
            need(all(bit in {0, 1} for bit in pair), "Boolean coordinates must be 0 or 1")
            bits.append(pair)
        unique(bits, "duplicate Boolean vertices")
        for key, pair in zip(ids, bits):
            need(all(points[key][axis] == origin[axis] + pair[0] * basis[0][axis] + pair[1] * basis[1][axis]
                     for axis in range(2)), "false Boolean-hull equation")
    else:
        raise Rejection("unknown structure kind")


def validate_instance(instance):
    record(instance, ["schema", "id", "world", "title", "points", "lines", "predicates", "charts",
                      "required_laws", "structures", "regions", "programs", "grid_resolutions"],
           ["notes", "provenance"])
    need(instance["schema"] == "q75.instance.v1", "unknown instance schema")
    identifier(instance["id"])
    need(type(instance["world"]) is str and type(instance["title"]) is str, "world and title must be strings")
    metadata(instance)
    point_records = by_id(instance["points"])
    line_records = by_id(instance["lines"])
    points, lines = {}, {}
    for key, point in point_records.items():
        record(point, ["id", "xy"])
        points[key] = vector(point["xy"], 2)
        need(all(0 <= coordinate <= 1 for coordinate in points[key]), "source point outside unit viewport")
    for key, line in line_records.items():
        record(line, ["id", "abc"])
        lines[key] = vector(line["abc"], 3)
        need(lines[key][0] != 0 or lines[key][1] != 0, "zero line normal")
    by_id(instance["predicates"])
    for predicate in instance["predicates"]:
        validate_predicate(predicate, points, lines)
        need(predicate_radius(predicate, points, lines) > 0,
             "false baseline predicate: " + predicate["id"])
    for structure in sequence(instance["structures"]):
        validate_structure(structure, points, lines)
    laws = [identifier(law) for law in sequence(instance["required_laws"])]
    unique(laws, "duplicate required laws")
    need(set(laws) <= LAWS, "unknown required law")
    by_id(instance["charts"])
    for chart in instance["charts"]:
        kind = chart.get("kind")
        if kind == "affine":
            record(chart, ["id", "kind", "matrix", "offset"])
            matrix(chart["matrix"], 2, 2)
            vector(chart["offset"], 2)
        elif kind == "projective":
            record(chart, ["id", "kind", "matrix"])
            matrix(chart["matrix"], 3, 3)
        elif kind == "log_x":
            record(chart, ["id", "kind", "base", "exponent_min", "exponent_max"])
            rational(chart["base"])
            integer(chart["exponent_min"])
            integer(chart["exponent_max"])
        else:
            raise Rejection("unknown chart kind")
    resolutions = [integer(n, 1) for n in sequence(instance["grid_resolutions"])]
    unique(resolutions, "duplicate grid resolutions")
    by_id(instance["regions"])
    by_id(instance["programs"])
    for region in instance["regions"]:
        record(region, ["id", "halfplanes"])
        for halfplane in sequence(region["halfplanes"]):
            record(halfplane, ["a", "b"])
            normal = vector(halfplane["a"], 2)
            need(any(normal), "zero region halfplane normal")
            rational(halfplane["b"])
    for program in instance["programs"]:
        record(program, ["id", "A", "b", "c"])
        sequence(program["c"], minimum=1)
        count = len(program["c"])
        vector(program["c"], count)
        sequence(program["A"], minimum=1)
        matrix(program["A"], len(program["A"]), count)
        vector(program["b"], len(program["A"]))
    return points, lines


def metadata(value):
    if "notes" in value:
        need(type(value["notes"]) is str, "notes must be a string")
    if "provenance" in value:
        need(type(value["provenance"]) is dict, "provenance must be a record")


def chart_scene(chart, instance, points, lines):
    """Return (reason, transformed points, transformed lines, exact law ledger)."""
    kind = chart["kind"]
    if kind == "log_x":
        base = rational(chart["base"])
        lower, upper = chart["exponent_min"], chart["exponent_max"]
        if base <= 1 or upper <= lower:
            return "log_parameters", None, None, None
        if lines:
            return "log_lines", None, None, None
        if any(p["kind"] not in {"order", "d2"} for p in instance["predicates"]):
            return "log_predicates", None, None, None
        if len({point[1] for point in points.values()}) > 1:
            return "log_not_1d", None, None, None
        powers = {base ** exponent: exponent for exponent in range(lower, upper + 1)}
        if any(point[0] not in powers for point in points.values()):
            return "log_domain", None, None, None
        transformed = {key: (Fraction(powers[point[0]] - lower, upper - lower), point[1])
                       for key, point in points.items()}
        transformed_lines = {}
        ledger = {"order_x", "root_order", "log_product", "segment_topology"}
    else:
        if kind == "affine":
            m = matrix(chart["matrix"], 2, 2)
            offset = vector(chart["offset"], 2)
            h = (m[0] + (offset[0],), m[1] + (offset[1],),
                 (Fraction(0), Fraction(0), Fraction(1)))
        else:
            h = matrix(chart["matrix"], 3, 3)
        determinant = det3(h)
        if not determinant:
            return "singular", None, None, None
        homogeneous = {key: tuple(dot(row, point + (Fraction(1),)) for row in h)
                       for key, point in points.items()}
        if kind == "projective" and any(value[2] <= 0 for value in homogeneous.values()):
            return "projective_horizon", None, None, None
        transformed = {key: (value[0] / value[2], value[1] / value[2])
                       for key, value in homogeneous.items()}
        transpose = tuple(zip(*h))
        transformed_lines = {key: solve_square(transpose, line) for key, line in lines.items()}
        ledger = set(PROJECTIVE_LAWS)
        if determinant > 0:
            ledger.add("orientation")
        if kind == "affine":
            ledger.add("affine_combination")
            if m[0][1] == 0 and m[0][0] > 0:
                ledger.update({"order_x", "root_order"})
            col0, col1 = (m[0][0], m[1][0]), (m[0][1], m[1][1])
            if dot(col0, col0) > 0 and dot(col0, col0) == dot(col1, col1) and dot(col0, col1) == 0:
                ledger.add("euclidean_similarity")
    missing = sorted(set(instance["required_laws"]) - ledger)
    if missing:
        return "missing_laws:" + ",".join(missing), None, None, None
    if any(not (0 <= coordinate <= 1) for point in transformed.values() for coordinate in point):
        return "viewport", None, None, None
    # A finite chart may send an undrawn line to infinity. Target line_side cannot
    # then be interpreted as an affine line, so such a scene is not admitted.
    if any(line[0] == 0 and line[1] == 0 for line in transformed_lines.values()):
        return "projective_line_at_infinity", None, None, None
    for predicate in instance["predicates"]:
        if predicate_radius(predicate, transformed, transformed_lines) <= 0:
            return "predicate_false:" + predicate["id"], None, None, None
    return None, transformed, transformed_lines, sorted(ledger)


def expected_candidate(chart, instance, points, lines):
    reason, transformed, transformed_lines, ledger = chart_scene(chart, instance, points, lines)
    if reason is not None:
        return {"id": chart["id"], "valid": False, "reason": reason}
    margins = [(predicate["id"], min(Fraction(1), predicate_radius(predicate, transformed, transformed_lines)))
               for predicate in instance["predicates"]]
    mu = min((margin for _, margin in margins), default=Fraction(1))
    inverse = 1 / (2 * mu) if mu else None
    safe_grid = inverse.numerator // inverse.denominator + 1 if mu else None
    return {"id": chart["id"], "valid": True,
            "points": [{"id": key, "xy": [str(x) for x in point]} for key, point in transformed.items()],
            "lines": [{"id": key, "abc": [str(x) for x in line]} for key, line in transformed_lines.items()],
            "ledger": ledger,
            "margins": [{"id": key, "value": str(margin)} for key, margin in margins],
            "mu": str(mu), "kappa": str(1 / mu) if mu else "infinity", "grid_safe_N": safe_grid,
            "snaps": [{"N": n, "failed": snapped_failures(instance["predicates"], transformed,
                                                        transformed_lines, n)}
                      for n in instance["grid_resolutions"]]}


def optimization_problems(instance):
    result = []
    for region in instance["regions"]:
        rows, bounds = [], []
        for halfplane in region["halfplanes"]:
            a = vector(halfplane["a"], 2)
            rows.append(a + (abs(a[0]) + abs(a[1]),))
            bounds.append(rational(halfplane["b"]))
        rows.extend([tuple(Fraction(x) for x in row)
                     for row in [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (0, 0, -1)]])
        bounds.extend([Fraction(1), Fraction(0), Fraction(1), Fraction(0), Fraction(0)])
        result.append(("region:" + region["id"], rows, bounds, (Fraction(0), Fraction(0), Fraction(1))))
    for program in instance["programs"]:
        c = vector(program["c"], len(program["c"]))
        rows = matrix(program["A"], len(program["A"]), len(c))
        bounds = vector(program["b"], len(program["A"]))
        result.append(("program:" + program["id"], rows, bounds, c))
    return result


def verify_optimum(certificate, problem):
    name, rows, bounds, objective = problem
    record(certificate, ["id", "primal", "dual", "value"])
    need(certificate["id"] == name, "missing, reordered or duplicate optimum")
    primal = vector(certificate["primal"], len(objective))
    dual = vector(certificate["dual"], len(rows))
    value = rational(certificate["value"])
    need(all(dot(row, primal) <= bound for row, bound in zip(rows, bounds)), "primal infeasible: " + name)
    need(all(y >= 0 for y in dual), "negative dual multiplier: " + name)
    need(all(sum((row[j] * y for row, y in zip(rows, dual)), Fraction(0)) == objective[j]
             for j in range(len(objective))), "dual stationarity fails: " + name)
    need(dot(objective, primal) == value == dot(bounds, dual), "nonzero primal-dual gap or false value: " + name)


def verify(instance, report):
    points, lines = validate_instance(instance)
    record(report, ["schema", "instance_sha256", "id", "candidates", "best", "optima"], ["notes", "provenance"])
    need(report["schema"] == "q75.certificate.v1", "unknown certificate schema")
    metadata(report)
    need(report["id"] == instance["id"], "certificate instance ID mismatch")
    need(type(report["instance_sha256"]) is str and report["instance_sha256"] == input_hash(instance),
         "certificate instance hash mismatch")
    sequence(report["candidates"], len(instance["charts"]))
    expected = []
    for chart, candidate in zip(instance["charts"], report["candidates"]):
        reconstructed = expected_candidate(chart, instance, points, lines)
        need(canonical(candidate) == canonical(reconstructed), "candidate certificate mismatch: " + chart["id"])
        expected.append(reconstructed)
    admitted = [candidate for candidate in expected if candidate["valid"]]
    best = max(admitted, key=lambda candidate: rational(candidate["mu"]))["id"] if admitted else None
    need(type(report["best"]) is type(best) and report["best"] == best, "false best-chart claim")
    problems = optimization_problems(instance)
    sequence(report["optima"], len(problems))
    for certificate, problem in zip(report["optima"], problems):
        verify_optimum(certificate, problem)
    return expected


def main(arguments):
    query = arguments and arguments[0] == "--query"
    if query:
        need(len(arguments) == 6, "usage: checker.py --query INSTANCE REPORT CHART_ID EPSILON N")
        _, instance_path, report_path, chart_id, epsilon_text, resolution_text = arguments
    else:
        need(len(arguments) == 2, "usage: checker.py INSTANCE REPORT")
        instance_path, report_path = arguments
    instance, report = read_json(instance_path), read_json(report_path)
    candidates = verify(instance, report)
    if query:
        epsilon = rational(epsilon_text)
        need(epsilon >= 0, "epsilon must be nonnegative")
        need(re.fullmatch(r"[1-9][0-9]*", resolution_text) is not None, "N must be a positive canonical integer")
        resolution = int(resolution_text)
        matches = [candidate for candidate in candidates if candidate["id"] == chart_id and candidate["valid"]]
        need(len(matches) == 1, "query requires an admitted chart ID")
        candidate = matches[0]
        points = {point["id"]: vector(point["xy"], 2) for point in candidate["points"]}
        lines = {line["id"]: vector(line["abc"], 3) for line in candidate["lines"]}
        result = {"robust": epsilon < rational(candidate["mu"]),
                  "failed": snapped_failures(instance["predicates"], points, lines, resolution)}
    else:
        result = {"status": "ok", "id": instance["id"], "candidates": len(candidates),
                  "admitted": sum(candidate["valid"] for candidate in candidates),
                  "best": report["best"], "optima": len(report["optima"])}
    print(canonical(result))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (Rejection, OSError, ValueError, TypeError, KeyError, IndexError,
            ZeroDivisionError, OverflowError) as error:
        print(canonical({"status": "rejected", "error": str(error)}))
        sys.exit(1)
