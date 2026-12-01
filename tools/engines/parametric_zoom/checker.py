#!/usr/bin/env python3
"""Q68 finite-certificate checker. Standard library only; no sibling imports.

The universal verdict is restricted to five explicit mathematical constructors.
Preview digests certify agreement with a finite rendering input, never induction.
All finite structure axioms, quotient maps, law witnesses, and costs are recomputed.
"""
from collections import deque
from functools import wraps
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import math
import sys


SCHEMA = "q68-v1"
MAX_PREVIEW_INTEGER = 2**53 - 1
SIGNATURES = {
    "group": {"mul": 2, "inv": 1, "e": 0},
    "ring": {"add": 2, "mul": 2, "neg": 1, "zero": 0, "one": 0},
}


def _input_boundary(function):
    """Normalize malformed certificate failures to the documented exception."""
    @wraps(function)
    def checked(*arguments, **keywords):
        try:
            return function(*arguments, **keywords)
        except (TypeError, KeyError, IndexError, AttributeError, OverflowError, RecursionError) as error:
            raise ValueError("malformed certificate: " + str(error)) from error
    return checked


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _int(value, name, minimum=None, maximum=None):
    _need(type(value) is int, name + " must be an integer, not a Boolean")
    _need(minimum is None or value >= minimum, name + " is too small")
    _need(maximum is None or value <= maximum, name + " is too large")
    return value


def _dict(value, name):
    _need(isinstance(value, dict), name + " must be a record")
    return value


def _list(value, name):
    _need(isinstance(value, list), name + " must be a list")
    return value


def _fields(record, fields, name):
    _dict(record, name)
    _need(set(fields).issubset(record), name + " lacks required fields: " + str(sorted(set(fields) - set(record))))


def _string(value, name, nonempty=False):
    _need(isinstance(value, str) and (not nonempty or bool(value)), name + " must be a string")
    return value


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def _same(actual, expected, message):
    _need(_canonical(actual) == _canonical(expected), message)


def _sorted_indices(values, size, name, nonempty=False):
    _list(values, name)
    for value in values:
        _int(value, name + " index", 0, size - 1)
    _need(values == sorted(set(values)), name + " must be sorted and duplicate-free")
    _need(not nonempty or bool(values), name + " must be nonempty")
    return values


def _affine(value, name):
    _list(value, name)
    _need(len(value) == 2, name + " must be [slope, intercept]")
    return [_int(value[0], name + " slope"), _int(value[1], name + " intercept")]


def _eval(expression, n):
    return expression[0] * n + expression[1]


def _sub(left, right):
    return [left[0] - right[0], left[1] - right[1]]


def _next(expression):
    return [expression[0], expression[0] + expression[1]]


def _nonnegative(expression, n0):
    return expression[0] >= 0 and _eval(expression, n0) >= 0


def _leq_affine(left, right, n0):
    return _nonnegative(_sub(right, left), n0)


def _mul_affine(left, right):
    return [left[1]*right[1], left[0]*right[1] + left[1]*right[0], left[0]*right[0]]


def _rect_certificate(parameters, certificate, n0):
    _fields(certificate, ["rule", "pieces", "shell_order"], "rectangle certificate")
    _need(set(certificate) == {"rule", "pieces", "shell_order"}, "unsupported rectangle certificate assertion")
    _need(certificate["rule"] == "rect_partition_v1", "unsupported rectangle induction rule")
    _need(certificate["shell_order"] in ("piece_row_major", "unit_l_path"), "unsupported shell order")
    pieces = _list(certificate["pieces"], "rectangle pieces")
    _need(bool(pieces), "empty rectangle partition")
    width, height = parameters["width"], parameters["height"]
    next_width, next_height = _next(width), _next(height)
    names = set()
    areas = [0, 0, 0]
    for piece in pieces:
        _fields(piece, ["name", "x0", "x1", "y0", "y1"], "rectangle piece")
        _need(set(piece) == {"name", "x0", "x1", "y0", "y1"}, "unsupported rectangle piece assertion")
        name = _string(piece["name"], "piece name", True)
        _need(name not in names, "duplicate piece name")
        names.add(name)
        for field in ("x0", "x1", "y0", "y1"):
            _affine(piece[field], name + "." + field)
        for lower, upper, extent in (("x0", "x1", next_width), ("y0", "y1", next_height)):
            _need(_leq_affine([0, 0], piece[lower], n0), "rectangle lower bounds must be nonnegative for all n")
            _need(_leq_affine(piece[lower], piece[upper], n0), "rectangle affine bounds reverse for some n")
            _need(_leq_affine(piece[upper], extent, n0), "rectangle containment fails for some n")
        area = _mul_affine(_sub(piece["x1"], piece["x0"]), _sub(piece["y1"], piece["y0"]))
        areas = [a+b for a, b in zip(areas, area)]
    old = [piece for piece in pieces if piece["name"] == "old"]
    _same(old, [{"name": "old", "x0": [0, 0], "x1": width, "y0": [0, 0], "y1": height}], "old rectangle is not the exact source rectangle")
    for left, right in combinations(pieces, 2):
        # Empty-for-all-n rectangles have no cells and need no separator.
        left_empty = left["x0"] == left["x1"] or left["y0"] == left["y1"]
        right_empty = right["x0"] == right["x1"] or right["y0"] == right["y1"]
        separate = any((_leq_affine(left["x1"], right["x0"], n0),
                        _leq_affine(right["x1"], left["x0"], n0),
                        _leq_affine(left["y1"], right["y0"], n0),
                        _leq_affine(right["y1"], left["y0"], n0)))
        _need(left_empty or right_empty or separate, "no all-n disjointness separator for " + left["name"] + "/" + right["name"])
    _same(areas, _mul_affine(next_width, next_height), "rectangle area polynomial identity fails")
    if certificate["shell_order"] == "unit_l_path":
        _need(width[0] == height[0] == 1, "unit L path requires unit increments")
        expected = {
            "old": old[0],
            "right": {"name": "right", "x0": width, "x1": next_width, "y0": [0, 0], "y1": height},
            "top": {"name": "top", "x0": [0, 0], "x1": next_width, "y0": height, "y1": next_height},
        }
        _same({piece["name"]: piece for piece in pieces}, expected, "unit L path requires exact right/top strips")


