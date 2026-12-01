#!/usr/bin/env python3
"""Independent exact Q72 certificate checker; Python stdlib, zero local imports.

The trust boundary is the raw JSON specification. Every certificate field is
recomputed, including all polynomial origins, signs, Sturm isolations, latch
states, full action images and the emitted behavior structure. Display labels
never supply evidence. Run with Python's isolated mode: python3 -I checker.py.
"""
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys


class CheckError(ValueError):
    """Malformed raw data or an unsupported certificate claim."""


def require(condition, message):
    if not condition:
        raise CheckError(message)


def rational(value):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, Fraction):
        return value
    require(type(value) is str and re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value),
            "expected an integer or rational string")
    try:
        parts = value.split("/")
        return Fraction(int(parts[0]), int(parts[1]) if len(parts) == 2 else 1)
    except (ValueError, ZeroDivisionError) as exc:
        raise CheckError("invalid rational") from exc


def ratstr(value):
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else str(value)


def sgn(value):
    return (value > 0) - (value < 0)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def json_types(value):
    if type(value) is dict:
        require(all(type(k) is str for k in value), "JSON keys must be strings")
        for item in value.values():
            json_types(item)
    elif type(value) is list:
        for item in value:
            json_types(item)
    else:
        require(value is None or type(value) in (str, int, bool),
                "floating-point and non-JSON values are forbidden")


def records(value, label):
    require(type(value) is list, label + " must be a list")
    ids = set()
    for item in value:
        require(type(item) is dict, label + " entries must be dictionaries")
        ident = item.get("id")
        require(type(ident) is str and ident and ident not in ids,
                label + " IDs must be nonempty and distinct")
        ids.add(ident)
    return value


# Multivariate polynomials: exponent tuple -> nonzero rational coefficient.
def poly_clean(poly):
    return {exponent: coefficient for exponent, coefficient in poly.items() if coefficient}


def poly_add(left, right):
    out = dict(left)
    for exponent, coefficient in right.items():
        out[exponent] = out.get(exponent, Fraction(0)) + coefficient
    return poly_clean(out)


def poly_scale(poly, coefficient):
    return poly_clean({exponent: value * coefficient for exponent, value in poly.items()})


def poly_mul(left, right):
    out = {}
    for a, x in left.items():
        for b, y in right.items():
            exponent = tuple(i + j for i, j in zip(a, b))
            out[exponent] = out.get(exponent, Fraction(0)) + x * y
    return poly_clean(out)


def poly_power(poly, exponent, dimension):
    out = {(0,) * dimension: Fraction(1)}
    while exponent:
        if exponent % 2:
            out = poly_mul(out, poly)
        exponent //= 2
        if exponent:
            poly = poly_mul(poly, poly)
    return out


def parse_expr(expr, variables):
    dimension = len(variables)
    zero = (0,) * dimension
    if type(expr) is str and expr in variables:
        exponent = [0] * dimension
        exponent[variables.index(expr)] = 1
        return {tuple(exponent): Fraction(1)}
    if type(expr) in (int, str):
        coefficient = rational(expr)
        return {zero: coefficient} if coefficient else {}
    require(type(expr) is list and expr and type(expr[0]) is str,
            "malformed polynomial expression")
    op, args = expr[0], expr[1:]
    if op in ("add", "mul"):
        out = {} if op == "add" else {zero: Fraction(1)}
        combine = poly_add if op == "add" else poly_mul
        for arg in args:
            out = combine(out, parse_expr(arg, variables))
        return out
    if op == "neg":
        require(len(args) == 1, "neg requires one argument")
        return poly_scale(parse_expr(args[0], variables), -1)
    if op == "sub":
        require(len(args) == 2, "sub requires two arguments")
        return poly_add(parse_expr(args[0], variables), poly_scale(parse_expr(args[1], variables), -1))
    if op == "pow":
        require(len(args) == 2 and type(args[1]) is int and args[1] >= 0,
                "pow requires a nonnegative integer exponent")
        return poly_power(parse_expr(args[0], variables), args[1], dimension)
    if op == "det":
        require(len(args) == 1 and type(args[0]) is list and args[0],
                "det requires a nonempty square matrix")
        rows = args[0]
        require(all(type(row) is list and len(row) == len(rows) for row in rows),
                "det matrix must be square")
        matrix = [[parse_expr(entry, variables) for entry in row] for row in rows]

        def laplace(matrix):
            if len(matrix) == 1:
                return matrix[0][0]
            out = {}
            for col, entry in enumerate(matrix[0]):
                if not entry:
                    continue
                minor = [row[:col] + row[col+1:] for row in matrix[1:]]
                term = poly_mul(entry, laplace(minor))
                out = poly_add(out, poly_scale(term, -1 if col % 2 else 1))
            return out

        return laplace(matrix)
    raise CheckError("unknown polynomial operator: " + op)


