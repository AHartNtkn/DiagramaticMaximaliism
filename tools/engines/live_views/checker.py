#!/usr/bin/env python3
"""Independent Q61 proof and transition checker; Python standard library only.

This file deliberately imports no producer, compiler, backend, or sibling module.
"""
import argparse
import copy
import hashlib
import itertools
import json
import re
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path


class Rejected(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Rejected(message)


def record(value, fields, where):
    require(type(value) is dict, where + " must be an object")
    require(set(value) == set(fields), where + " has unexpected or missing keys")


def integer(value, where):
    require(type(value) is int, where + " must be an integer")
    return value


def rational(value, where="rational"):
    require(type(value) is str, where + " must be a canonical rational string")
    try:
        result = Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise Rejected(where + " is not rational") from error
    require(str(result) == value, where + " is not canonical")
    return result


def input_rational(value, where="input"):
    require(type(value) is str and re.fullmatch(r"[+-]?\d+(?:/[1-9]\d*)?", value.strip(" \t\r\n\v\f"), flags=re.ASCII) is not None,
            where + " must be an integer or fraction")
    return Fraction(value.strip(" \t\r\n\v\f"))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def same(actual, expected, where):
    require(canonical(actual) == canonical(expected), where + " disagrees with independently computed mathematics")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def load_json(path):
    def invalid(value):
        raise Rejected("nonfinite JSON constant: " + value)
    with open(path, "r", encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=unique_object, parse_constant=invalid)


def bounded_layout(value, enabled=True):
    value = rational(value, "layout")
    require(-1 <= value <= 1, "layout outside [-1,1]")
    require(enabled or value == 0, "layout handle is disabled")
    return value


def table_at(spec, state):
    result = [row[:] for row in spec["tables"][state["base"]]["cells"]]
    if state["edit"] is not None:
        a, b, c = state["edit"]
        result[a][b] = c
    return result


def algebra_observe(spec, state):
    table = table_at(spec, state)
    n = len(table)
    identity = next((e for e in range(n)
                     if all(table[e][a] == a and table[a][e] == a for a in range(n))), None)
    left = next(([a, b, c, table[a][b]]
                 for a in range(n) for b in range(n) for c in range(b + 1, n)
                 if table[a][b] == table[a][c]), None)
    right = next(([a, b, c, table[b][a]]
                  for a in range(n) for b in range(n) for c in range(b + 1, n)
                  if table[b][a] == table[c][a]), None)
    assoc = next(([a, b, c, table[table[a][b]][c], table[a][table[b][c]]]
                  for a in range(n) for b in range(n) for c in range(n)
                  if table[table[a][b]][c] != table[a][table[b][c]]), None)
    return {"table": table, "identity": identity, "left_cancel": left is None,
            "right_cancel": right is None, "associative": assoc is None,
            "assoc_witness": assoc, "left_collision": left, "right_collision": right,
            "translations": copy.deepcopy(table), "order": state["order"][:], "layout": state["layout"]}


def order_relation(active, edges):
    relation = {(x, x) for x in active} | {tuple(edge) for edge in edges}
    for z in active:
        incoming = [x for x in active if (x, z) in relation]
        outgoing = [y for y in active if (z, y) in relation]
        relation.update((x, y) for x in incoming for y in outgoing)
    return relation


def cover_pairs(active, relation):
    return [[x, y] for x in active for y in active if x != y and (x, y) in relation
            and not any(z != x and z != y and (x, z) in relation and (z, y) in relation for z in active)]


def rational_rank(rows, width):
    matrix = [[Fraction(x) for x in row] for row in rows]
    height, rank = len(matrix), 0
    for col in range(width):
        pivot = next((r for r in range(rank, height) if matrix[r][col]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        divisor = matrix[rank][col]
        matrix[rank] = [entry / divisor for entry in matrix[rank]]
        for r in range(rank + 1, height):
            factor = matrix[r][col]
            if factor:
                matrix[r] = [u - factor * v for u, v in zip(matrix[r], matrix[rank])]
        rank += 1
        if rank == height:
            break
    return rank


def order_complex(active, relation):
    simplices = []
    for size in range(1, len(active) + 1):
        level = [list(chain) for chain in itertools.combinations(active, size)
                 if all((chain[i], chain[i + 1]) in relation for i in range(size - 1))]
        if not level:
            break
        simplices.append(level)
    ranks = [0]
    for dim in range(1, len(simplices)):
        lower = {tuple(face): index for index, face in enumerate(simplices[dim - 1])}
        columns = simplices[dim]
        matrix = [[0] * len(columns) for _ in lower]
        for col, simplex in enumerate(columns):
            for i in range(len(simplex)):
                face = tuple(simplex[:i] + simplex[i + 1:])
                matrix[lower[face]][col] = -1 if i % 2 else 1
        ranks.append(rational_rank(matrix, len(columns)))
    ranks.append(0)
    betti = [len(simplices[k]) - ranks[k] - ranks[k + 1] for k in range(len(simplices))]
    while len(betti) > 1 and betti[-1] == 0:
        betti.pop()
    return {"simplices": simplices, "boundary_ranks": ranks}, betti or [0]


def beat_records(active, relation):
    records = []
    for x in active:
        upper = [y for y in active if y != x and (x, y) in relation]
        lower = [y for y in active if y != x and (y, x) in relation]
        up = next((y for y in upper if all((y, z) in relation for z in upper)), None)
        down = next((y for y in lower if all((z, y) in relation for z in lower)), None)
        if up is not None:
            records.append({"point": x, "kind": "up", "target": up})
        if down is not None:
            records.append({"point": x, "kind": "down", "target": down})
    return records


def order_observe(spec, state):
    active = state["active"]
    relation = order_relation(active, state["edges"])
    opens = []
    present = set(active)
    for mask in range(1 << spec["n"]):
        subset = {x for x in range(spec["n"]) if mask & (1 << x)}
        if not subset <= present:
            continue
        if all(y in subset for x in subset for y in active if (y, x) in relation):
            opens.append(sorted(subset))
    _, betti = order_complex(active, relation)
    return {"active": active[:], "closure": [list(pair) for pair in sorted(relation)],
            "covers": cover_pairs(active, relation), "opens": opens,
            "beats": beat_records(active, relation), "betti": betti, "layout": state["layout"]}


def probability_observe(spec, state):
    u = rational(state["u"])
    probabilities = []
    for i in range(8):
        bits = ((i >> 2) & 1, (i >> 1) & 1, i & 1)
        if state["arm"] == "fiber":
            probabilities.append((1 + u * (-1 if sum(bits) % 2 else 1)) / 8)
        else:
            probabilities.append((1 + 3 * u) / 8 if i in (0, 7) else (1 - u) / 8)
    pairs = []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        projection = [Fraction(0)] * 4
        for i, mass in enumerate(probabilities):
            bits = ((i >> 2) & 1, (i >> 1) & 1, i & 1)
            projection[2 * bits[a] + bits[b]] += mass
        pairs.append(projection)
    singletons = []
    for a in range(3):
        projection = [Fraction(0)] * 2
        for i, mass in enumerate(probabilities):
            projection[(i >> (2 - a)) & 1] += mass
        singletons.append(projection)
    markov = all(probabilities[4 * x + 2 * y + z] * singletons[2][z]
                 == pairs[1][2 * x + z] * pairs[2][2 * y + z]
                 for x in range(2) for y in range(2) for z in range(2))
    reference = [Fraction(1, 4) if i.bit_count() % 2 == 0 else Fraction(0) for i in range(8)]
    sign = 0 if not u else (-1 if state["arm"] == "fiber" else 1)
    return {"probabilities": [str(p) for p in probabilities],
            "pairs": [[str(p) for p in row] for row in pairs],
            "singletons": [[str(p) for p in row] for row in singletons],
            "joint_equal_reference": probabilities == reference,
            "interaction_sign": sign, "markov": markov,
            "arm": state["arm"], "u": state["u"], "layout": state["layout"]}


def potential(spec, q):
    return input_rational(spec["b"]) * q ** 4 / 4 - input_rational(spec["a"]) * q ** 2 / 2


def mechanical_observe(spec, state):
    a, b = input_rational(spec["a"]), input_rational(spec["b"])
    energy, gamma, q = (rational(state[key]) for key in ("energy", "gamma", "q"))
    minimum = -a * a / (4 * b)
    if energy < minimum:
        level = "empty"
    elif energy == minimum:
        level = "two_points"
    elif energy < 0:
        level = "two_loops"
    elif energy == 0:
        level = "figure_eight"
    else:
        level = "one_loop"
    if not gamma:
        well = "center"
    elif gamma * gamma < 8 * a:
        well = "focus"
    elif gamma * gamma == 8 * a:
        well = "critical_node"
    else:
        well = "node"
    p_squared = 2 * (energy - potential(spec, q))
    valid = p_squared >= 0
    return {"energy": state["energy"], "gamma": state["gamma"], "q": state["q"],
            "sheet": state["sheet"], "p_squared": str(p_squared), "marker_valid": valid,
            "level_type": level, "well_type": well, "flow_conserves": not gamma,
            "energy_derivative": str(-gamma * p_squared) if valid else None, "layout": state["layout"]}


# The exact polynomial routines below use ascending coefficients throughout.
def poly(coefficients):
    result = [Fraction(x) for x in coefficients]
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result or [Fraction(0)]


def padd(left, right):
    return poly([(left[i] if i < len(left) else 0) + (right[i] if i < len(right) else 0)
                 for i in range(max(len(left), len(right)))])


def pneg(value):
    return [-x for x in value]


def psub(left, right):
    return padd(left, pneg(right))


def pmul(left, right):
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            result[i + j] += x * y
    return poly(result)


def pscale(value, factor):
    return poly([factor * x for x in value])


def peval(value, argument):
    result = Fraction(0)
    for coefficient in reversed(value):
        result = result * argument + coefficient
    return result


def pderivative(value):
    return poly([i * value[i] for i in range(1, len(value))])


def pdivide(numerator, denominator):
    require(denominator != [0], "zero polynomial divisor")
    remainder = numerator[:]
    quotient = [Fraction(0)] * max(1, len(numerator) - len(denominator) + 1)
    while remainder != [0] and len(remainder) >= len(denominator):
        power = len(remainder) - len(denominator)
        coefficient = remainder[-1] / denominator[-1]
        quotient[power] += coefficient
        subtract = [Fraction(0)] * power + [coefficient * x for x in denominator]
        remainder = psub(remainder, subtract)
    return poly(quotient), remainder


def pgcd(left, right):
    while right != [0]:
        left, right = right, pdivide(left, right)[1]
    return pscale(left, 1 / left[-1]) if left != [0] else [Fraction(0)]


def square_free(value):
    if len(value) <= 1:
        return [Fraction(1)]
    return pscale(pdivide(value, pgcd(value, pderivative(value)))[0], 1 / value[-1])


def sturm(value):
    value = poly(value)
    if len(value) <= 1:
        return [value]
    sequence = [value, pderivative(value)]
    while sequence[-1] != [0]:
        remainder = pdivide(sequence[-2], sequence[-1])[1]
        if remainder == [0]:
            break
        sequence.append(pneg(remainder))
    return sequence


def sign(value):
    return (value > 0) - (value < 0)


def side_sign(value, at, side):
    degree = 0
    while value != [0]:
        observed = peval(value, at)
        if observed:
            return sign(observed) * (side ** degree)
        value = pderivative(value)
        degree += 1
    return 0


def variation(sequence, at, side=0):
    signs = [side_sign(value, at, side) if side else sign(peval(value, at)) for value in sequence]
    signs = [value for value in signs if value]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def roots_open(value, low, high):
    if len(value) <= 1 or low >= high:
        return 0
    sequence = sturm(value)
    return variation(sequence, low, 1) - variation(sequence, high, -1)


def algebraic_sign(value, defining, low, high):
    if value == [0]:
        return 0
    if low == high:
        return sign(peval(value, low))
    common = pgcd(value, defining)
    if len(common) > 1 and roots_open(common, low, high):
        return 0
    while True:
        if peval(value, low) and peval(value, high) and roots_open(value, low, high) == 0:
            return sign(peval(value, low))
        middle = (low + high) / 2
        if peval(defining, middle) == 0:
            return sign(peval(value, middle))
        if roots_open(defining, low, middle):
            high = middle
        else:
            low = middle


def determinant(first, second):
    return psub(pmul(first[0], second[1]), pmul(first[1], second[0]))


def vector(first, second):
    return (psub(second[0], first[0]), psub(second[1], first[1]))


def norm_squared(direction):
    return padd(pmul(direction[0], direction[0]), pmul(direction[1], direction[1]))


def polynomial_atoms(spec):
    points = {point["id"]: (poly(point["x"]), poly(point["y"])) for point in spec["points"]}
    result = {}
    for predicate in spec["predicates"]:
        kind = predicate["type"]
        if kind in ("collinear", "orientation"):
            a, b, c = (points[label] for label in predicate["points"])
            atoms = [determinant(vector(a, b), vector(a, c))]
        elif kind == "parallel":
            (a, b), (c, d) = predicate["segments"]
            u, v = vector(points[a], points[b]), vector(points[c], points[d])
            atoms = [determinant(u, v), norm_squared(u), norm_squared(v)]
        elif kind == "coincident":
            a, b = (points[label] for label in predicate["points"])
            atoms = list(vector(a, b))
        elif kind == "reflection":
            atoms = []
            for a, b in predicate["pairs"]:
                atoms.extend([padd(points[a][0], points[b][0]), psub(points[a][1], points[b][1])])
        else:
            raise Rejected("unsupported polynomial predicate: " + str(kind))
        result[predicate["id"]] = atoms
    return result


def truth_from_signs(predicate, signs):
    kind = predicate["type"]
    if kind in ("collinear", "coincident", "reflection"):
        return all(value == 0 for value in signs)
    if kind == "parallel":
        return signs[0] == 0 and signs[1] > 0 and signs[2] > 0
    if kind == "orientation":
        return signs[0] == {"positive": 1, "negative": -1, "zero": 0}[predicate["relation"]]
    raise Rejected("unsupported predicate truth rule")


def polynomial_observe(spec, state):
    t = rational(state["t"])
    atoms = polynomial_atoms(spec)
    truths = {predicate["id"]: truth_from_signs(predicate, [sign(peval(p, t)) for p in atoms[predicate["id"]]])
              for predicate in spec["predicates"]}
    return {"t": state["t"],
            "points": [{"id": point["id"], "x": str(peval(poly(point["x"]), t)),
                        "y": str(peval(poly(point["y"]), t))} for point in spec["points"]],
            "predicates": truths, "task": truths[spec["task"]["predicate"]]}


def observe(spec, state):
    return {"algebra": algebra_observe, "order": order_observe,
            "probability": probability_observe, "mechanical": mechanical_observe,
            "polynomial_path": polynomial_observe}[spec["kind"]](spec, state)


def classify_truth_table(rows, initial_index=0):
    require(rows and 0 <= initial_index < len(rows), "invalid warrant truth table")
    selected = rows[initial_index]
    names = sorted(selected["predicates"])
    require(all(set(row["predicates"]) == set(names) for row in rows), "inconsistent predicate catalogue")
    disagreement = []
    for row in rows:
        if canonical(row["task"]) != canonical(selected["task"]):
            disagreement.append({name for name in names if row["predicates"][name] != selected["predicates"][name]})
    minimal = []
    for size in range(len(names) + 1):
        for candidate in itertools.combinations(names, size):
            subset = set(candidate)
            if any(set(previous) <= subset for previous in minimal):
                continue
            if all(subset & difference for difference in disagreement):
                minimal.append(list(candidate))
    classes = {}
    for name in names:
        if not selected["predicates"][name]:
            classes[name] = None
        elif all(row["predicates"][name] for row in rows):
            classes[name] = "Universal"
        elif any(name in certificate for certificate in minimal):
            classes[name] = "Discriminative"
        else:
            classes[name] = "Incidental"
    return {"minimal_certificates": minimal, "classes": classes}


def validate(spec):
    require(type(spec) is dict and type(spec.get("kind")) is str, "invalid source specification")
    kind = spec["kind"]
    common = {"id", "title", "kind", "layout_enabled"}
    additional = {"algebra": {"tables"}, "order": {"n", "relations", "editable_pairs"},
                  "probability": set(), "mechanical": {"a", "b"},
                  "polynomial_path": {"domain", "initial", "points", "predicates", "task"}}
    require(kind in additional, "unsupported mathematical language")
    record(spec, common | additional[kind], "source")
    require(all(type(spec[name]) is str and spec[name] for name in ("id", "title")), "source id and title must be nonempty strings")
    require(type(spec["layout_enabled"]) is bool, "layout_enabled must be Boolean")
    if kind == "algebra":
        require(type(spec["tables"]) is list and len(spec["tables"]) >= 2, "at least two tables are required")
        n = None
        for table in spec["tables"]:
            record(table, {"name", "cells"}, "table")
            require(type(table["name"]) is str and table["name"], "table name must be nonempty")
            cells = table["cells"]
            require(type(cells) is list and 3 <= len(cells) <= 8, "unsupported table size")
            n = len(cells) if n is None else n
            require(len(cells) == n, "table sizes differ")
            require(all(type(row) is list and len(row) == n for row in cells), "non-square table")
            require(all(type(value) is int and 0 <= value < n for row in cells for value in row), "table entry outside label set")
    elif kind == "order":
        n = integer(spec["n"], "n")
        require(3 <= n <= 8, "unsupported initial poset size")
        for field in ("relations", "editable_pairs"):
            require(type(spec[field]) is list, field + " must be a list")
            seen = set()
            for pair in spec[field]:
                require(type(pair) is list and len(pair) == 2, "invalid relation pair")
                a, b = pair
                require(type(a) is int and type(b) is int and 0 <= a < b < n, "generator violates fixed linear extension")
                require((a, b) not in seen, "duplicate relation pair")
                seen.add((a, b))
    elif kind == "mechanical":
        require(input_rational(spec["a"], "a") > 0 and input_rational(spec["b"], "b") > 0, "quartic parameters must be positive")
    elif kind == "polynomial_path":
        require(not spec["layout_enabled"], "polynomial path has no independent layout parameter")
        require(type(spec["domain"]) is list and len(spec["domain"]) == 2, "invalid parameter domain")
        low, high = [input_rational(value) for value in spec["domain"]]
        require(low <= input_rational(spec["initial"]) <= high, "initial parameter outside domain")
        require(type(spec["points"]) is list and 1 <= len(spec["points"]) <= 16, "unsupported point count")
        names = set()
        for point in spec["points"]:
            record(point, {"id", "x", "y"}, "point")
            require(type(point["id"]) is str and point["id"] and point["id"] not in names, "invalid or duplicate point id")
            names.add(point["id"])
            for coordinate in (point["x"], point["y"]):
                require(type(coordinate) is list and 1 <= len(coordinate) <= 7, "coordinate degree exceeds six")
                for value in coordinate:
                    input_rational(value, "coordinate coefficient")
        require(type(spec["predicates"]) is list and 1 <= len(spec["predicates"]) <= 12, "unsupported predicate count")
        predicates = set()
        for predicate in spec["predicates"]:
            require(type(predicate) is dict and type(predicate.get("type")) is str, "invalid predicate")
            ptype = predicate["type"]
            fields = {"collinear": {"points"}, "orientation": {"points", "relation"},
                      "parallel": {"segments"}, "coincident": {"points"},
                      "reflection": {"pairs", "axis"}}
            require(ptype in fields, "unsupported geometric predicate")
            record(predicate, {"id", "type"} | fields[ptype], "predicate")
            require(type(predicate["id"]) is str and predicate["id"] and predicate["id"] not in predicates, "invalid or duplicate predicate id")
            predicates.add(predicate["id"])
            if ptype in ("collinear", "orientation", "coincident"):
                selected = predicate["points"]
                require(type(selected) is list and len(selected) == (2 if ptype == "coincident" else 3), "wrong point selection size")
                require(all(type(name) is str and name in names for name in selected), "unknown point selector")
                if ptype == "orientation":
                    require(predicate["relation"] in ("positive", "negative", "zero"), "unknown orientation relation")
            else:
                pairs = predicate["segments"] if ptype == "parallel" else predicate["pairs"]
                require(type(pairs) is list and (len(pairs) == 2 if ptype == "parallel" else len(pairs) > 0), "invalid pair selector")
                require(all(type(pair) is list and len(pair) == 2 and all(type(name) is str and name in names for name in pair) for pair in pairs), "unknown pair selector")
                if ptype == "reflection":
                    require(predicate["axis"] == "vertical", "unsupported reflection axis")
                    selected = [name for a, b in pairs for name in ([a] if a == b else [a, b])]
                    require(len(selected) == len(set(selected)) and set(selected) == names,
                            "reflection pairs do not define a total involution on the declared point IDs")
        record(spec["task"], {"predicate"}, "task")
        require(spec["task"]["predicate"] in predicates, "unknown task predicate")


def initial(spec):
    kind = spec["kind"]
    if kind == "algebra":
        return {"base": 0, "edit": None, "order": list(range(len(spec["tables"][0]["cells"]))), "layout": "0"}
    if kind == "order":
        return {"active": list(range(spec["n"])), "edges": sorted(copy.deepcopy(spec["relations"])), "layout": "0"}
    if kind == "probability":
        return {"arm": "fiber", "u": "1", "layout": "0"}
    if kind == "mechanical":
        a, b = input_rational(spec["a"]), input_rational(spec["b"])
        return {"energy": str(potential(spec, Fraction(1)) + a * a / (8 * b)),
                "gamma": "0", "q": "1", "sheet": 1, "layout": "0"}
    return {"t": str(input_rational(spec["initial"]))}


def validate_state(spec, state):
    kind = spec["kind"]
    fields = {"algebra": {"base", "edit", "order", "layout"},
              "order": {"active", "edges", "layout"},
              "probability": {"arm", "u", "layout"},
              "mechanical": {"energy", "gamma", "q", "sheet", "layout"},
              "polynomial_path": {"t"}}
    record(state, fields[kind], "state")
    if kind != "polynomial_path":
        bounded_layout(state["layout"])
    if kind == "algebra":
        n = len(spec["tables"][0]["cells"])
        require(type(state["base"]) is int and 0 <= state["base"] < len(spec["tables"]), "invalid selected table")
        require(type(state["order"]) is list and all(type(x) is int for x in state["order"]) and sorted(state["order"]) == list(range(n)), "invalid row permutation")
        edit = state["edit"]
        if edit is not None:
            require(type(edit) is list and len(edit) == 3 and all(type(x) is int and 0 <= x < n for x in edit), "invalid diagnostic edit")
            a, b, value = edit
            require(spec["tables"][state["base"]]["cells"][a][b] != value, "redundant edit must be null")
    elif kind == "order":
        active = state["active"]
        require(type(active) is list and active and all(type(x) is int and 0 <= x < spec["n"] for x in active), "invalid active labels")
        require(active == sorted(set(active)), "active labels must be sorted and unique")
        edges = state["edges"]
        require(type(edges) is list and all(type(edge) is list and len(edge) == 2 for edge in edges), "invalid generator list")
        require(all(type(a) is int and type(b) is int and a in active and b in active and a < b for a, b in edges), "invalid active generator")
        require(edges == [list(pair) for pair in sorted({tuple(pair) for pair in edges})], "generators must be sorted and unique")
    elif kind == "probability":
        require(state["arm"] in ("fiber", "copy"), "invalid probability arm")
        u = rational(state["u"])
        require((-1 if state["arm"] == "fiber" else 0) <= u <= 1, "probability parameter outside its arm")
    elif kind == "mechanical":
        rational(state["energy"])
        rational(state["q"])
        require(rational(state["gamma"]) >= 0, "negative damping")
        require(type(state["sheet"]) is int and state["sheet"] in (-1, 1), "invalid momentum sheet")
    else:
        require(input_rational(spec["domain"][0]) <= rational(state["t"]) <= input_rational(spec["domain"][1]), "parameter outside domain")


def step(spec, state, action):
    validate_state(spec, state)
    require(type(action) is dict and type(action.get("type")) is str, "invalid action")
    kind, name = spec["kind"], action["type"]
    if name == "reset":
        record(action, {"type"}, "reset action")
        return initial(spec)
    result = copy.deepcopy(state)
    if name == "layout":
        record(action, {"type", "value"}, "layout action")
        require(kind != "polynomial_path" and spec["layout_enabled"], "layout action unavailable")
        value = input_rational(action["value"])
        require(-1 <= value <= 1, "layout outside [-1,1]")
        result["layout"] = str(value)
    elif kind == "algebra":
        n = len(spec["tables"][0]["cells"])
        if name == "choose":
            record(action, {"type", "index"}, "choose action")
            index = integer(action["index"], "table index")
            require(0 <= index < len(spec["tables"]), "table index out of bounds")
            result.update(base=index, edit=None)
        elif name == "edit":
            record(action, {"type", "row", "col", "value"}, "edit action")
            a, b, value = [integer(action[key], key) for key in ("row", "col", "value")]
            require(all(0 <= x < n for x in (a, b, value)), "edit index out of bounds")
            result["edit"] = None if spec["tables"][result["base"]]["cells"][a][b] == value else [a, b, value]
        elif name == "swap":
            record(action, {"type", "a", "b"}, "swap action")
            a, b = integer(action["a"], "a"), integer(action["b"], "b")
            require(0 <= a < n and 0 <= b < n, "row position out of bounds")
            result["order"][a], result["order"][b] = result["order"][b], result["order"][a]
        else:
            raise Rejected("unknown algebra action")
    elif kind == "order":
        if name == "toggle":
            record(action, {"type", "a", "b"}, "toggle action")
            a, b = integer(action["a"], "a"), integer(action["b"], "b")
            require([a, b] in spec["editable_pairs"] and a in state["active"] and b in state["active"], "toggle is not legal at this state")
            pairs = {tuple(edge) for edge in result["edges"]}
            pairs.symmetric_difference_update({(a, b)})
            result["edges"] = [list(pair) for pair in sorted(pairs)]
        elif name == "collapse":
            record(action, {"type", "point"}, "collapse action")
            x = integer(action["point"], "point")
            relation = order_relation(state["active"], state["edges"])
            require(any(beat["point"] == x for beat in beat_records(state["active"], relation)), "selected point is not beat")
            result["active"] = [y for y in state["active"] if y != x]
            require(result["active"], "cannot delete the last point")
            result["edges"] = cover_pairs(result["active"], relation)
        else:
            raise Rejected("unknown order action")
    elif kind == "probability":
        require(name in ("fiber", "copy"), "unknown probability action")
        record(action, {"type", "value"}, "probability action")
        u = input_rational(action["value"])
        require((-1 if name == "fiber" else 0) <= u <= 1, "probability target outside domain")
        result.update(arm=name, u=str(u))
    elif kind == "mechanical":
        if name in ("energy", "damping"):
            record(action, {"type", "value"}, "mechanical action")
            value = input_rational(action["value"])
            require(name != "damping" or value >= 0, "negative damping")
            result["energy" if name == "energy" else "gamma"] = str(value)
        elif name == "phase":
            record(action, {"type", "q", "sheet"}, "phase action")
            new_q = input_rational(action["q"])
            new_sheet = integer(action["sheet"], "sheet")
            require(new_sheet in (-1, 1), "invalid momentum sheet")
            old_q, energy = rational(state["q"]), rational(state["energy"])
            old_rad = 2 * (energy - potential(spec, old_q))
            require(old_rad >= 0, "initial phase marker is invalid")
            require(potential(spec, new_q) <= energy, "target phase marker is invalid")
            require(not (energy < 0 and old_q * new_q < 0), "phase gesture crosses forbidden gap")
            require(new_sheet == state["sheet"] or old_rad == 0, "sheet flip requires initial turning point")
            result.update(q=str(new_q), sheet=new_sheet)
        else:
            raise Rejected("unknown mechanical action")
    else:
        require(name == "parameter", "unknown polynomial action")
        record(action, {"type", "value"}, "parameter action")
        value = input_rational(action["value"])
        require(input_rational(spec["domain"][0]) <= value <= input_rational(spec["domain"][1]), "parameter target outside domain")
        result["t"] = str(value)
    validate_state(spec, result)
    return result


def finite_actions(spec, state):
    if spec["kind"] == "algebra":
        n = len(spec["tables"][0]["cells"])
        result = [{"type": "choose", "index": index} for index in range(len(spec["tables"]))]
        result += [{"type": "edit", "row": a, "col": b, "value": value}
                   for a in range(n) for b in range(n) for value in range(n)]
        result.append({"type": "reset"})
        result += [{"type": "swap", "a": a, "b": b} for a in range(n) for b in range(n)]
        return result
    result = [{"type": "toggle", "a": a, "b": b} for a, b in sorted(spec["editable_pairs"])
              if a in state["active"] and b in state["active"]]
    relation = order_relation(state["active"], state["edges"])
    result += [{"type": "collapse", "point": x} for x in sorted({row["point"] for row in beat_records(state["active"], relation)})]
    return result + [{"type": "reset"}]


def semantic_key(spec, state):
    state = copy.deepcopy(state)
    state["layout"] = "0"
    if spec["kind"] == "algebra":
        state["order"] = list(range(len(state["order"])))
    return canonical(state)


def finite_graph(spec):
    states, paths = [], []
    if spec["kind"] == "algebra":
        n = len(spec["tables"][0]["cells"])
        for base, table in enumerate(spec["tables"]):
            state = initial(spec)
            state["base"] = base
            prefix = [] if base == 0 else [{"type": "choose", "index": base}]
            states.append(state)
            paths.append(prefix)
            for a in range(n):
                for b in range(n):
                    for value in range(n):
                        if value != table["cells"][a][b]:
                            state = initial(spec)
                            state.update(base=base, edit=[a, b, value])
                            states.append(state)
                            paths.append(prefix + [{"type": "edit", "row": a, "col": b, "value": value}])
    else:
        states = [initial(spec)]
        paths = [[]]
        known = {semantic_key(spec, states[0]): 0}
        index = 0
        while index < len(states):
            for action in finite_actions(spec, states[index]):
                target = step(spec, states[index], action)
                key = semantic_key(spec, target)
                if key not in known:
                    require(len(states) < 50000, "finite reachability exceeds supported state limit")
                    known[key] = len(states)
                    states.append(target)
                    paths.append(paths[index] + [action])
            index += 1
    indexes = {semantic_key(spec, state): index for index, state in enumerate(states)}
    transitions = []
    for source, state in enumerate(states):
        for action in finite_actions(spec, state):
            target = step(spec, state, action)
            transitions.append({"source": source, "action": action, "target": indexes[semantic_key(spec, target)]})
    return states, transitions, paths


def finite_analysis(spec):
    kind = spec["kind"]
    states, transitions, paths = finite_graph(spec)
    observations = [observe(spec, state) for state in states]
    gesture_names = {"choose", "edit", "reset", "swap"} if kind == "algebra" else {"toggle", "collapse", "reset"}
    if spec["layout_enabled"]:
        gesture_names.add("layout")
    gesture_names = sorted(gesture_names)
    grouped = {name: [item for item in transitions if item["action"]["type"] == name] for name in gesture_names}
    if kind == "algebra":
        law_definitions = [
            ("closed_operation", "A", "A fixed total n by n table has entries in the declared label set."),
            ("identity", "E", "An exact external finite search tests the two identity equations."),
            ("left_cancel", "E", "An exact external finite search tests injectivity of every left translation."),
            ("right_cancel", "E", "An exact external finite search tests injectivity of every right translation."),
            ("associative", "E", "An exact external finite search compares the two triple products.")]
        predicates = [{"identity": o["identity"] is not None, "left_cancel": o["left_cancel"],
                       "right_cancel": o["right_cancel"], "associative": o["associative"]} for o in observations]
        laws_values = [{"closed_operation": True, **p} for p in predicates]
        signatures = [[p["identity"], p["left_cancel"], p["right_cancel"], p["associative"]] for p in predicates]
        signature_fields = ["identity_exists", "left_cancel", "right_cancel", "associative"]
        task_name = "associative"
    else:
        law_definitions = [
            ("partial_order", "A", "Reflexive reachability of generators respecting a fixed linear extension defines a partial order."),
            ("connected", "E", "Rational boundary-matrix ranks compute the zeroth Betti number."),
            ("betti_reference", "E", "Rational boundary-matrix ranks are compared with the initial Betti vector.")]
        reference = observations[0]["betti"]
        predicates = [{"betti_reference": o["betti"] == reference, "connected": o["betti"][0] == 1,
                       "no_beats": not o["beats"]} for o in observations]
        laws_values = [{"partial_order": True, "connected": p["connected"], "betti_reference": p["betti_reference"]} for p in predicates]
        signatures = [[o["betti"], sorted({row["point"] for row in o["beats"]}), len(o["opens"])] for o in observations]
        signature_fields = ["betti", "beat_points", "open_count"]
        task_name = "betti_reference"
    laws = []
    for law_id, native_tier, protocol in law_definitions:
        values = [row[law_id] for row in laws_values]
        gestures = {}
        for name in gesture_names:
            if name in ("layout", "swap"):
                gestures[name] = {"classification": "preserves", "method": "gauge_independence",
                                  "checked_transitions": None, "truth_changes": 0, "true_to_false": 0,
                                  "preserves_when_true": True, "counterexample": None}
                continue
            changes = [item for item in grouped[name] if values[item["source"]] != values[item["target"]]]
            loss = [item for item in grouped[name] if values[item["source"]] and not values[item["target"]]]
            witness = None
            if changes:
                witness = dict(changes[0], before=values[changes[0]["source"]], after=values[changes[0]["target"]])
            gestures[name] = {"classification": "crosses" if changes else "preserves", "method": "exhaustive",
                              "checked_transitions": len(grouped[name]), "truth_changes": len(changes),
                              "true_to_false": len(loss), "preserves_when_true": not loss, "counterexample": witness}
        laws.append({"id": law_id, "native_tier": native_tier, "native_protocol": protocol,
                     "initial_holds": values[0], "family_holds": all(values),
                     "counterexample_state": next((i for i, value in enumerate(values) if not value), None),
                     "gestures": gestures})
    classes = []
    positions = {}
    for i, signature in enumerate(signatures):
        key = canonical(signature)
        if key not in positions:
            positions[key] = len(classes)
            classes.append({"signature": signature, "states": []})
        classes[positions[key]]["states"].append(i)
    crossings = {}
    for name in gesture_names:
        changed = [item for item in grouped[name] if canonical(signatures[item["source"]]) != canonical(signatures[item["target"]])]
        crossings[name] = {"count": len(changed), "witness": changed[0] if changed else None}
    strata = {"kind": "finite_signature_partition", "signature_fields": signature_fields,
              "classes": classes, "crossings": crossings,
              "layout_cue_boundary": {"parameter": "layout", "equation": "layout=0",
                                      "locus": ["0"] if spec["layout_enabled"] else [],
                                      "dimension": 0 if spec["layout_enabled"] else -1,
                                      "leaf_dimension": 1 if spec["layout_enabled"] else 0,
                                      "gesture_enabled": spec["layout_enabled"]}}
    truth_rows = []
    for values in predicates:
        for aligned in (True, False):
            truth_rows.append({"predicates": {**values, "anchor_collinearity": aligned}, "task": values[task_name]})
    classification = classify_truth_table(truth_rows)
    catalogue = []
    for name in sorted(truth_rows[0]["predicates"]):
        warrant = classification["classes"][name]
        exposed = witness = missing = None
        if warrant == "Incidental":
            if name == "anchor_collinearity":
                exposed = spec["layout_enabled"]
                witness = [{"type": "layout", "value": "1"}] if exposed else None
                missing = None if exposed else {"type": "layout", "value": "1"}
            else:
                target = next(i for i, values in enumerate(predicates) if not values[name])
                exposed, witness = True, paths[target]
        catalogue.append({"id": name, "initial_truth": truth_rows[0]["predicates"][name],
                          "warrant": warrant, "exposed": exposed, "witness": witness, "missing_gesture": missing,
                          "primitive": "collinearity" if name == "anchor_collinearity" else "raw_semantic"})
    exposure = {"task": task_name, "certificate_convention": "agreement_with_initial_truth_values",
                "truth_cell_count": len(truth_rows), "layout_truth_cells": ["layout=0", "layout!=0"],
                "minimal_certificates": classification["minimal_certificates"], "catalogue": catalogue,
                "complete": all(item["exposed"] for item in catalogue if item["warrant"] == "Incidental"),
                "reachability": "Every listed semantic state is reachable; an absent layout gesture fixes layout=0."}
    state_records = [{"state": state, "observation": observation} for state, observation in zip(states, observations)]
    retracts = []
    if kind == "order":
        for row in state_records:
            state = row["state"]
            row["complex"] = order_complex(state["active"], order_relation(state["active"], state["edges"]))[0]
        for item in transitions:
            if item["action"]["type"] != "collapse":
                continue
            source, target, point = item["source"], item["target"], item["action"]["point"]
            beat = next(beat for beat in observations[source]["beats"] if beat["point"] == point)
            mapping = [[x, beat["target"] if x == point else x] for x in states[source]["active"]]
            image = dict(mapping)
            relation = order_relation(states[source]["active"], states[source]["edges"])
            require(all((image[x], image[y]) in relation for x, y in relation), "computed retraction is not monotone")
            require(observations[source]["betti"] == observations[target]["betti"], "beat collapse changed rational homology")
            retracts.append({"source": source, "target": target, "point": point, "kind": beat["kind"],
                             "retract_target": beat["target"], "map": mapping,
                             "comparison": "id<=ir" if beat["kind"] == "up" else "ir<=id"})
    finite = {"reachable_state_count": len(states), "states": state_records,
              "gesture_counts": {name: None if name == "layout" else len(grouped[name]) for name in gesture_names},
              "beat_retracts": retracts}
    common_scope = {
        "kind": kind, "initial_size_range": [3, 8], "layout_domain": ["-1", "1"],
        "unsupported_languages": "rejected", "warrant_domain_includes_disabled_layouts": True,
        "finite_graph_counting": "Each declared discrete action is counted at each canonical semantic state; swaps use all ordered position pairs.",
        "finite_graph_quotient": "Display permutations and rational layout coordinates are omitted from the semantic graph.",
        "boundary_claim": "A discrete transition crosses the declared signature boundary exactly when its source and target signatures differ."}
    if kind == "algebra":
        scope = {**common_scope,
                 "family": "Every supplied base and every replacement of at most one entry of that selected base.",
                 "edit_semantics": "Each diagnostic edit replaces the previous edit relative to the selected base.",
                 "native_tiers_are_separate_from_gesture_preservation": True, "table_names_used_for_dispatch": False}
        synchronization = {"state_fields": ["base", "edit", "order", "layout"], "gauge_fields": ["order", "layout"],
                           "rule": "all panes are recomputed from one canonical state",
                           "panes": {"operation_table": ["table", "order"],
                                     "translations": ["translations", "left_collision", "right_collision"],
                                     "law_diagnostics": ["identity", "associative", "assoc_witness", "left_cancel", "right_cancel"]}}
    else:
        scope = {**common_scope,
                 "family": "All generator states reachable by the declared toggles, legal beat collapses, and reset.",
                 "fixed_linear_extension": "Every generator and editable pair satisfies a<b.",
                 "maximum_reachable_states": 50000, "homology_coefficients": "Q",
                 "open_convention": "Downsets are declared open.",
                 "topology_limit": "Betti vectors are rational homology invariants, not a complete homotopy classification; each beat deletion has a separate monotone retraction certificate."}
        synchronization = {"state_fields": ["active", "edges", "layout"], "gauge_fields": ["layout"],
                           "rule": "all panes are recomputed from one canonical state",
                           "panes": {"hasse": ["active", "covers"], "open_incidence": ["active", "opens"],
                                     "topology": ["closure", "beats", "betti"]}}
    return {"finite": finite, "laws": laws, "strata": strata, "exposure": exposure,
            "synchronization": synchronization, "scope": scope}


def reduced_rows(rows):
    matrix = [[Fraction(value) for value in row] for row in rows]
    width = len(matrix[0]) if matrix else 0
    row_index, pivots = 0, []
    for col in range(width):
        chosen = next((r for r in range(row_index, len(matrix)) if matrix[r][col]), None)
        if chosen is None:
            continue
        matrix[row_index], matrix[chosen] = matrix[chosen], matrix[row_index]
        divisor = matrix[row_index][col]
        matrix[row_index] = [value / divisor for value in matrix[row_index]]
        for other in range(len(matrix)):
            if other == row_index:
                continue
            factor = matrix[other][col]
            matrix[other] = [a - factor * b for a, b in zip(matrix[other], matrix[row_index])]
        pivots.append(col)
        row_index += 1
        if row_index == len(matrix):
            break
    return matrix, pivots


def ordered_classification(rows, initial_index, order):
    result = classify_truth_table(rows, initial_index)
    positions = {name: index for index, name in enumerate(order)}
    certificates = [sorted(certificate, key=positions.get) for certificate in result["minimal_certificates"]]
    certificates.sort(key=lambda certificate: (len(certificate), tuple(positions[name] for name in certificate)))
    result["minimal_certificates"] = certificates
    return result


def cue_entry(name, warrant, primitive, witness=None, missing=None):
    return {"id": name, "initial_truth": True, "warrant": warrant,
            "exposed": True if witness is not None else False if missing is not None else None,
            "witness": witness, "missing_gesture": missing, "primitive": primitive}


def probability_analysis(spec):
    incidence = []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        for av in range(2):
            for bv in range(2):
                incidence.append([int(((i >> (2 - a)) & 1) == av and ((i >> (2 - b)) & 1) == bv) for i in range(8)])
    rref, pivots = reduced_rows(incidence)
    nullspace = []
    for free in (i for i in range(8) if i not in pivots):
        vector = [Fraction(0)] * 8
        vector[free] = 1
        for r, pivot in enumerate(pivots):
            vector[pivot] = -rref[r][free]
        first = next(value for value in vector if value)
        vector = [value / first for value in vector]
        nullspace.append(vector)
    require(len(nullspace) == 1 and len(pivots) == 7, "uniform pairwise fiber dimension mismatch")
    origin = [Fraction(1, 8)] * 8
    direction = [value / 8 for value in nullspace[0]]
    require(sum(direction) == 0 and all(sum(Fraction(c) * v for c, v in zip(row, direction)) == 0 for row in incidence), "derived fiber does not preserve marginals")
    cells = []
    cell_definitions = [("fiber", "-1", "-1"), ("fiber", "(-1,0)", "-1/2"),
                        ("fiber", "0", "0"), ("fiber", "(0,1)", "1/2"), ("fiber", "1", "1"),
                        ("copy", "0", "0"), ("copy", "(0,1)", "1/2"), ("copy", "1", "1")]
    for arm, region, sample in cell_definitions:
        observation = probability_observe(spec, {"arm": arm, "u": sample, "layout": "0"})
        cells.append({"arm": arm, "region": region, "sample": sample,
                      "pairwise_uniform": all(value == "1/4" for row in observation["pairs"] for value in row),
                      "interaction_sign": observation["interaction_sign"], "markov": observation["markov"],
                      "joint_equal_reference": observation["joint_equal_reference"]})
    left = probability_observe(spec, {"arm": "fiber", "u": "1", "layout": "0"})
    right = probability_observe(spec, {"arm": "fiber", "u": "-1", "layout": "0"})
    require(left["pairs"] == right["pairs"] and left["probabilities"] != right["probabilities"], "invalid marginal countermodel")
    numerator = pmul(poly([1, 1]), poly([1, 1]))
    denominator = pmul(poly([1, -1]), poly([1, 3]))
    difference = psub(numerator, denominator)
    require(difference == poly([0, 0, 4]), "Copy derivative ratio is not strictly positive")
    derived = {"incidence": incidence, "rank": len(pivots), "nullity": len(nullspace),
               "rref": [[str(x) for x in row] for row in rref],
               "nullspace": [[str(x) for x in row] for row in nullspace],
               "origin": [str(x) for x in origin], "direction": [str(x) for x in direction],
               "parameter_domain": ["-1", "1"], "fiber_zero": "0", "fiber_sign": "nonpositive",
               "copy_zero": "0", "copy_sign": "nonnegative",
               "copy_derivative_ratio": {"numerator": [str(x) for x in numerator],
                                         "denominator": [str(x) for x in denominator],
                                         "difference": [str(x) for x in difference]},
               "countermodel": {"left": left["probabilities"], "right": right["probabilities"],
                                "pairs": left["pairs"], "different_cell": next(i for i in range(8) if left["probabilities"][i] != right["probabilities"][i])},
               "cells": cells}
    layout = {"layout": "preserves"} if spec["layout_enabled"] else {}
    laws = [
        {"id": "simplex", "native_tier": "A", "native_protocol": "nonnegative normalized affine mixtures",
         "gestures": {"fiber": "preserves", "copy": "preserves", "reset": "preserves", **layout}},
        {"id": "pairwise_uniform", "native_tier": "A", "native_protocol": "fiber kernel", "stratum": "fiber",
         "gestures": {"fiber": "preserves", "copy": "crosses", "reset": "crosses", **layout}},
        {"id": "conditional_independence", "native_tier": "E", "native_protocol": "division-free p_xyz*p_z=p_xz*p_yz diagnostic",
         "gestures": {"fiber": "crosses", "copy": "crosses", "reset": "crosses", **layout}}]
    strata = {"kind": "relative_path_tree", "qualitative_labels": ["support", "interaction_sign", "markov", "pairwise_uniform"],
              "fiber": ["-1", "0", "1"], "copy": ["0", "1"], "layout": ["0"] if spec["layout_enabled"] else [],
              "dimension": {"coordinate_gesture_leaf": 1, "coordinate_jump_set": 0,
                            "accessibility_dimension": 2 if spec["layout_enabled"] else 1,
                            "accessibility_jump_dimension": 1 if spec["layout_enabled"] else 0},
              "glued_vertices": [{"fiber": "0", "copy": "0"}]}
    observations = ["information_square", "pairwise_axis", "joint_reference_reflection", "label_collinearity"]
    rows = []
    for cell in cells:
        for aligned in (True, False):
            rows.append({"predicates": {"information_square": True, "pairwise_axis": cell["pairwise_uniform"],
                                        "joint_reference_reflection": cell["joint_equal_reference"], "label_collinearity": aligned},
                         "task": cell["pairwise_uniform"]})
    classified = ordered_classification(rows, 8, observations)
    labels = classified["classes"]
    anchor_action = {"type": "layout", "value": "1"}
    catalogue = [cue_entry("information_square", labels["information_square"], "enclosure"),
                 cue_entry("pairwise_axis", labels["pairwise_axis"], "collinearity", [{"type": "copy", "value": "1/2"}]),
                 cue_entry("joint_reference_reflection", labels["joint_reference_reflection"], "specified_reflection", [{"type": "fiber", "value": "-1"}]),
                 cue_entry("label_collinearity", labels["label_collinearity"], "collinearity",
                           [anchor_action] if spec["layout_enabled"] else None, None if spec["layout_enabled"] else anchor_action)]
    exposure = {"task": "pairwise_uniform", "certificate_convention": "agreement_with_initial_truth_values",
                "observations": observations, "minimal_certificates": classified["minimal_certificates"],
                "catalogue": catalogue, "complete": spec["layout_enabled"]}
    synchronization = {"state_fields": ["arm", "u", "layout"],
                       "panes": ["joint_simplex_slice", "pairwise_marginals", "information_plane"],
                       "rule": "all panes are recomputed from one canonical state",
                       "fiber_lift": "marginal projection has a one-dimensional kernel; retain u",
                       "arm_switch": "concatenate old-arm segment to 0 and new-arm segment from 0"}
    scope = {"language": "binary uniform pairwise fiber plus uniform-to-Copy arm", "arbitrary_distributions": False,
             "entropy_display": "floating approximation; signs and equality loci are exact",
             "proof_kernels": ["rational_rref", "binary_entropy", "log_ratio_positive", "conditional_independence_minors"]}
    return {"derived": derived, "laws": laws, "strata": strata, "exposure": exposure,
            "synchronization": synchronization, "scope": scope}


def root_record(root, defining, require_zero=True):
    record(root, {"rational", "interval"}, "algebraic root")
    require(type(root["interval"]) is list and len(root["interval"]) == 2, "invalid isolating interval")
    low, high = [rational(value, "root bound") for value in root["interval"]]
    require(low <= high, "reversed root interval")
    if root["rational"] is not None:
        value = rational(root["rational"], "rational root")
        require(low == high == value, "rational root interval must be a singleton")
        require(not require_zero or peval(defining, value) == 0, "asserted rational is not a root")
    else:
        require(low < high and peval(defining, low) != 0 and peval(defining, high) != 0, "root interval endpoint is not separating")
        require(roots_open(defining, low, high) == 1, "interval does not isolate exactly one root")
    return low, high


def mechanical_analysis(spec, candidate):
    record(candidate, {"derived", "laws", "strata", "exposure", "synchronization", "scope"}, "mechanical analysis")
    require(type(candidate["derived"]) is dict and "positive_damping_root" in candidate["derived"], "missing damping root")
    a, b = input_rational(spec["a"]), input_rational(spec["b"])
    minimum = -a * a / (4 * b)
    potential_polynomial = poly([0, 0, -a / 2, 0, b / 4])
    gradient = pderivative(potential_polynomial)
    discriminant = poly([-8 * a, 0, 1])
    root = candidate["derived"]["positive_damping_root"]
    low, high = root_record(root, discriminant)
    require(low >= 0 and high > 0, "damping root must be the positive one")
    derived = {"a": str(a), "b": str(b), "potential_coefficients": [str(x) for x in potential_polynomial],
               "equilibrium_polynomial": [str(x) for x in gradient], "well_q_squared": str(a / b),
               "critical_energies": [str(minimum), "0"], "well_curvature": str(2 * a), "saddle_curvature": str(-a),
               "damping_discriminant": [str(x) for x in discriminant], "positive_damping_root": root,
               "lie_derivative": [{"coefficient": "-1", "q": 0, "p": 2, "gamma": 1}],
               "turning_equation": {"variable": "q_squared", "coefficients": ["-4E", str(-2 * a), str(b)]}}
    layout = {"layout": "preserves"} if spec["layout_enabled"] else {}
    laws = [
        {"id": "energy_under_contour_drag", "native_tier": "A", "native_protocol": "p=sheet*sqrt(2(E-V(q)))",
         "gestures": {"phase": "preserves", "energy": "crosses", "damping": "preserves", "reset": "crosses", **layout}},
        {"id": "energy_under_timed_flow", "native_tier": "E", "native_protocol": "Lie derivative -gamma*p^2",
         "gestures": {"phase": "not_a_timed_flow", "energy": "family_change", "damping": "crosses", "reset": "crosses", **layout}},
        {"id": "even_potential", "native_tier": "A", "native_protocol": "even-polynomial grammar",
         "gestures": {"phase": "preserves", "energy": "preserves", "damping": "preserves", "reset": "preserves", **layout}}]
    strata = {"kind": "product_of_relative_parameter_partitions", "energy": [str(minimum), "0"],
              "energy_types": ["empty", "two_points", "two_loops", "figure_eight", "one_loop"],
              "damping": [{"rational": "0"}, {"polynomial": [str(x) for x in discriminant], "root": root}],
              "damping_types": ["center", "focus", "critical_node", "node"],
              "layout": ["0"] if spec["layout_enabled"] else [],
              "parameter_coordinates": ["energy", "gamma"] + (["layout"] if spec["layout_enabled"] else []),
              "dimension": {"parameter_space": 3 if spec["layout_enabled"] else 2,
                            "jump_union": 2 if spec["layout_enabled"] else 1},
              "distinction": "energy topology and equilibrium spectral classification are different labels"}
    observations = ["damping_zero", "potential_reflection", "label_collinearity"]
    rows = [{"predicates": {"damping_zero": damping_zero, "potential_reflection": True, "label_collinearity": aligned},
             "task": damping_zero} for damping_zero in (True, False) for aligned in (True, False)]
    classified = ordered_classification(rows, 0, observations)
    labels = classified["classes"]
    anchor_action = {"type": "layout", "value": "1"}
    catalogue = [cue_entry("damping_zero", labels["damping_zero"], "raw_scalar", [{"type": "damping", "value": "1"}]),
                 cue_entry("potential_reflection", labels["potential_reflection"], "reflection"),
                 cue_entry("label_collinearity", labels["label_collinearity"], "collinearity",
                           [anchor_action] if spec["layout_enabled"] else None, None if spec["layout_enabled"] else anchor_action)]
    exposure = {"task": "flow_conservation", "certificate_convention": "agreement_with_initial_truth_values",
                "observations": observations, "minimal_certificates": classified["minimal_certificates"],
                "catalogue": catalogue, "complete": spec["layout_enabled"]}
    synchronization = {"state_fields": ["energy", "gamma", "q", "sheet", "layout"],
                       "panes": ["potential", "phase", "linearization"],
                       "rule": "all panes are recomputed from one canonical state",
                       "phase_lift": "fixed sheet; V(q)<=E; same allowed q interval; flip only at an initial turning point",
                       "energy_lift": "family parameter only; no physical point below the minimum",
                       "obstruction": "marker invalid if V(q)>E; rejected phase gesture retains all state"}
    scope = {"language": "even coercive quartic with a,b>0 and linear damping gamma>=0",
             "trajectory": "contour dragging is not integration of the ODE",
             "numeric_geometry": "SVG roots are approximate; validity and regimes use rational signs",
             "proof_kernels": ["polynomial_identity", "quadratic_turning_roots", "linearization_discriminant"]}
    return {"derived": derived, "laws": laws, "strata": strata, "exposure": exposure,
            "synchronization": synchronization, "scope": scope}


def root_position(root, at, defining):
    """Compare the exact root with a rational parameter; return sign(root-at)."""
    if root["rational"] is not None:
        return sign(rational(root["rational"]) - at)
    low, high = [rational(value) for value in root["interval"]]
    if at <= low:
        return 1
    if at >= high:
        return -1
    if peval(defining, at) == 0:
        return 0
    return -1 if roots_open(defining, low, at) else 1


def polynomial_layout(spec):
    by_predicate = polynomial_atoms(spec)
    atoms, formulas = [], []
    known = {}
    for predicate in spec["predicates"]:
        formula = []
        for index, atom in enumerate(by_predicate[predicate["id"]]):
            key = tuple(atom)
            if key not in known:
                known[key] = len(atoms)
                atoms.append(atom)
            relation = "zero"
            if predicate["type"] == "orientation":
                relation = predicate["relation"]
            elif predicate["type"] == "parallel" and index > 0:
                relation = "positive"
            formula.append([known[key], relation])
        formulas.append(formula)
    product = [Fraction(1)]
    for atom in atoms:
        if len(atom) > 1:
            product = pmul(product, atom)
    defining = square_free(product)
    return atoms, formulas, defining


def formula_truth(formulas, signs):
    required = {"positive": 1, "negative": -1, "zero": 0}
    return [all(signs[index] == required[relation] for index, relation in formula) for formula in formulas]


def polynomial_analysis(spec, candidate):
    record(candidate, {"derived", "laws", "strata", "exposure", "synchronization", "scope"}, "polynomial analysis")
    data = candidate["derived"]
    record(data, {"atoms", "formulas", "polynomial", "sturm", "roots", "cells", "jumps"}, "polynomial derivation")
    atoms, formulas, defining = polynomial_layout(spec)
    low, high = [input_rational(value) for value in spec["domain"]]
    require(type(data["roots"]) is list, "root list must be a list")
    root_bounds = []
    for root in data["roots"]:
        left, right = root_record(root, defining)
        require(low <= left <= right <= high, "root isolator outside domain")
        if root_bounds:
            require(root_bounds[-1][1] <= left and root_bounds[-1] != (left, right), "root isolators overlap or repeat")
        root_bounds.append((left, right))
    total_roots = roots_open(defining, low, high)
    if peval(defining, low) == 0:
        total_roots += 1
    if high != low and peval(defining, high) == 0:
        total_roots += 1
    require(total_roots == len(data["roots"]), "missing or extra algebraic events")
    endpoint_low = {"rational": str(low), "interval": [str(low), str(low)]}
    endpoint_high = {"rational": str(high), "interval": [str(high), str(high)]}
    points = [endpoint_low]
    for root in data["roots"]:
        if root["rational"] not in (str(low), str(high)):
            points.append(root)
    if high != low:
        points.append(endpoint_high)
    require(type(data["cells"]) is list and len(data["cells"]) == 2 * len(points) - 1, "incomplete sign-cell partition")
    names = [predicate["id"] for predicate in spec["predicates"]]
    task_index = names.index(spec["task"]["predicate"])
    cells = []
    for index, point in enumerate(points):
        left, right = [rational(value) for value in point["interval"]]
        point_signs = [algebraic_sign(atom, defining, left, right) for atom in atoms]
        point_truth = formula_truth(formulas, point_signs)
        cells.append({"kind": "point", "location": point, "sample": point["rational"],
                      "signs": point_signs, "truth": point_truth, "task": point_truth[task_index]})
        if index + 1 == len(points):
            continue
        supplied_interval = data["cells"][2 * index + 1]
        record(supplied_interval, {"kind", "location", "sample", "signs", "truth", "task"}, "interval cell")
        sample = rational(supplied_interval["sample"], "interval sample")
        require(root_position(point, sample, defining) < 0 and root_position(points[index + 1], sample, defining) > 0,
                "interval sample is not strictly between its event parameters")
        sample_signs = [sign(peval(atom, sample)) for atom in atoms]
        sample_truth = formula_truth(formulas, sample_signs)
        cells.append({"kind": "interval", "location": [index, index + 1], "sample": str(sample),
                      "signs": sample_signs, "truth": sample_truth, "task": sample_truth[task_index]})
    jumps = []
    for index in range(0, len(cells), 2):
        point = cells[index]
        neighbors = [cells[j] for j in (index - 1, index + 1) if 0 <= j < len(cells)]
        changing = [name for j, name in enumerate(names)
                    if any(other["truth"][j] != point["truth"][j] for other in neighbors)]
        if changing:
            jumps.append({"parameter": point["location"], "predicates": changing})
    derived = {"atoms": [[str(x) for x in atom] for atom in atoms], "formulas": formulas,
               "polynomial": [str(x) for x in defining], "sturm": [[str(x) for x in row] for row in sturm(defining)],
               "roots": data["roots"], "cells": cells, "jumps": jumps}
    start = initial(spec)
    initial_observation = polynomial_observe(spec, start)
    laws = []
    for index, name in enumerate(names):
        values = [cell["truth"][index] for cell in cells]
        laws.append({"id": name, "native_tier": "E", "native_protocol": "polynomial geometric predicate",
                     "family_holds": all(values), "initial_holds": initial_observation["predicates"][name],
                     "gestures": {"parameter": "preserves" if len(set(values)) == 1 else "crosses",
                                  "reset": "preserves" if len(set(values)) == 1 else "crosses"}})
    strata = {"kind": "exact_relative_boolean_boundaries", "jumps": jumps,
              "leaf_dimension": int(low < high), "jump_dimension": 0 if jumps else -1,
              "discarded_algebraic_events": len(data["roots"]) - len(jumps)}
    truth_rows = [{"predicates": initial_observation["predicates"], "task": initial_observation["task"]}]
    truth_rows += [{"predicates": dict(zip(names, cell["truth"])), "task": cell["task"]} for cell in cells]
    classified = ordered_classification(truth_rows, 0, names)
    catalogue = []
    starting_parameter = rational(start["t"])
    for index, predicate in enumerate(spec["predicates"]):
        name = predicate["id"]
        warrant = classified["classes"][name]
        witness, exposed = None, None
        if warrant in ("Incidental", "Discriminative"):
            false_cell = next(cell for cell in cells if not cell["truth"][index])
            if false_cell["sample"] is not None:
                endpoint = false_cell["sample"]
                witness = {"actions": [{"type": "parameter", "value": endpoint}], "at": {"rational": endpoint}}
                final = step(spec, start, witness["actions"][0])
                require(not polynomial_observe(spec, final)["predicates"][name], "false-cell witness did not falsify the cue")
            else:
                root = false_cell["location"]
                direction = root_position(root, starting_parameter, defining)
                require(direction != 0, "initially true cue is false at its initial parameter")
                endpoint = root["interval"][1 if direction > 0 else 0]
                witness = {"actions": [{"type": "parameter", "value": endpoint}],
                           "at": {"polynomial": [str(x) for x in defining], "root": root}}
                final = step(spec, start, witness["actions"][0])
                require(direction * root_position(root, rational(final["t"]), defining) <= 0,
                        "algebraic exposure event is outside the witness trajectory")
            exposed = True
        catalogue.append({"id": name, "initial_truth": initial_observation["predicates"][name], "warrant": warrant,
                          "exposed": exposed, "witness": witness, "missing_gesture": None, "primitive": predicate["type"]})
    exposure = {"task": spec["task"]["predicate"], "certificate_convention": "agreement_with_initial_truth_values",
                "observations": names, "minimal_certificates": classified["minimal_certificates"],
                "catalogue": catalogue, "complete": True}
    synchronization = {"state_fields": ["t"], "panes": ["polynomial_geometry", "parameter", "predicates"],
                       "rule": "all panes are recomputed from one canonical state",
                       "lift": "parameter handle is the declared lift; image-only inverse not assumed"}
    scope = {"language": "rational univariate polynomial point trajectories and supported grounded predicates",
             "semantics": "full real interval; snapshots are rational; witnesses may pass algebraic events",
             "reflection": "prescribed involution, not arbitrary unlabelled set symmetry",
             "proof_kernels": ["polynomial_arithmetic", "Sturm", "gcd_at_algebraic_root", "finite_truth_quotient"]}
    return {"derived": derived, "laws": laws, "strata": strata, "exposure": exposure,
            "synchronization": synchronization, "scope": scope}


def required_replay_actions(spec, analysis):
    kind = spec["kind"]
    if kind == "algebra":
        n = len(spec["tables"][0]["cells"])
        actions = [{"type": "layout", "value": "1"}, {"type": "layout", "value": "0"}] if spec["layout_enabled"] else []
        actions.append({"type": "swap", "a": 0, "b": n - 1})
        for index, table in enumerate(spec["tables"]):
            actions.append({"type": "choose", "index": index})
            actions.append({"type": "edit", "row": 0, "col": 0, "value": (table["cells"][0][0] + 1) % n})
        return actions + [{"type": "reset"}]
    if kind == "order":
        actions = [{"type": "layout", "value": "1"}, {"type": "layout", "value": "0"}] if spec["layout_enabled"] else []
        state = initial(spec)
        if spec["editable_pairs"]:
            pairs = sorted(spec["editable_pairs"])
            chosen = pairs[0]
            reference_betti = order_observe(spec, state)["betti"]
            for a, b in pairs:
                trial = step(spec, state, {"type": "toggle", "a": a, "b": b})
                trial_observation = order_observe(spec, trial)
                if trial_observation["beats"] or trial_observation["betti"] != reference_betti:
                    chosen = [a, b]
                    break
            a, b = chosen
            action = {"type": "toggle", "a": a, "b": b}
            actions.append(action)
            state = step(spec, state, action)
        while True:
            beats = order_observe(spec, state)["beats"]
            if not beats:
                break
            action = {"type": "collapse", "point": beats[0]["point"]}
            actions.append(action)
            state = step(spec, state, action)
        return actions + [{"type": "reset"}]
    if kind == "probability":
        actions = [{"type": "fiber", "value": value} for value in ("1", "1/2", "0", "-1/2", "-1")]
        actions += [{"type": "copy", "value": value} for value in ("0", "1/4", "1/2", "3/4", "1")]
        actions.append({"type": "fiber", "value": "1"})
    elif kind == "mechanical":
        a, b = input_rational(spec["a"]), input_rational(spec["b"])
        minimum = -a * a / (4 * b)
        actions = [{"type": "energy", "value": str(value)} for value in (2 * minimum, minimum, minimum / 2, 0, -minimum, 1)]
        starting_energy = rational(initial(spec)["energy"])
        actions.append({"type": "energy", "value": str(starting_energy)})
        epsilon = Fraction(1, 16)
        while potential(spec, 1 + epsilon) > starting_energy:
            epsilon /= 2
        actions.append({"type": "phase", "q": str(1 + epsilon), "sheet": 1})
        bound = Fraction(1)
        while bound * bound <= 8 * a:
            bound *= 2
        actions += [{"type": "damping", "value": str(value)} for value in (0, Fraction(1, 4), bound, 0)]
    else:
        return [{"type": "parameter", "value": cell["sample"]} for cell in analysis["derived"]["cells"] if cell["sample"] is not None] + [{"type": "reset"}]
    if spec["layout_enabled"]:
        actions += [{"type": "layout", "value": value} for value in ("1", "-1", "0")]
    return actions + [{"type": "reset"}]


def check_certificate(certificate, require_exposure=False):
    record(certificate, {"schema", "source", "source_sha256", "initial_state", "initial_observation", "analysis", "replay"}, "certificate")
    require(certificate["schema"] == "q61/1", "unsupported certificate schema")
    spec = certificate["source"]
    validate(spec)
    digest = hashlib.sha256(canonical(spec).encode("utf-8")).hexdigest()
    same(certificate["source_sha256"], digest, "source SHA-256")
    state = initial(spec)
    validate_state(spec, state)
    same(certificate["initial_state"], state, "initial state")
    same(certificate["initial_observation"], observe(spec, state), "initial observation")
    kind = spec["kind"]
    if kind in ("algebra", "order"):
        analysis = finite_analysis(spec)
    elif kind == "probability":
        analysis = probability_analysis(spec)
    elif kind == "mechanical":
        analysis = mechanical_analysis(spec, certificate["analysis"])
    else:
        analysis = polynomial_analysis(spec, certificate["analysis"])
    same(certificate["analysis"], analysis, "complete mathematical analysis")
    require(type(certificate["replay"]) is list, "replay must be a list")
    for row in certificate["replay"]:
        record(row, {"action", "state", "observation"}, "replay row")
    actions = required_replay_actions(spec, analysis)
    same([row["action"] for row in certificate["replay"]], actions, "mandatory replay coverage")
    for index, row in enumerate(certificate["replay"]):
        state = step(spec, state, row["action"])
        same(row["state"], state, "replay state " + str(index))
        same(row["observation"], observe(spec, state), "replay observation " + str(index))
    unexposed = [{"cue": row["id"], "missing_gesture": row["missing_gesture"]}
                 for row in analysis["exposure"]["catalogue"]
                 if row["initial_truth"] and row["warrant"] == "Incidental" and row["exposed"] is not True]
    require(not require_exposure or not unexposed, "unexposed incidental cues: " + canonical(unexposed))
    return {"status": "accepted", "id": spec["id"], "kind": kind, "source_sha256": digest,
            "replay_steps": len(certificate["replay"]), "exposure_complete": not unexposed,
            "unexposed": unexposed, "producer_modules_imported": []}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificates", nargs="*", help="certificate JSON files; default generated/*.certificate.json")
    parser.add_argument("--require-exposure", action="store_true", help="reject otherwise sound certificates with an unexposed incidental cue")
    arguments = parser.parse_args(argv)
    paths = [Path(path) for path in arguments.certificates] if arguments.certificates else sorted(Path("generated").glob("*.certificate.json"))
    if not paths:
        print(canonical({"status": "rejected", "error": "no certificate files supplied or found"}))
        return 1
    failed = False
    for path in paths:
        try:
            report = check_certificate(load_json(path), arguments.require_exposure)
            report["file"] = str(path)
        except (Rejected, ValueError, TypeError, KeyError, IndexError, OSError, ZeroDivisionError, RecursionError) as error:
            failed = True
            report = {"status": "rejected", "file": str(path), "error": str(error)}
        print(canonical(report))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