def _preview_counts(kind, parameters, n):
    values = {name: _eval(expression, n) for name, expression in parameters.items()}
    if kind == "rect_shell":
        width, height = values["width"], values["height"]
        return {"width": width, "height": height, "cells": width*height,
                "next_shell": _eval(parameters["width"], n+1)*_eval(parameters["height"], n+1) - width*height}
    if kind == "cyclic":
        modulus = values["modulus"]
        return {"modulus": modulus, "vertices": modulus, "arcs": modulus}
    if kind == "cyclic_product":
        p, q = values["p"], values["q"]
        return {"p": p, "q": q, "vertices": p*q, "arcs": 2*p*q}
    if kind == "cube":
        dimension = values["dimension"]
        _need(dimension <= 53, "cube finite preview exceeds exact JSON integer range")
        return {"dimension": dimension, "vertices": 2**dimension, "edges": dimension*2**(dimension-1)}
    east, north = values["east"], values["north"]
    _need(east+north <= 10000, "path finite preview exceeds supported combinatorial count range")
    return {"east": east, "north": north, "vertices": math.comb(east+north, east),
            "edges": (east+north-1)*math.comb(east+north-2, east-1), "dimension": east*north}


@_input_boundary
def check_schematic(record):
    """Validate a finite constructor certificate for every integer n >= n0."""
    _dict(record, "schematic")
    if record.get("kind") in ("moser_power_two", "complete_graph_planarity", "sample_polynomial_identity"):
        return check_candidate(record)
    _fields(record, ["id", "kind", "n0", "parameters", "certificate", "preview"], "schematic")
    identifier = _string(record["id"], "schematic id", True)
    kind = record["kind"]
    constructors = {
        "rect_shell": ({"width", "height"}, None),
        "cyclic": ({"modulus"}, {"rule": "residue_successor_v1", "step_type": "set_injection_replace_wrap"}),
        "cyclic_product": ({"p", "q"}, {"rule": "product_successor_v1", "step_type": "coordinate_set_injections_replace_wraps"}),
        "cube": ({"dimension"}, {"rule": "cartesian_cube_v1", "step_type": "append_zero_coordinates"}),
        "path_swaps": ({"east", "north"}, {"rule": "ideal_grid_v1", "step_type": "order_ideal_extension"}),
    }
    _need(isinstance(kind, str) and kind in constructors, "unsupported schematic constructor")
    n0 = _int(record["n0"], "n0", 1)
    parameters = _dict(record["parameters"], "schematic parameters")
    keys, expected_certificate = constructors[kind]
    _need(set(parameters) == keys, "wrong constructor parameter names")
    for name, expression in parameters.items():
        _affine(expression, name)
        _need(expression[0] >= 0 and _eval(expression, n0) >= 1, "parameter must be positive and nondecreasing for all n >= n0")
    if kind == "rect_shell":
        _rect_certificate(parameters, record["certificate"], n0)
    else:
        _same(record["certificate"], expected_certificate, "unsupported constructor step or false morphism type")
    expected_previews = []
    for n in range(n0, 13):
        counts = _preview_counts(kind, parameters, n)
        for key, value in counts.items():
            _int(value, "preview " + key, 0, MAX_PREVIEW_INTEGER)
        digest = hashlib.sha256(_canonical({"kind": kind, "n": n, "counts": counts}).encode("utf-8")).hexdigest()
        expected_previews.append({"n": n, "counts": counts, "digest": digest})
    _same(record["preview"], expected_previews, "finite preview counts or digest disagree with constructor")
    return {"id": identifier, "kind": kind, "verdict": "certified", "scope": "all_n_ge_n0", "n0": n0,
            "base_cases": [n0, n0+1], "preview_cases": len(expected_previews), "rule": record["certificate"]["rule"]}


def _operation(level, name, arguments):
    operation = level["ops"][name]
    index = 0
    for argument in arguments:
        index = index*level["size"] + argument
    return operation["table"][index]