def poly_terms(poly):
    return [[ratstr(poly[exponent]), list(exponent)] for exponent in sorted(poly)]


def poly_eval(poly, point):
    total = Fraction(0)
    for exponent, coefficient in poly.items():
        value = coefficient
        for coordinate, power in zip(point, exponent):
            value *= coordinate ** power
        total += value
    return total


def derivative_bounds(poly, bounds, scale):
    dimension = len(bounds)
    maxima = [max(abs(a), abs(b)) for a, b in bounds]
    out = []
    for coordinate in range(dimension):
        total = Fraction(0)
        for powers, coefficient in poly.items():
            if not powers[coordinate]:
                continue
            term = abs(coefficient) * powers[coordinate] / scale
            for j, power in enumerate(powers):
                term *= maxima[j] ** (power - int(j == coordinate))
            total += term
        out.append(total)
    return out


# Univariate exact Euclidean algebra; arrays have ascending coefficients.
def qtrim(poly):
    out = [rational(value) for value in poly]
    while out and not out[-1]:
        out.pop()
    return out


def qadd(left, right):
    out = [Fraction(0)] * max(len(left), len(right))
    for index, value in enumerate(left):
        out[index] += value
    for index, value in enumerate(right):
        out[index] += value
    return qtrim(out)


def qmul(left, right):
    if not left or not right:
        return []
    out = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i+j] += a*b
    return qtrim(out)


def qpower(poly, exponent):
    out = [Fraction(1)]
    while exponent:
        if exponent % 2:
            out = qmul(out, poly)
        exponent //= 2
        if exponent:
            poly = qmul(poly, poly)
    return out


def qeval(poly, point):
    out = Fraction(0)
    for coefficient in reversed(poly):
        out = out * point + coefficient
    return out


def qderiv(poly):
    return qtrim([index * poly[index] for index in range(1, len(poly))])


def qdivmod(numerator, denominator):
    numerator, denominator = qtrim(numerator), qtrim(denominator)
    require(bool(denominator), "polynomial division by zero")
    quotient = [Fraction(0)] * max(0, len(numerator) - len(denominator) + 1)
    while numerator and len(numerator) >= len(denominator):
        shift = len(numerator) - len(denominator)
        factor = numerator[-1] / denominator[-1]
        quotient[shift] += factor
        for index, value in enumerate(denominator):
            numerator[index+shift] -= factor * value
        numerator = qtrim(numerator)
    return qtrim(quotient), numerator


def qmonic(poly):
    return [value / poly[-1] for value in poly] if poly else []


def qgcd(left, right):
    while right:
        left, right = right, qdivmod(left, right)[1]
    return qmonic(left)


def squarefree(poly):
    if len(poly) < 2:
        return qmonic(poly)
    gcd = qgcd(poly, qderiv(poly))
    quotient, remainder = qdivmod(poly, gcd)
    require(not remainder, "internal exact division failure")
    return qmonic(quotient)


def sturm(poly):
    if not poly:
        return []
    seq = [poly]
    derivative = qderiv(poly)
    if not derivative:
        return seq
    seq.append(derivative)
    while True:
        remainder = qdivmod(seq[-2], seq[-1])[1]
        if not remainder:
            return seq
        seq.append([-value for value in remainder])


def variations(seq, point):
    signs = [sgn(qeval(poly, point)) for poly in seq]
    signs = [sign for sign in signs if sign]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def restrict(poly, a, b):
    out = []
    for exponent, coefficient in poly.items():
        term = [coefficient]
        for start, end, power in zip(a, b, exponent):
            term = qmul(term, qpower([start, end-start], power))
        out = qadd(out, term)
    return out