def _validate_algebra(kind, level):
    n = level["size"]
    operations = _dict(level.get("ops"), "algebra operations")
    signature = SIGNATURES[kind]
    _need(set(operations) == set(signature), "wrong algebra operation signature")
    for name, arity in signature.items():
        operation = operations[name]
        _fields(operation, ["arity", "table"], "operation " + name)
        _need(_int(operation["arity"], "operation arity") == arity, "wrong operation arity")
        table = _list(operation["table"], "operation table")
        _need(len(table) == n**arity, "wrong operation table length")
        for entry in table:
            _int(entry, "operation result", 0, n-1)
    mul = operations["mul"]["table"]
    if kind == "group":
        identity = operations["e"]["table"][0]
        inverse = operations["inv"]["table"]
        for a in range(n):
            _need(mul[a*n+identity] == mul[identity*n+a] == a, "group identity axiom fails")
            _need(mul[a*n+inverse[a]] == mul[inverse[a]*n+a] == identity, "group inverse axiom fails")
        for a, b, c in product(range(n), repeat=3):
            _need(mul[mul[a*n+b]*n+c] == mul[a*n+mul[b*n+c]], "group associativity fails")
        return
    add = operations["add"]["table"]
    zero, one = operations["zero"]["table"][0], operations["one"]["table"][0]
    neg = operations["neg"]["table"]
    for a in range(n):
        _need(add[a*n+zero] == add[zero*n+a] == a, "ring additive identity fails")
        _need(add[a*n+neg[a]] == add[neg[a]*n+a] == zero, "ring additive inverse fails")
        _need(mul[a*n+one] == mul[one*n+a] == a, "ring multiplicative identity fails")
    for a, b in product(range(n), repeat=2):
        _need(add[a*n+b] == add[b*n+a], "ring additive commutativity fails")
    for a, b, c in product(range(n), repeat=3):
        _need(add[add[a*n+b]*n+c] == add[a*n+add[b*n+c]], "ring additive associativity fails")
        _need(mul[mul[a*n+b]*n+c] == mul[a*n+mul[b*n+c]], "ring multiplication associativity fails")
        _need(mul[a*n+add[b*n+c]] == add[mul[a*n+b]*n+mul[a*n+c]], "ring left distributivity fails")
        _need(mul[add[a*n+b]*n+c] == add[mul[a*n+c]*n+mul[b*n+c]], "ring right distributivity fails")


def _validate_level(kind, level):
    _fields(level, ["size", "labels"], "structure level")
    n = _int(level["size"], "level size", 1)
    labels = _list(level["labels"], "level labels")
    _need(len(labels) == n and all(isinstance(label, str) for label in labels), "wrong level labels")
    if kind in SIGNATURES:
        _validate_algebra(kind, level)
    elif kind == "poset":
        relation = _list(level.get("leq"), "poset relation")
        _need(len(relation) == n, "wrong relation row count")
        for row in relation:
            _list(row, "relation row")
            _need(len(row) == n, "wrong relation column count")
            for entry in row:
                _int(entry, "order relation entry", 0, 1)
        for a in range(n):
            _need(relation[a][a] == 1, "order reflexivity fails")
        for a, b in product(range(n), repeat=2):
            _need(a == b or not (relation[a][b] and relation[b][a]), "order antisymmetry fails")
            if relation[a][b]:
                for c in range(n):
                    _need(not relation[b][c] or relation[a][c], "order transitivity fails")
    elif kind == "lts":
        _fields(level, ["edges", "observations", "initial"], "LTS level")
        edges = _list(level["edges"], "LTS edges")
        seen = set()
        for edge in edges:
            _list(edge, "LTS edge")
            _need(len(edge) == 3, "edge must be [source, action, target]")
            _int(edge[0], "edge source", 0, n-1)
            _string(edge[1], "edge action", True)
            _int(edge[2], "edge target", 0, n-1)
            _need(tuple(edge) not in seen, "duplicate LTS edge")
            seen.add(tuple(edge))
        for field in ("observations", "must_observations"):
            if field not in level:
                continue
            observations = _list(level[field], field)
            _need(len(observations) == n, "wrong observation count")
            for observation in observations:
                _list(observation, "proposition list")
                _need(all(isinstance(p, str) and p for p in observation), "invalid proposition")
                _need(observation == sorted(set(observation)), "propositions must be sorted and duplicate-free")
        _sorted_indices(level["initial"], n, "initial states")
    else:
        raise ValueError("unsupported finite structure kind")


def _adjacency(level):
    result = [set() for _ in range(level["size"])]
    for source, action, target in level["edges"]:
        result[source].add(target)
    return [sorted(row) for row in result]


def _bfs(adjacency, initial):
    parents = {state: None for state in sorted(initial)}
    pending = deque(sorted(initial))
    order = []
    while pending:
        state = pending.popleft()
        order.append(state)
        for target in adjacency[state]:
            if target not in parents:
                parents[target] = state
                pending.append(target)
    return order, parents


def _cycle(adjacency):
    colors = [0]*len(adjacency)
    path = []
    positions = {}

    def visit(state):
        colors[state] = 1
        positions[state] = len(path)
        path.append(state)
        for target in adjacency[state]:
            if colors[target] == 1:
                return path[positions[target]:] + [target]
            if colors[target] == 0:
                witness = visit(target)
                if witness is not None:
                    return witness
        path.pop()
        positions.pop(state)
        colors[state] = 2
        return None

    for state in range(len(adjacency)):
        if colors[state] == 0:
            witness = visit(state)
            if witness is not None:
                return witness
    return None


def _law(witness):
    return {"holds": witness is None, "witness": witness}


@_input_boundary
def compute_ledger(kind, level):
    """Compute deterministic, globally scoped finite-law outcomes and witnesses."""
    _validate_level(kind, level)
    n = level["size"]
    laws = {}
    if kind in SIGNATURES:
        table = level["ops"]["mul"]["table"]
        noncommuting = next(([a, b] for a, b in product(range(n), repeat=2) if table[a*n+b] != table[b*n+a]), None)
        laws["commutative" if kind == "group" else "mul_commutative"] = _law(noncommuting)
        if kind == "group":
            identity = level["ops"]["e"]["table"][0]
            laws["exponent_two"] = _law(next(([a] for a in range(n) if table[a*n+a] != identity), None))
        else:
            zero = level["ops"]["zero"]["table"][0]
            laws["no_zero_divisors"] = _law(next(([a, b] for a, b in product(range(n), repeat=2) if a != zero and b != zero and table[a*n+b] == zero), None))
            nilpotent = None
            for a in range(n):
                if a == zero:
                    continue
                power = a
                for exponent in range(2, n+1):
                    power = table[power*n+a]
                    if power == zero:
                        nilpotent = [a, exponent]
                        break
                if nilpotent is not None:
                    break
            laws["reduced"] = _law(nilpotent)
        laws["nontrivial"] = _law(None if n > 1 else [])
    elif kind == "poset":
        relation = level["leq"]
        laws["total"] = _law(next(([a, b] for a in range(n) for b in range(a+1, n) if not relation[a][b] and not relation[b][a]), None))
        adjacency = [[b for b in range(n) if a != b and (relation[a][b] or relation[b][a])] for a in range(n)]
        reached = set(_bfs(adjacency, [0])[0])
        laws["connected"] = _law(next(([0, b] for b in range(n) if b not in reached), None))
        lower_failures = [next((y for y in range(n) if not relation[x][y]), None) for x in range(n)]
        upper_failures = [next((y for y in range(n) if not relation[y][x]), None) for x in range(n)]
        laws["has_least"] = _law(None if None in lower_failures else lower_failures)
        laws["has_greatest"] = _law(None if None in upper_failures else upper_failures)
    else:
        adjacency = _adjacency(level)
        outgoing = {}
        for state, action, target in level["edges"]:
            outgoing.setdefault((state, action), set()).add(target)
        nondeterministic = None
        for (state, action), targets in sorted(outgoing.items()):
            if len(targets) > 1:
                nondeterministic = [state, action] + sorted(targets)[:2]
                break
        laws["deterministic"] = _law(nondeterministic)
        laws["deadlock_free"] = _law(next(([state] for state in range(n) if not adjacency[state]), None))
        laws["acyclic"] = _law(_cycle(adjacency))
        order, parents = _bfs(adjacency, level["initial"])
        bad = next((state for state in order if "bad" in level["observations"][state]), None)
        path = None
        if bad is not None:
            path = []
            while bad is not None:
                path.append(bad)
                bad = parents[bad]
            path.reverse()
        laws["safe"] = _law(path)
        laws["all_reachable"] = _law(next(([state] for state in range(n) if state not in parents), None))
    return {"scope": "whole_level", "verification_tier": "E", "native_membership_tier": "A", "laws": laws}


def _check_members(level, source_size):
    members = _list(level.get("members"), "member partition")
    _need(len(members) == level["size"], "member partition size mismatch")
    flattened = []
    for block in members:
        _sorted_indices(block, source_size, "member block", nonempty=True)
        flattened.extend(block)
    _need(sorted(flattened) == list(range(source_size)), "members must partition every original index exactly once")


def _map_indices(mapping, source_size, target_size):
    _list(mapping, "quotient map")
    _need(len(mapping) == source_size, "quotient map has wrong length")
    for value in mapping:
        _int(value, "quotient image", 0, target_size-1)
    _need(set(mapping) == set(range(target_size)), "quotient map is not onto")