def analyze(coefficients):
    """Complete exact sign set and distinct root isolation on closed [0,1]."""
    original = qtrim(coefficients)
    if not original:
        return {"kind": "identically_zero", "roots": [], "signs": [0], "endpoint_signs": [0, 0]}
    sf = squarefree(original)
    seq = sturm(sf)

    def count_open(a, b):
        return variations(seq, a) - variations(seq, b) - int(qeval(sf, b) == 0)

    # A stack avoids an artificial root-separation limit from recursion depth.
    intervals = []
    if qeval(original, Fraction(0)) == 0:
        intervals.append((Fraction(0), Fraction(0)))
    stack = [(Fraction(0), Fraction(1))]
    while stack:
        a, b = stack.pop()
        if a == b:
            intervals.append((a, b))
            continue
        count = count_open(a, b)
        require(count >= 0, "internal negative Sturm count")
        if not count:
            continue
        midpoint = (a+b) / 2
        if qeval(sf, midpoint) == 0:
            stack.extend([(midpoint, b), (midpoint, midpoint), (a, midpoint)])
        elif count == 1 and qeval(original, a) != 0 and qeval(original, b) != 0:
            intervals.append((a, b))
        else:
            stack.extend([(midpoint, b), (a, midpoint)])
    if qeval(original, Fraction(1)) == 0:
        intervals.append((Fraction(1), Fraction(1)))

    gcd_sequences = []
    repeated = qgcd(original, qderiv(original))
    while len(repeated) > 1:
        gcd_sequences.append(sturm(squarefree(repeated)))
        repeated = qgcd(repeated, qderiv(repeated))
    roots = []
    witnesses = {Fraction(0), Fraction(1)}
    previous = Fraction(0)
    for a, b in intervals:
        if a > previous:
            witnesses.add((a+previous) / 2)
        witnesses.update((a, b))
        if a == b:
            derivative = original
            multiplicity = 0
            while derivative and qeval(derivative, a) == 0:
                multiplicity += 1
                derivative = qderiv(derivative)
        else:
            multiplicity = 1 + sum(variations(g, a) - variations(g, b) for g in gcd_sequences)
        roots.append({"exact": ratstr(a) if a == b else None,
                      "interval": [ratstr(a), ratstr(b)], "multiplicity": multiplicity,
                      "event": "endpoint" if a == b and a in (0, 1) else
                               ("crossing" if multiplicity % 2 else "tangency")})
        previous = b
    if previous < 1:
        witnesses.add((previous + 1) / 2)
    signs = {sgn(qeval(original, point)) for point in witnesses}
    if roots:
        signs.add(0)
    return {"kind": "nonzero", "roots": roots, "signs": sorted(signs),
            "endpoint_signs": [sgn(qeval(original, Fraction(0))), sgn(qeval(original, Fraction(1)))]}


def validate_guard(guard, wall_ids):
    if type(guard) is bool:
        return
    require(type(guard) is dict, "guard must be a boolean or dictionary")
    if set(guard) == {"wall", "in"}:
        require(guard["wall"] in wall_ids, "guard names unknown wall")
        require(type(guard["in"]) is list and all(type(s) is int and s in (-1, 0, 1) for s in guard["in"]),
                "guard signs must lie in {-1,0,1}")
        return
    if len(guard) == 1:
        op = next(iter(guard))
        if op in ("all", "any"):
            require(type(guard[op]) is list, "guard children must be a list")
            for child in guard[op]:
                validate_guard(child, wall_ids)
            return
        if op == "not":
            validate_guard(guard[op], wall_ids)
            return
    raise CheckError("unknown or malformed guard")


def guard_value(guard, sign_by_id):
    if type(guard) is bool:
        return guard
    if "wall" in guard:
        return sign_by_id[guard["wall"]] in guard["in"]
    if "all" in guard:
        return all(guard_value(child, sign_by_id) for child in guard["all"])
    if "any" in guard:
        return any(guard_value(child, sign_by_id) for child in guard["any"])
    return not guard_value(guard["not"], sign_by_id)