def _check_map(kind, source, target, step, check_members=True):
    _fields(step, ["kind", "map"], "hierarchy step")
    mapping = step["map"]
    n, m = source["size"], target["size"]
    _map_indices(mapping, n, m)
    if check_members:
        expected = [sorted(x for i in range(n) if mapping[i] == j for x in source["members"][i]) for j in range(m)]
        _same(target["members"], expected, "target members are not exact mapped source unions")
    if kind in SIGNATURES:
        _need(step["kind"] == "congruence", "algebra quotient must be a congruence")
        for name, arity in SIGNATURES[kind].items():
            for arguments in product(range(n), repeat=arity):
                _need(mapping[_operation(source, name, arguments)] == _operation(target, name, [mapping[x] for x in arguments]), "quotient map does not preserve operation " + name)
    elif kind == "poset":
        _need(step["kind"] == "beat", "only witnessed beat retractions are supported")
        _fields(step, ["removed", "witness"], "beat step")
        removed = _int(step["removed"], "removed point", 0, n-1)
        witness = _int(step["witness"], "beat witness", 0, n-1)
        _need(n == m+1 and removed != witness, "beat step must remove one distinct point")
        relation = source["leq"]
        lower = [x for x in range(n) if x != removed and relation[x][removed]]
        upper = [x for x in range(n) if x != removed and relation[removed][x]]
        down = witness in lower and all(relation[x][witness] for x in lower)
        up = witness in upper and all(relation[witness][x] for x in upper)
        _need(down or up, "removed point has no claimed beat witness")
        retained = [x for x in range(n) if x != removed]
        indices = {x: i for i, x in enumerate(retained)}
        _same(mapping, [indices[witness if x == removed else x] for x in range(n)], "beat map is not the exact deletion retraction")
        _same(target["leq"], [[relation[x][y] for y in retained] for x in retained], "beat target is not the induced retained order")
        for x, y in product(range(n), repeat=2):
            _need(not relation[x][y] or target["leq"][mapping[x]][mapping[y]], "beat map is not order preserving")
    else:
        _need(step["kind"] in ("simulation", "bisimulation"), "unsupported LTS abstraction")
        expected_edges = {(mapping[x], action, mapping[y]) for x, action, y in source["edges"]}
        _need({tuple(edge) for edge in target["edges"]} == expected_edges, "LTS quotient edges are not the exact existential image; self-loops must be retained")
        _same(target["initial"], sorted({mapping[x] for x in source["initial"]}), "LTS quotient initials are not the exact image")
        fibers = [[x for x in range(n) if mapping[x] == j] for j in range(m)]
        may = [sorted(set().union(*(set(source["observations"][x]) for x in fiber))) for fiber in fibers]
        _same(target["observations"], may, "LTS quotient observations are not the exact may union")
        if "must_observations" in target:
            # A may label on a previously aggregated state need not hold at
            # every original state. Only exact source labels or prior must
            # labels may be intersected here. The hierarchy check also
            # recomputes every supplied must label directly from level zero.
            underlying = source.get("must_observations")
            if underlying is None and all(len(block) == 1 for block in source["members"]):
                underlying = source["observations"]
            if underlying is not None:
                must = [sorted(set.intersection(*(set(underlying[x]) for x in fiber))) for fiber in fibers]
                _same(target["must_observations"], must, "LTS must observations are not the exact intersection")
        if step["kind"] == "bisimulation":
            for fiber in fibers:
                _need(all(source["observations"][x] == source["observations"][fiber[0]] for x in fiber), "bisimulation requires homogeneous observations")
            quotient_out = [set() for _ in range(m)]
            source_out = [set() for _ in range(n)]
            for x, action, y in target["edges"]:
                quotient_out[x].add((action, y))
            for x, action, y in source["edges"]:
                source_out[x].add((action, mapping[y]))
            for x in range(n):
                _need(source_out[x] == quotient_out[mapping[x]], "bisimulation back condition fails at state " + str(x))


@_input_boundary
def compute_metrics(hierarchy):
    """Count exact stored entries and declared display primitives separately."""
    _fields(hierarchy, ["kind", "levels", "steps"], "hierarchy")
    kind = hierarchy["kind"]
    levels = _list(hierarchy["levels"], "hierarchy levels")
    _need(bool(levels), "empty hierarchy")
    n = levels[0]["size"]
    tables, marks = [], []
    for level in levels:
        m = level["size"]
        if kind == "group":
            tables.append(m*m+m+1)
            marks.append(m+m*m)
        elif kind == "ring":
            tables.append(2*m*m+m+2)
            marks.append(m+2*m*m)
        elif kind == "poset":
            relation = level["leq"]
            covers = sum(1 for a in range(m) for b in range(m) if a != b and relation[a][b] and not any(c != a and c != b and relation[a][c] and relation[c][b] for c in range(m)))
            tables.append(m*m)
            marks.append(m+covers)
        elif kind == "lts":
            tables.append(3*len(level["edges"]) + sum(map(len, level["observations"])) + len(level["initial"]))
            marks.append(m+len(level["edges"]))
        else:
            raise ValueError("unsupported metric structure kind")
    blocks = {frozenset(block) for level in levels for block in level["members"]}
    blocks.add(frozenset(range(n)))
    for left, right in combinations(blocks, 2):
        _need(not left.intersection(right) or left <= right or right <= left, "membership sets are not laminar")
    depth = max(sum(block < upper for upper in blocks) for block in blocks)
    maximum_fiber = max((step["map"].count(image) for step in hierarchy["steps"] for image in set(step["map"])), default=1)
    return {"source_size": n, "level_sizes": [level["size"] for level in levels],
            "source_table_entries": tables[0], "level_table_entries": tables, "visible_marks": marks,
            "zoom_depth": len(levels)-1, "stored_membership_entries": sum(len(block) for level in levels for block in level["members"]),
            "block_tree_nodes": len(blocks), "block_tree_edges": len(blocks)-1, "block_tree_depth": depth,
            "max_fiber_size": maximum_fiber}


def _check_factorization(kind, source, factorization):
    _need(kind in SIGNATURES, "factorization only applies to algebras")
    _fields(factorization, ["kind", "factors", "map"], "product factorization")
    _need(factorization["kind"] == "direct_product", "unsupported product factorization")
    factors = _list(factorization["factors"], "product factors")
    _need(len(factors) >= 2, "product requires at least two factors")
    for factor in factors:
        _validate_level(kind, factor)
    sizes = [factor["size"] for factor in factors]
    n = source["size"]
    _need(math.prod(sizes) == n, "factor sizes do not multiply to source size")
    mapping = _list(factorization["map"], "product coordinates")
    _need(len(mapping) == n, "wrong product map size")
    for row in mapping:
        _list(row, "product tuple")
        _need(len(row) == len(factors), "wrong product tuple arity")
        for coordinate, size in zip(row, sizes):
            _int(coordinate, "factor coordinate", 0, size-1)
    _need(len({tuple(row) for row in mapping}) == n, "product coordinates are not bijective")
    for j, factor in enumerate(factors):
        if "members" in factor:
            expected_members = [[x for x in range(n) if mapping[x][j] == image] for image in range(sizes[j])]
            _same(factor["members"], expected_members, "factor members are not the exact coordinate preimages")
    for name, arity in SIGNATURES[kind].items():
        for arguments in product(range(n), repeat=arity):
            result = mapping[_operation(source, name, arguments)]
            expected = [_operation(factor, name, [mapping[x][j] for x in arguments]) for j, factor in enumerate(factors)]
            _same(result, expected, "product map does not preserve operation " + name)
    return {"kind": "direct_product", "factor_sizes": sizes, "verdict": "certified"}


def _reachable_targets(level, targets):
    reached = set(_bfs(_adjacency(level), level["initial"])[0])
    return bool(reached.intersection(targets))


def _check_refinement(source, refinement):
    required = ["coarse_map", "coarse", "trace", "targets", "prefixes", "concrete_endpoints", "refined_map", "refined", "split_block", "split_subset", "coarse_reachable", "fine_reachable", "refined_reachable"]
    _fields(refinement, required, "CEGAR refinement")
    n = source["size"]
    coarse, refined = refinement["coarse"], refinement["refined"]
    for level in (coarse, refined):
        _validate_level("lts", level)
        _check_members(level, n)
    coarse_map, refined_map = refinement["coarse_map"], refinement["refined_map"]
    _check_map("lts", source, coarse, {"kind": "simulation", "map": coarse_map})
    _check_map("lts", source, refined, {"kind": "bisimulation", "map": refined_map})
    targets = _sorted_indices(refinement["targets"], n, "CEGAR targets", True)
    trace = refinement["trace"]
    _fields(trace, ["states", "actions"], "abstract counterexample trace")
    states, actions = _list(trace["states"], "trace states"), _list(trace["actions"], "trace actions")
    _need(bool(states) and len(states) == len(actions)+1, "wrong abstract trace length")
    for state in states:
        _int(state, "abstract trace state", 0, coarse["size"]-1)
    for action in actions:
        _string(action, "trace action", True)
    _need(states[0] in coarse["initial"], "abstract trace does not start in an initial state")
    _need(states[-1] in {coarse_map[x] for x in targets}, "abstract trace does not end in the target image")
    edges = {tuple(edge) for edge in coarse["edges"]}
    _need(all((states[j], action, states[j+1]) in edges for j, action in enumerate(actions)), "abstract trace uses a missing edge")
    current = {x for x in source["initial"] if coarse_map[x] == states[0]}
    prefixes = [sorted(current)]
    for j, action in enumerate(actions):
        current = {y for x, a, y in source["edges"] if x in current and a == action and coarse_map[y] == states[j+1]}
        prefixes.append(sorted(current))
    _same(refinement["prefixes"], prefixes, "CEGAR prefix concretization is incorrect")
    endpoints = sorted(current.intersection(targets))
    _same(refinement["concrete_endpoints"], endpoints, "CEGAR concrete endpoint claim is incorrect")
    _need(not endpoints, "claimed counterexample is concrete, not spurious")
    block = _int(refinement["split_block"], "CEGAR split block", 0, coarse["size"]-1)
    _need(block == states[-1], "CEGAR split must identify the ambiguous final fiber")
    fiber = {x for x in range(n) if coarse_map[x] == block}
    split = sorted(fiber.intersection(targets))
    _same(refinement["split_subset"], split, "CEGAR split subset is not the target intersection")
    _need(bool(split) and len(split) < len(fiber), "CEGAR split must be nonempty and proper")
    for x, y in product(range(n), repeat=2):
        if refined_map[x] == refined_map[y]:
            _need(coarse_map[x] == coarse_map[y], "refined map does not refine coarse fibers")
            _need((x in targets) == (y in targets), "refined target set is not saturated")
            _need((x in split) == (y in split), "refined map does not separate the explicit split")
    reachability = {
        "coarse_reachable": _reachable_targets(coarse, {coarse_map[x] for x in targets}),
        "fine_reachable": _reachable_targets(source, set(targets)),
        "refined_reachable": _reachable_targets(refined, {refined_map[x] for x in targets}),
    }
    for name, value in reachability.items():
        _same(refinement[name], value, "CEGAR reachability claim is incorrect: " + name)
    _need(reachability == {"coarse_reachable": True, "fine_reachable": False, "refined_reachable": False}, "CEGAR refinement must remove this spurious target reachability")
    return {"verdict": "certified", "expanded_fiber": block, "split_subset": split, **reachability}