def validate_scene(scene, variables, wall_ids):
    require(type(scene) is dict, "scene must be a dictionary")
    points = records(scene.get("points", []), "scene points")
    points_by_id = {}
    for point in points:
        require(type(point.get("xy")) is list and len(point["xy"]) == 2, "scene point needs two coordinates")
        points_by_id[point["id"]] = [parse_expr(expr, variables) for expr in point["xy"]]
        validate_guard(point.get("guard", True), wall_ids)
    for segment in records(scene.get("segments", []), "scene segments"):
        require(segment.get("a") in points_by_id and segment.get("b") in points_by_id,
                "scene segment names unknown endpoint")
        validate_guard(segment.get("guard", True), wall_ids)
    for polygon in records(scene.get("polygons", []), "scene polygons"):
        vertices = polygon.get("vertices")
        require(type(vertices) is list and len(vertices) >= 3 and all(p in points_by_id for p in vertices),
                "scene polygon needs at least three known vertices")
        validate_guard(polygon.get("guard", True), wall_ids)
    handles = scene.get("handles", [])
    require(type(handles) is list, "scene handles must be a list")
    for handle in handles:
        require(type(handle) is dict and handle.get("point") in points_by_id, "handle names unknown point")
        indexes = handle.get("variables")
        require(type(indexes) is list and len(indexes) == 2 and all(type(i) is int and -1 <= i < len(variables) for i in indexes),
                "handle variable indices invalid")
        active_axes = [index for index in indexes if index >= 0]
        require(len(set(active_axes)) == len(active_axes), "handle axes must name distinct parameters")
        for coordinate, index in zip(points_by_id[handle["point"]], indexes):
            if index != -1:
                require(coordinate == parse_expr(variables[index], variables),
                        "handle coordinate must equal its indicated variable")
    if "view" in scene:
        require(type(scene["view"]) is list and len(scene["view"]) == 4, "scene view needs four values")
        a, b, c, d = map(rational, scene["view"])
        require(a < b and c < d, "scene view bounds must increase")