@_input_boundary
def check_hierarchy(record):
    """Independently verify every finite level, quotient map, law, and cost."""
    _fields(record, ["id", "kind", "levels", "steps", "ledger", "metrics"], "hierarchy")
    identifier = _string(record["id"], "hierarchy id", True)
    kind = record["kind"]
    _need(kind in ("group", "ring", "poset", "lts"), "unsupported hierarchy kind")
    levels, steps = _list(record["levels"], "hierarchy levels"), _list(record["steps"], "hierarchy steps")
    _need(bool(levels) and len(steps) == len(levels)-1, "hierarchy must have one step between each adjacent pair")
    for level in levels:
        _validate_level(kind, level)
    n = levels[0]["size"]
    for level in levels:
        _check_members(level, n)
    _same(levels[0]["members"], [[x] for x in range(n)], "level zero must have singleton members in source order")
    if kind == "lts" and "must_observations" in levels[0]:
        _same(levels[0]["must_observations"], levels[0]["observations"], "base may/must observations must be exact")
    for j, step in enumerate(steps):
        _check_map(kind, levels[j], levels[j+1], step)
    if kind == "lts":
        for level in levels:
            if "must_observations" in level:
                exact_must = [sorted(set.intersection(*(set(levels[0]["observations"][x]) for x in block))) for block in level["members"]]
                _same(level["must_observations"], exact_must, "LTS must observations must intersect exact original labels")
    ledgers = [compute_ledger(kind, level) for level in levels]
    _same(record["ledger"], ledgers, "law ledger, false witness, scope, or verification/native-membership resource is forged")
    metrics = compute_metrics(record)
    _same(record["metrics"], metrics, "hierarchy metric claim is incorrect")
    summaries = []
    for j, step in enumerate(steps):
        source_laws, target_laws = ledgers[j]["laws"], ledgers[j+1]["laws"]
        hidden = [{"law": name, "source_witness": source_laws[name]["witness"]} for name in source_laws if not source_laws[name]["holds"] and target_laws[name]["holds"]]
        lost = [name for name in source_laws if source_laws[name]["holds"] and not target_laws[name]["holds"]]
        summaries.append({"kind": step["kind"], "source_size": levels[j]["size"], "target_size": levels[j+1]["size"], "hidden_failures": hidden, "lost_truths": lost})
    result = {"id": identifier, "kind": kind, "verdict": "certified", "level_count": len(levels), "steps": summaries, "metrics": metrics}
    if "factorization" in record:
        result["factorization"] = _check_factorization(kind, levels[0], record["factorization"])
    if "refinement" in record:
        _need(kind == "lts", "CEGAR refinement requires an LTS")
        result["refinement"] = _check_refinement(levels[0], record["refinement"])
    return result


class DeceptionError(ValueError):
    """A rejected universal candidate with an exact first counterexample."""
    def __init__(self, result):
        self.first_failure = result["first_failure"]
        self.step = result["step"]
        self.result = result
        super().__init__("universal claim rejected: first failure n=" + str(self.first_failure) + ", step " + str(self.step[0]) + "->" + str(self.step[1]))


def _polynomial(coefficients, n):
    result = 0
    for coefficient in reversed(coefficients):
        result = result*n + coefficient
    return result


def _deception_result(record):
    _dict(record, "deceptive candidate")
    kind = record.get("kind")
    if kind == "moser_power_two":
        first = next(n for n in range(1, 7) if 1+math.comb(n, 2)+math.comb(n, 4) != 2**(n-1))
        actual, claimed = 1+math.comb(first, 2)+math.comb(first, 4), 2**(first-1)
    elif kind == "complete_graph_planarity":
        first, actual, claimed = 5, False, True
    elif kind == "sample_polynomial_identity":
        _fields(record, ["coefficients", "tested"], "polynomial candidate")
        coefficients = _list(record["coefficients"], "polynomial coefficients")
        _need(bool(coefficients), "empty polynomial")
        for value in coefficients:
            _int(value, "polynomial coefficient")
        _need(coefficients[-1] != 0, "polynomial must be nonzero with no trailing zero coefficients")
        tested = _list(record["tested"], "polynomial tested indices")
        for value in tested:
            _int(value, "sample parameter", 1)
        _need(tested == list(range(1, len(tested)+1)), "polynomial samples must be the initial positive integer segment")
        _need(all(_polynomial(coefficients, n) == 0 for n in tested), "polynomial does not agree with its claimed zero samples")
        first = next(n for n in range(1, len(coefficients)+1) if _polynomial(coefficients, n) != 0)
        actual, claimed = _polynomial(coefficients, first), 0
    else:
        raise ValueError("unsupported universal candidate")
    return {"id": record.get("id", kind), "kind": kind, "verdict": "rejected", "first_failure": first,
            "step": [first-1, first], "actual": actual, "claimed": claimed}


@_input_boundary
def check_candidate(record):
    """Reject a false unbounded candidate; samples are never a proof rule."""
    raise DeceptionError(_deception_result(record))


def _check_deception(record):
    _fields(record, ["id", "kind", "claimed_first_failure"], "deception rejection record")
    _string(record["id"], "deception id", True)
    claimed = _int(record["claimed_first_failure"], "claimed first failure", 1)
    try:
        check_candidate(record)
    except DeceptionError as error:
        _need(error.first_failure == claimed, "incorrect claimed first deception failure")
        return error.result
    raise ValueError("deceptive candidate was unexpectedly certified")


def _check_warrant(record, hierarchies):
    _fields(record, ["id", "hierarchy", "step", "task", "focus", "claimed"], "finite warrant")
    _string(record["id"], "warrant id", True)
    _need(record["hierarchy"] in hierarchies, "warrant references an unknown hierarchy")
    hierarchy = hierarchies[record["hierarchy"]]
    j = _int(record["step"], "warrant step", 0, len(hierarchy["steps"])-1)
    mapping = hierarchy["steps"][j]["map"]
    n = len(mapping)
    task = record["task"]
    _need(task in ("coarse_equality", "fine_equality"), "unsupported warrant task")
    focus = _list(record["focus"], "warrant focus")
    _need(len(focus) == 2, "warrant focus must be an ordered pair")
    for state in focus:
        _int(state, "focus index", 0, n-1)
    cases = []
    for x, y in product(range(n), repeat=2):
        cues = [mapping[x] == mapping[y], x == y]
        answer = cues[0 if task == "coarse_equality" else 1]
        cases.append(((x, y), cues, answer))
    focus_cues = [mapping[focus[0]] == mapping[focus[1]], focus[0] == focus[1]]
    _need(focus_cues[0 if task == "coarse_equality" else 1], "positive-cue warrant requires a true focus answer")
    true_indices = [j for j, value in enumerate(focus_cues) if value]
    sufficient = []
    for length in range(len(true_indices)+1):
        for subset in combinations(true_indices, length):
            if all(answer for pair, cues, answer in cases if all(cues[j] for j in subset)):
                sufficient.append(subset)
    minimal = [subset for subset in sufficient if not any(set(other) < set(subset) for other in sufficient)]
    classes = []
    for j, value in enumerate(focus_cues):
        if not value:
            classes.append("NotTrue")
        elif all(cues[j] for pair, cues, answer in cases):
            classes.append("Universal")
        elif any(j in subset for subset in minimal):
            classes.append("Discriminative")
        else:
            classes.append("Incidental")
    expected = {
        "scope": "finite_ordered_pair_family", "case_count": n*n, "cue_names": ["same_fiber", "same_state"],
        "focus_cues": focus_cues, "focus_answer": True, "classes": classes,
        "minimal_certificates": [list(subset) for subset in minimal], "layout_eliminable": [False, False],
        "instance_eliminable": [any(pair != tuple(focus) and not cues[j] for pair, cues, answer in cases) for j in range(2)],
        "semantic_bridge": [all(not cues[j] or answer for pair, cues, answer in cases) for j in range(2)],
    }
    _same(record["claimed"], expected, "finite warrant classification, certificate, eliminability, or semantic bridge is forged")
    return {"id": record["id"], "verdict": "certified", **expected}


@_input_boundary
def check_bundle(bundle):
    """Validate a complete bundle, including independently rejected controls."""
    _fields(bundle, ["schema", "schematics", "hierarchies", "deceptions"], "bundle")
    _need(bundle["schema"] == SCHEMA, "unsupported bundle schema")
    identifiers = set()
    for field in ("schematics", "hierarchies", "deceptions", "warrants"):
        for record in _list(bundle.get(field, []), field):
            _fields(record, ["id"], field + " record")
            identifier = _string(record["id"], field + " id", True)
            _need(identifier not in identifiers, "duplicate bundle identifier: " + identifier)
            identifiers.add(identifier)
    result = {"schema": SCHEMA, "status": "valid",
              "schematics": [check_schematic(record) for record in bundle["schematics"]],
              "hierarchies": [check_hierarchy(record) for record in bundle["hierarchies"]],
              "deceptions": [_check_deception(record) for record in bundle["deceptions"]]}
    hierarchies = {record["id"]: record for record in bundle["hierarchies"]}
    for record in bundle["hierarchies"]:
        factorization = record.get("factorization", {})
        if "hierarchy_ids" not in factorization:
            continue
        links = _list(factorization["hierarchy_ids"], "factor hierarchy links")
        _need(len(links) == len(factorization["factors"]), "wrong number of factor hierarchy links")
        for factor, identifier in zip(factorization["factors"], links):
            _string(identifier, "factor hierarchy id", True)
            _need(identifier in hierarchies, "factor hierarchy reference is missing")
            tower = hierarchies[identifier]
            _need(tower["kind"] == record["kind"], "factor hierarchy algebra kind differs")
            source = tower["levels"][0]
            _same({"size": source["size"], "ops": source["ops"]},
                  {"size": factor["size"], "ops": factor["ops"]},
                  "factor hierarchy source differs from the certified coordinate algebra")
    result["warrants"] = [_check_warrant(record, hierarchies) for record in bundle.get("warrants", [])]
    return result


def main(arguments=None):
    paths = sys.argv[1:] if arguments is None else arguments
    if not paths:
        paths = [str(Path(__file__).resolve().with_name("certificates.json"))]
    try:
        summaries = []
        for path in paths:
            if path == "-":
                bundle = json.load(sys.stdin)
            else:
                with open(path, encoding="utf-8") as stream:
                    bundle = json.load(stream)
            summaries.append(check_bundle(bundle))
        print(json.dumps(summaries[0] if len(summaries) == 1 else {"status": "valid", "bundles": summaries}, sort_keys=True))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OSError, RecursionError) as error:
        print(json.dumps({"status": "invalid", "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