def prepare(spec):
    json_types(spec)
    require(type(spec) is dict and spec.get("schema") == "q72-1", "unsupported raw specification schema")
    variables = spec.get("variables")
    require(type(variables) is list and variables and all(type(v) is str and v for v in variables),
            "variables must be nonempty strings")
    require(len(set(variables)) == len(variables), "variable names must be distinct")
    require(all(not re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", v) for v in variables),
            "variable names cannot be rational literals")
    raw_bounds = spec.get("bounds")
    require(type(raw_bounds) is list and len(raw_bounds) == len(variables), "wrong bounds dimension")
    bounds = []
    for pair in raw_bounds:
        require(type(pair) is list and len(pair) == 2, "bound must have two endpoints")
        lo, hi = map(rational, pair)
        require(lo < hi, "bound endpoints must strictly increase")
        bounds.append((lo, hi))
    eta = rational(spec.get("eta"))
    require(eta > 0, "eta must be positive")
    walls = []
    for wall in records(spec.get("walls", []), "walls"):
        scale = rational(wall.get("scale", "1"))
        require(scale > 0, "wall scale must be positive")
        poly = parse_expr(wall.get("expr"), variables)
        db = derivative_bounds(poly, bounds, scale)
        walls.append({"id": wall["id"], "poly": poly, "scale": scale, "db": db, "L": sum(db, Fraction(0))})
    facts = records(spec.get("facts", []), "facts")
    wall_ids = {wall["id"] for wall in walls}
    for fact in facts:
        require("guard" in fact, "fact requires a guard")
        validate_guard(fact["guard"], wall_ids)
    event_rules = spec.get("event_rules", [])
    require(type(event_rules) is list, "event_rules must be a list")
    for rule in event_rules:
        require(type(rule) is dict and rule.get("wall") in wall_ids, "event rule names unknown wall")
        require(type(rule.get("action")) is str and rule["action"], "event rule requires an action ID")
        for stage in ("before", "at", "after"):
            validate_guard(rule.get(stage, True), wall_ids)
    validate_scene(spec.get("scene", {}), variables, wall_ids)
    return {"spec": spec, "variables": variables, "bounds": bounds, "eta": eta,
            "walls": walls, "facts": facts, "event_rules": event_rules}


def point_checked(context, raw):
    require(type(raw) is list and len(raw) == len(context["variables"]), "point dimension mismatch")
    point = list(map(rational, raw))
    require(all(lo <= value <= hi for value, (lo, hi) in zip(point, context["bounds"])),
            "point lies outside the certified domain")
    return point


def fact_state(context, signs):
    signs_by_id = {wall["id"]: sign for wall, sign in zip(context["walls"], signs)}
    return [fact["id"] for fact in context["facts"] if guard_value(fact["guard"], signs_by_id)]


def point_values(context, point):
    return [poly_eval(wall["poly"], point) / wall["scale"] for wall in context["walls"]]


def sample_result(context, sample):
    point = point_checked(context, sample.get("point"))
    values = point_values(context, point)
    signs = list(map(sgn, values))
    radius = Fraction(0)
    if all(signs):
        distances = [distance for value, (lo, hi) in zip(point, context["bounds"]) for distance in (value-lo, hi-value)]
        distances.extend(abs(value) / wall["L"] for value, wall in zip(values, context["walls"]) if wall["L"])
        radius = min(distances) / 2
    return {"id": sample["id"], "point": list(map(ratstr, point)), "values": list(map(ratstr, values)),
            "signs": signs, "facts": fact_state(context, signs), "patch_radius": ratstr(radius)}


def replay(context, raw_points):
    require(type(raw_points) is list, "trace points must be a list")
    states = []
    retained = None
    for raw in raw_points:
        point = point_checked(context, raw)
        values = point_values(context, point)
        actual = list(map(sgn, values))
        updated = retained is None
        if retained is None:
            retained = list(actual)
        elif all(actual):
            changed = [i for i, (a, r) in enumerate(zip(actual, retained)) if a != r]
            if changed and all(abs(values[i]) >= context["eta"] for i in changed):
                retained = list(actual)
                updated = True
        states.append({"point": list(map(ratstr, point)), "actual_signs": actual,
                       "retained_signs": list(retained), "actual_state": fact_state(context, actual),
                       "retained_state": fact_state(context, retained), "updated": updated})
    return states


def trace_states(spec, points):
    return replay(prepare(spec), points)


RELATION_SIGNS = {">": {1}, ">=": {0, 1}, "=": {0}, "<=": {-1, 0}, "<": {-1}}


def invariants_checked(context, raw):
    out = []
    for invariant in records(raw, "invariants"):
        relation = invariant.get("relation")
        require(type(relation) is str and relation in RELATION_SIGNS, "unsupported invariant relation")
        out.append((invariant["id"], parse_expr(invariant.get("expr"), context["variables"]), relation))
    return out


def joint_partition(context, polynomials):
    """Order all wall events by one square-free union polynomial."""
    union = [Fraction(1)]
    membership_sequences = []
    for poly in polynomials:
        if len(poly) > 1:
            sf = squarefree(poly)
            common = qgcd(union, sf)
            extra, remainder = qdivmod(sf, common)
            require(not remainder, "internal joint polynomial division failure")
            union = qmonic(qmul(union, extra))
            membership_sequences.append(sturm(sf))
        else:
            membership_sequences.append(None)
    roots = analyze(union)["roots"]
    events = []
    wall_ids = [wall["id"] for wall in context["walls"]]

    def signs_at(t):
        return None if t is None else [sgn(qeval(poly, t)) for poly in polynomials]

    for index, root in enumerate(roots):
        lo, hi = map(rational, root["interval"])
        exact = root["exact"] is not None
        if exact:
            participants = [bool(poly) and qeval(poly, lo) == 0 for poly in polynomials]
            previous = rational(roots[index-1]["interval"][1]) if index else Fraction(0)
            following = rational(roots[index+1]["interval"][0]) if index+1 < len(roots) else Fraction(1)
            before_t = None if lo == 0 else (previous+lo) / 2
            after_t = None if lo == 1 else (lo+following) / 2
        else:
            participants = [bool(seq) and variations(seq, lo) - variations(seq, hi) == 1
                            for seq in membership_sequences]
            before_t, after_t = lo, hi
        before, after = signs_at(before_t), signs_at(after_t)
        at = [0 if member else sgn(qeval(poly, (lo+hi) / 2))
              for member, poly in zip(participants, polynomials)]
        participating_ids = [ident for ident, member in zip(wall_ids, participants) if member]
        actions = []
        matched_walls = set()
        if before is not None and after is not None:
            sign_maps = {"before": dict(zip(wall_ids, before)), "at": dict(zip(wall_ids, at)),
                         "after": dict(zip(wall_ids, after))}
            for rule in context["event_rules"]:
                if rule["wall"] in participating_ids and all(
                        guard_value(rule.get(stage, True), sign_maps[stage]) for stage in sign_maps):
                    actions.append(rule["action"])
                    matched_walls.add(rule["wall"])
        action_status = ("none" if not actions else "ambiguous_simultaneous" if len(matched_walls) > 1
                         else "ambiguous_rules" if len(actions) > 1 else "ordered")
        events.append({"root": root, "walls": participating_ids,
                       "before_signs": before, "at_signs": at, "after_signs": after,
                       "before_state": fact_state(context, before) if before is not None else None,
                       "at_state": fact_state(context, at),
                       "after_state": fact_state(context, after) if after is not None else None,
                       "actions": actions, "action_status": action_status})
    return {"polynomial": list(map(ratstr, union)), "events": events,
            "wall_following": [ident for ident, poly in zip(wall_ids, polynomials) if not poly]}


def path_edges(context, vertices, invariants):
    require(type(vertices) is list and len(vertices) >= 2, "path needs at least two vertices")
    points = [point_checked(context, point) for point in vertices]
    invs = invariants_checked(context, invariants)
    edges = []
    for index, (a, b) in enumerate(zip(points, points[1:])):
        wall_results = []
        restrictions = []
        for wall in context["walls"]:
            polynomial = restrict(wall["poly"], a, b)
            restrictions.append(polynomial)
            result = analyze(polynomial)
            wall_results.append({"id": wall["id"], "polynomial": list(map(ratstr, polynomial)),
                                 "stratum": "finite_events" if polynomial else "wall_following", "analysis": result})
        invariant_results = []
        for ident, poly, relation in invs:
            polynomial = restrict(poly, a, b)
            result = analyze(polynomial)
            invariant_results.append({"id": ident, "polynomial": list(map(ratstr, polynomial)),
                                      "relation": relation, "analysis": result,
                                      "holds": set(result["signs"]) <= RELATION_SIGNS[relation]})
        edges.append({"index": index, "a": list(map(ratstr, a)), "b": list(map(ratstr, b)),
                      "walls": wall_results, "invariants": invariant_results,
                      "joint": joint_partition(context, restrictions)})
    return edges


def legal_edges(edges):
    return all(invariant["holds"] for edge in edges for invariant in edge["invariants"])


def freely_reduce(word):
    out = []
    for letter in word:
        if out and out[-1] == -letter:
            out.pop()
        else:
            out.append(letter)
    return out


def substitute(word, action):
    result = []
    for letter in word:
        image = action[abs(letter)-1]
        result.extend(image if letter > 0 else [-value for value in reversed(image)])
    return freely_reduce(result)


def corner_result(corner):
    kind, degree = corner.get("kind"), corner.get("degree")
    require(kind in ("finite_action", "free_group_action"), "unknown corner action kind")
    require(type(degree) is int and degree > 0, "corner degree must be a positive integer")
    generators = corner.get("generators")
    require(type(generators) is dict and all(type(k) is str and k for k in generators),
            "corner generators must be an ID dictionary")
    if kind == "finite_action":
        identity = list(range(degree))
        for action in generators.values():
            require(type(action) is list and all(type(i) is int for i in action) and sorted(action) == identity,
                    "finite generator must be a permutation")
    else:
        identity = [[i+1] for i in range(degree)]
        for action in generators.values():
            require(type(action) is list and len(action) == degree, "free action needs one image per basis generator")
            for word in action:
                require(type(word) is list and all(type(i) is int and 0 < abs(i) <= degree for i in word),
                        "free group letters must be nonzero signed basis indices")
                require(freely_reduce(word) == word, "free group generator images must be reduced")

    def compose(word):
        require(type(word) is list and all(type(g) is str and g in generators for g in word),
                "action word names an undefined generator")
        action = identity
        for gen in word:
            next_action = generators[gen]
            action = [next_action[i] for i in action] if kind == "finite_action" else [substitute(w, next_action) for w in action]
        return action

    lhs, rhs = compose(corner.get("lhs")), compose(corner.get("rhs"))
    expect = corner.get("expect")
    require(expect in ("equal", "different"), "corner expect must be equal or different")
    checks = []
    inverses = corner.get("inverses", [])
    require(type(inverses) is list, "inverses must be a list")
    for pair in inverses:
        require(type(pair) is list and len(pair) == 2, "inverse pair needs two IDs")
        left, right = compose(pair), compose(list(reversed(pair)))
        checks.append({"pair": pair, "left": left, "right": right, "holds": left == identity and right == identity})
    equal = lhs == rhs
    return {"id": corner["id"], "kind": kind, "degree": degree, "lhs": lhs, "rhs": rhs,
            "equal": equal, "expect": expect, "holds": (equal == (expect == "equal")) and all(c["holds"] for c in checks),
            "inverse_checks": checks}


def bind_corner_paths(context, corner, certificate, paths):
    if "lhs_path" not in corner and "rhs_path" not in corner:
        return
    require("lhs_path" in corner and "rhs_path" in corner, "corner path binding needs both paths")
    raw_paths = {path["id"]: path for path in context["spec"].get("paths", [])}
    compiled_paths = {path["id"]: path for path in paths}
    bound_words = []
    endpoints = []
    unambiguous = True
    paths_legal = True
    for side in ("lhs", "rhs"):
        ident = corner[side + "_path"]
        require(type(ident) is str and ident in raw_paths, "corner binding names an unknown path")
        vertices = raw_paths[ident]["vertices"]
        for vertex in vertices:
            point = point_checked(context, vertex)
            require(all(point_values(context, point)),
                    "corner binding requires every path vertex off every wall")
        endpoints.append((point_checked(context, vertices[0]), point_checked(context, vertices[-1])))
        paths_legal = paths_legal and compiled_paths[ident]["legal"]
        unambiguous = unambiguous and all(event["action_status"] in ("none", "ordered")
            for edge in compiled_paths[ident]["edges"] for event in edge["joint"]["events"])
        bound_words.append([action for edge in compiled_paths[ident]["edges"]
                            for event in edge["joint"]["events"] for action in event["actions"]])
    require(endpoints[0] == endpoints[1], "corner paths must have identical start and end points")
    holds = paths_legal and unambiguous and bound_words[0] == corner["lhs"] and bound_words[1] == corner["rhs"]
    certificate["path_binding"] = {"lhs_path": corner["lhs_path"], "rhs_path": corner["rhs_path"],
                                   "lhs_actions": bound_words[0], "rhs_actions": bound_words[1], "holds": holds}
    certificate["holds"] = certificate["holds"] and holds


def behavior(spec):
    ids = lambda key: [entry["id"] for entry in spec.get(key, [])]
    return [
        {"op": "chamber_leaf", "variables": spec["variables"], "walls": ids("walls"), "facts": ids("facts")},
        {"op": "wall_transition", "walls": ids("walls"), "paths": ids("paths")},
        {"op": "between_homotopy", "homotopies": ids("homotopies")},
        {"op": "hysteresis_band", "eta": ratstr(rational(spec["eta"])), "policy": "atomic_sign_vector", "traces": ids("traces")},
        {"op": "branch_switch", "corners": ids("corners")},
        {"op": "floating_anchor", "variables": spec["variables"]},
    ]


def homotopy_candidates(context, homotopy):
    require(("candidates" in homotopy) != ("search" in homotopy),
            "homotopy must specify exactly one of candidates and search")
    if "candidates" in homotopy:
        candidates = homotopy["candidates"]
        require(type(candidates) is list, "homotopy candidates must be a list")
        return candidates
    search = homotopy["search"]
    require(type(search) is dict, "homotopy search must be a dictionary")
    subdivisions = search.get("subdivisions")
    require(type(subdivisions) is int and 2 <= subdivisions <= 8,
            "search subdivisions must be an integer from 2 to 8")
    start = point_checked(context, search.get("start"))
    end = point_checked(context, search.get("end"))
    axes = [[lo + (hi-lo) * Fraction(index, subdivisions) for index in range(1, subdivisions)]
            for lo, hi in context["bounds"]]
    candidates = [{"vertices": [start, end]}]
    for waypoint in itertools.product(*axes):
        waypoint = list(waypoint)
        if waypoint != start and waypoint != end:
            candidates.append({"vertices": [start, waypoint, end]})
    return candidates


def derive(spec):
    context = prepare(spec)
    result = {"schema": "q72-cert-1", "spec_sha256": hashlib.sha256(canonical(spec).encode("utf-8")).hexdigest()}
    result["walls"] = [{"id": wall["id"], "terms": poly_terms(wall["poly"]), "scale": ratstr(wall["scale"]),
                        "derivative_bounds": list(map(ratstr, wall["db"])), "lipschitz": ratstr(wall["L"])} for wall in context["walls"]]
    result["samples"] = [sample_result(context, sample) for sample in records(spec.get("samples", []), "samples")]
    paths = []
    for path in records(spec.get("paths", []), "paths"):
        edges = path_edges(context, path.get("vertices"), path.get("invariants", []))
        paths.append({"id": path["id"], "edges": edges, "legal": legal_edges(edges)})
    result["paths"] = paths
    homotopies = []
    for homotopy in records(spec.get("homotopies", []), "homotopies"):
        raw_candidates = homotopy_candidates(context, homotopy)
        shared_invariants = homotopy.get("invariants", [])
        invariants_checked(context, shared_invariants)
        candidates = []
        transition_endpoints = None
        for index, candidate in enumerate(raw_candidates):
            require(type(candidate) is dict, "homotopy candidate must be a dictionary")
            vertices = candidate.get("vertices")
            require(type(vertices) is list and len(vertices) >= 2, "homotopy candidate needs at least two vertices")
            endpoints = (point_checked(context, vertices[0]), point_checked(context, vertices[-1]))
            if transition_endpoints is None:
                transition_endpoints = endpoints
            require(endpoints == transition_endpoints, "homotopy candidates must have identical start and end points")
            extras = candidate.get("invariants", [])
            require(type(extras) is list, "candidate invariants must be a list")
            edges = path_edges(context, candidate.get("vertices"), shared_invariants + extras)
            vertices = [list(map(ratstr, point_checked(context, point))) for point in candidate["vertices"]]
            candidates.append({"index": index, "vertices": vertices, "edges": edges, "legal": legal_edges(edges)})
        selected = next((c["index"] for c in candidates if c["legal"]), None)
        homotopies.append({"id": homotopy["id"], "candidates": candidates, "selected": selected,
                           "status": "certified" if selected is not None else "no_legal_candidate"})
    result["homotopies"] = homotopies
    result["traces"] = [{"id": trace["id"], "states": replay(context, trace.get("points"))}
                        for trace in records(spec.get("traces", []), "traces")]
    result["corners"] = []
    for corner in records(spec.get("corners", []), "corners"):
        certificate = corner_result(corner)
        bind_corner_paths(context, corner, certificate, paths)
        result["corners"].append(certificate)
    result["behavior"] = behavior(spec)
    return result


def first_difference(expected, supplied, path="certificate"):
    if type(expected) is not type(supplied):
        return path + ": JSON type mismatch"
    if type(expected) is dict:
        if set(expected) != set(supplied):
            return path + ": field set mismatch"
        for key in expected:
            difference = first_difference(expected[key], supplied[key], path + "." + key)
            if difference:
                return difference
    elif type(expected) is list:
        if len(expected) != len(supplied):
            return path + ": list length mismatch"
        for index, (a, b) in enumerate(zip(expected, supplied)):
            difference = first_difference(a, b, path + "[" + str(index) + "]")
            if difference:
                return difference
    elif expected != supplied:
        return path + ": differs from independently derived value"
    return None


def verify(spec, certificate):
    json_types(certificate)
    expected = derive(spec)
    difference = first_difference(expected, certificate)
    require(difference is None, difference)
    return True


def load_json(path):
    def distinct_pairs(pairs):
        out = {}
        for key, value in pairs:
            require(key not in out, "duplicate JSON key: " + key)
            out[key] = value
        return out

    def no_float(value):
        raise CheckError("floating-point JSON values are forbidden: " + value)

    with Path(path).open(encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=distinct_pairs, parse_float=no_float, parse_constant=no_float)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true", help="derive exact sampled latch states from spec and point-list files")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    try:
        if args.trace:
            require(len(args.files) == 2, "--trace requires spec.json and trace_points.json")
            print(canonical(trace_states(load_json(args.files[0]), load_json(args.files[1]))))
            return 0
        if args.files:
            require(len(args.files) == 2, "provide both raw spec and certificate")
            verify(load_json(args.files[0]), load_json(args.files[1]))
            print("PASS " + str(args.files[0]))
            return 0
        root = Path(__file__).resolve().parent
        worlds = sorted((root / "worlds").glob("*.json"))
        require(bool(worlds), "no worlds found")
        for world in worlds:
            cert = root / "certificates" / (world.stem + ".json")
            verify(load_json(world), load_json(cert))
            print("PASS " + world.name)
        print("PASS all " + str(len(worlds)) + " independent certificate checks")
        return 0
    except (CheckError, KeyError, TypeError, OSError, ValueError) as exc:
        print("FAIL " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
