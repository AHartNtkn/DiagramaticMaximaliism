#!/usr/bin/env python3
"""Standalone, exact-rational Q78 certificate and interactive-state verifier.

This file imports only Python's standard library.  It never imports the
synthesizer, a sibling module, or a supplied certificate as executable code.
All derived fields are recomputed.  Transport plans are accepted only after
feasibility, dual feasibility, equality of objectives, and complementary
slackness have been checked with fractions.Fraction.
"""

import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
import re
import sys


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

ZERO = Fraction(0)
ONE = Fraction(1)
VARIABLES = ("X", "Y", "Z")
MAX_SAFE_INTEGER = 2 ** 53 - 1
RATIONAL = re.compile(r"(?:0|-?[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z")


def _fail(path, message):
    raise ValueError(f"{path}: {message}")


def _keys(value, required, optional=(), path="value"):
    if type(value) is not dict:
        _fail(path, "expected an object")
    if any(type(key) is not str for key in value):
        _fail(path, "all property names must be strings")
    required, optional = set(required), set(optional)
    missing = required - value.keys()
    extra = value.keys() - required - optional
    if missing:
        _fail(path, "missing properties " + repr(sorted(missing)))
    if extra:
        _fail(path, "unexpected properties " + repr(sorted(extra)))


def _text(value, path, nonempty=False):
    if type(value) is not str:
        _fail(path, "expected a string")
    if nonempty and not value:
        _fail(path, "expected a nonempty string")
    return value


def _list(value, path, length=None, nonempty=False):
    if type(value) is not list:
        _fail(path, "expected an array")
    if length is not None and len(value) != length:
        _fail(path, f"expected {length} entries, received {len(value)}")
    if nonempty and not value:
        _fail(path, "expected a nonempty array")
    return value


def _integer(value, path, minimum=0, maximum=None):
    if type(value) is not int:
        _fail(path, "expected an integer, not a Boolean or rational string")
    if (value < minimum or value > MAX_SAFE_INTEGER
            or maximum is not None and value > maximum):
        _fail(path, "integer outside permitted range")
    return value


def _rational(value, path):
    if type(value) is not str or not RATIONAL.fullmatch(value):
        _fail(path, "expected a canonical rational string")
    rational = Fraction(value)
    if str(rational) != value:
        _fail(path, "rational must be reduced with positive denominator")
    return rational


def _vector(value, path, length=None, probability=False):
    _list(value, path, length=length, nonempty=True)
    result = [_rational(entry, f"{path}[{i}]") for i, entry in enumerate(value)]
    if probability and (any(entry < 0 for entry in result) or sum(result) != 1):
        _fail(path, "probabilities must be nonnegative and sum to one")
    return result


def _matrix(value, path, rows, cols, nonnegative=False):
    _list(value, path, length=rows)
    result = [_vector(row, f"{path}[{i}]", length=cols)
              for i, row in enumerate(value)]
    if nonnegative and any(entry < 0 for row in result for entry in row):
        _fail(path, "entries must be nonnegative")
    return result


def _encode(value):
    if isinstance(value, Fraction):
        return str(value)
    if type(value) is dict:
        return {key: _encode(child) for key, child in value.items()}
    if type(value) in (list, tuple):
        return [_encode(child) for child in value]
    return value


def _equal(actual, expected, path):
    """Strict structural equality: Python's True == 1 is not admissible."""
    if type(actual) is not type(expected):
        _fail(path, f"wrong type: expected {type(expected).__name__}")
    if type(expected) is dict:
        _keys(actual, expected.keys(), path=path)
        for key in expected:
            _equal(actual[key], expected[key], f"{path}.{key}")
    elif type(expected) is list:
        if len(actual) != len(expected):
            _fail(path, f"expected {len(expected)} entries, received {len(actual)}")
        for i, (left, right) in enumerate(zip(actual, expected)):
            _equal(left, right, f"{path}[{i}]")
    elif actual != expected:
        _fail(path, f"incorrect value; expected {expected!r}, received {actual!r}")


def _sums(matrix):
    return ([sum(row, ZERO) for row in matrix],
            [sum(column, ZERO) for column in zip(*matrix)])


def _minors(matrix):
    n, m = len(matrix), len(matrix[0])
    return [matrix[i][j] * matrix[k][ell] - matrix[i][ell] * matrix[k][j]
            for i in range(n) for k in range(i + 1, n)
            for j in range(m) for ell in range(j + 1, m)]


def _parse_dag(raw, path):
    _list(raw, path)
    edges, seen = [], set()
    for index, edge in enumerate(raw):
        _list(edge, f"{path}[{index}]", length=2)
        for endpoint in edge:
            if type(endpoint) is not str or endpoint not in VARIABLES:
                _fail(path, "DAG vertices must be X, Y, or Z")
        pair = tuple(edge)
        if pair in seen:
            _fail(path, "duplicate DAG edge")
        seen.add(pair)
        edges.append(pair)
    parents = {v: {a for a, b in edges if b == v} for v in VARIABLES}
    remaining, ordered = set(VARIABLES), set()
    while remaining:
        ready = {v for v in remaining if parents[v] <= ordered}
        if not ready:
            _fail(path, "DAG has a directed cycle")
        ordered.update(ready)
        remaining.difference_update(ready)
    return edges


def _parse_table(source, path):
    _keys(source, ("id", "kind", "joint"), ("title", "dag"), path)
    joint = _list(source["joint"], path + ".joint", nonempty=True)
    first = _list(joint[0], path + ".joint[0]", nonempty=True)
    first_cell = _list(first[0], path + ".joint[0][0]", nonempty=True)
    dims = (len(joint), len(first), len(first_cell))
    tensor = [_matrix(row, f"{path}.joint[{i}]", dims[1], dims[2], nonnegative=True)
              for i, row in enumerate(joint)]
    if sum((q for plane in tensor for row in plane for q in row), ZERO) != 1:
        _fail(path + ".joint", "joint probabilities must sum to one")
    dag = _parse_dag(source["dag"], path + ".dag") if "dag" in source else None
    return {"joint": tensor, "dims": dims, "dag": dag}


def _check_plan(plan, model, path):
    rows, cols = _sums(plan)
    if rows != model["mu"] or cols != model["nu"]:
        _fail(path, "transport marginal sums differ from input marginals")
    if any(q < 0 for row in plan for q in row):
        _fail(path, "transport entries must be nonnegative")


def _parse_transport(source, path):
    _keys(source, ("id", "kind", "x", "y", "mu", "nu", "cost"),
          ("title", "candidate"), path)
    x = _vector(source["x"], path + ".x")
    y = _vector(source["y"], path + ".y")
    if any(a >= b for support in (x, y) for a, b in zip(support, support[1:])):
        _fail(path, "ordered supports must be strictly increasing")
    n, m = len(x), len(y)
    model = {"x": x, "y": y,
             "mu": _vector(source["mu"], path + ".mu", n, probability=True),
             "nu": _vector(source["nu"], path + ".nu", m, probability=True),
             "cost": _matrix(source["cost"], path + ".cost", n, m),
             "candidate": None}
    if "candidate" in source:
        model["candidate"] = _matrix(source["candidate"], path + ".candidate", n, m,
                                      nonnegative=True)
        _check_plan(model["candidate"], model, path + ".candidate")
    return model


def _multiply_vector(vector, matrix):
    return [sum((vector[i] * matrix[i][j] for i in range(len(vector))), ZERO)
            for j in range(len(matrix[0]))]


def _parse_markov(source, path):
    _keys(source, ("id", "kind", "transition", "stationary"), ("title",), path)
    raw = _list(source["transition"], path + ".transition", nonempty=True)
    n = len(raw)
    transition = _matrix(raw, path + ".transition", n, n, nonnegative=True)
    if any(sum(row) != 1 for row in transition):
        _fail(path + ".transition", "each transition row must sum to one")
    stationary = _vector(source["stationary"], path + ".stationary", n, probability=True)
    if _multiply_vector(stationary, transition) != stationary:
        _fail(path + ".stationary", "supplied probability vector is not stationary")
    return {"transition": transition, "stationary": stationary}


def _parse_tree(source, path):
    _keys(source, ("id", "kind", "nodes"), ("title", "tail"), path)
    raw_nodes = _list(source["nodes"], path + ".nodes", nonempty=True)
    nodes, roots = {}, []
    for i, raw in enumerate(raw_nodes):
        nodepath = f"{path}.nodes[{i}]"
        _keys(raw, ("id", "parent", "prob", "value"), path=nodepath)
        identity = _text(raw["id"], nodepath + ".id", nonempty=True)
        if identity in nodes:
            _fail(nodepath + ".id", "duplicate node id")
        parent = raw["parent"]
        if parent is not None:
            _text(parent, nodepath + ".parent")
        prob = _rational(raw["prob"], nodepath + ".prob")
        value = _rational(raw["value"], nodepath + ".value")
        if parent is None:
            roots.append(identity)
            if prob != 1:
                _fail(nodepath + ".prob", "root probability must equal one")
        elif prob <= 0:
            _fail(nodepath + ".prob", "nonroot conditional probability must be strictly positive")
        nodes[identity] = {"id": identity, "parent": parent, "prob": prob,
                           "value": value, "children": []}
    if len(roots) != 1:
        _fail(path + ".nodes", "tree must have exactly one root")
    root = roots[0]
    for identity, node in nodes.items():
        parent = node["parent"]
        if parent is not None:
            if parent not in nodes:
                _fail(path + ".nodes", "unknown parent " + repr(parent))
            nodes[parent]["children"].append(identity)
    for node in nodes.values():
        node["children"].sort()
    nodes[root]["mass"], nodes[root]["depth"] = ONE, 0
    order, seen = [root], {root}
    for identity in order:
        node = nodes[identity]
        children = node["children"]
        if children:
            if sum((nodes[c]["prob"] for c in children), ZERO) != 1:
                _fail(path + ".nodes", "child probabilities fail to sum to one at " + repr(identity))
            moment = sum((nodes[c]["prob"] * nodes[c]["value"] for c in children), ZERO)
            if moment != node["value"]:
                _fail(path + ".nodes", "martingale conditional expectation fails at " + repr(identity))
        for child in children:
            if child in seen:
                _fail(path + ".nodes", "tree has a cycle")
            seen.add(child)
            nodes[child]["mass"] = node["mass"] * nodes[child]["prob"]
            nodes[child]["depth"] = node["depth"] + 1
            order.append(child)
    if len(seen) != len(nodes):
        _fail(path + ".nodes", "nodes are disconnected from root or form a cycle")
    tail = None
    if "tail" in source:
        raw_tail = source["tail"]
        _keys(raw_tail, ("survival", "initial", "horizon"), path=path + ".tail")
        r = _rational(raw_tail["survival"], path + ".tail.survival")
        a = _rational(raw_tail["initial"], path + ".tail.initial")
        horizon = _integer(raw_tail["horizon"], path + ".tail.horizon", minimum=1)
        if not 0 < r < 1 or a <= 0:
            _fail(path + ".tail", "require 0 < survival < 1 and initial > 0")
        if len(nodes) != 2 * horizon + 1:
            _fail(path + ".tail", "node count differs from the declared survival horizon")
        expected_ids = {f"alive_{n}" for n in range(horizon + 1)} | {
            f"dead_{n}" for n in range(1, horizon + 1)}
        if nodes.keys() != expected_ids or root != "alive_0":
            _fail(path + ".tail", "finite tree does not match the declared survival family")
        for n in range(horizon + 1):
            alive = nodes[f"alive_{n}"]
            want_parent = None if n == 0 else f"alive_{n - 1}"
            if (alive["parent"] != want_parent or alive["prob"] != (ONE if n == 0 else r)
                    or alive["value"] != a / r ** n):
                _fail(path + ".tail", "alive branch differs from declared family")
            if n:
                dead = nodes[f"dead_{n}"]
                if (dead["parent"] != want_parent or dead["prob"] != 1 - r
                        or dead["value"] != 0 or dead["children"]):
                    _fail(path + ".tail", "stopped branch differs from declared family")
        tail = {"survival": r, "initial": a, "horizon": horizon}
    return {"nodes": nodes, "root": root, "order": order, "tail": tail}


PARSERS = {"table": _parse_table, "transport": _parse_transport,
           "markov": _parse_markov, "martingale": _parse_tree}


def _parse_source(source):
    _keys(source, ("schema", "systems"), path="source")
    if source["schema"] != "q78-input-v1" or type(source["schema"]) is not str:
        _fail("source.schema", "expected q78-input-v1")
    _list(source["systems"], "source.systems", nonempty=True)
    models, seen = [], set()
    for i, system in enumerate(source["systems"]):
        path = f"source.systems[{i}]"
        if type(system) is not dict:
            _fail(path, "expected an object")
        identity = _text(system.get("id"), path + ".id", nonempty=True)
        kind = _text(system.get("kind"), path + ".kind")
        if identity in seen:
            _fail(path + ".id", "system ids must be unique")
        seen.add(identity)
        if kind not in PARSERS:
            _fail(path + ".kind", "unknown probabilistic system kind")
        if "title" in system:
            _text(system["title"], path + ".title")
        model = PARSERS[kind](system, path)
        model.update(id=identity, kind=kind)
        models.append(model)
    return models


def _table_marginal(model, first, second, fixed=None):
    dims, joint = model["dims"], model["joint"]
    matrix = [[ZERO for _ in range(dims[second])] for _ in range(dims[first])]
    fixed = {} if fixed is None else fixed
    for coordinates in itertools.product(*(range(size) for size in dims)):
        if all(coordinates[axis] == value for axis, value in fixed.items()):
            x, y, z = coordinates
            matrix[coordinates[first]][coordinates[second]] += joint[x][y][z]
    return matrix


def _table_state(model, z=None, orientation="xy"):
    matrix = _table_marginal(model, 0, 1, {} if z is None else {2: z})
    if orientation == "yx":
        matrix = [list(column) for column in zip(*matrix)]
    mass = sum((q for row in matrix for q in row), ZERO)
    if mass:
        matrix = [[q / mass for q in row] for row in matrix]
    row_sums, col_sums = _sums(matrix)
    minors = _minors(matrix) if mass else []
    rectangles, x = [], ZERO
    if mass:
        for i, width in enumerate(row_sums):
            if width:
                y = ZERO
                for j, area in enumerate(matrix[i]):
                    height = area / width
                    rectangles.append({"row": i, "col": j, "x": x, "y": y,
                                       "width": width, "height": height, "area": area})
                    y += height
            x += width
    return {"matrix": matrix, "mass": mass, "row_sums": row_sums,
            "col_sums": col_sums, "independent": all(q == 0 for q in minors) if mass else None,
            "minors": minors, "rectangles": rectangles, "null": mass == 0}


def _ci_results(model):
    results = []
    for a, b in itertools.combinations(range(3), 2):
        remaining = next(axis for axis in range(3) if axis not in (a, b))
        for conditioned in (False, True):
            strata = []
            for value in range(model["dims"][remaining]) if conditioned else [None]:
                matrix = _table_marginal(model, a, b, {remaining: value} if conditioned else {})
                mass = sum((q for row in matrix for q in row), ZERO)
                strata.append({"given_values": [value] if conditioned else [],
                               "mass": mass, "minors": _minors(matrix)})
            independent = all(all(q == 0 for q in row["minors"])
                              for row in strata if row["mass"] > 0)
            results.append({"a": VARIABLES[a], "b": VARIABLES[b],
                            "given": [VARIABLES[remaining]] if conditioned else [],
                            "independent": independent, "strata": strata})
    return results


def _d_separated(edges, a, b, given):
    ancestors = {a, b, *given}
    while True:
        enlarged = ancestors | {u for u, v in edges if v in ancestors}
        if enlarged == ancestors:
            break
        ancestors = enlarged
    adjacency = {v: set() for v in ancestors}
    for u, v in edges:
        if u in ancestors and v in ancestors:
            adjacency[u].add(v)
            adjacency[v].add(u)
    for vertex in ancestors:
        parents = [u for u, v in edges if v == vertex and u in ancestors]
        for u, v in itertools.combinations(parents, 2):
            adjacency[u].add(v)
            adjacency[v].add(u)
    visited, frontier = set(given), [a]
    while frontier:
        vertex = frontier.pop()
        if vertex == b:
            return False
        if vertex not in visited:
            visited.add(vertex)
            frontier.extend(adjacency[vertex] - visited)
    return True


def _factorizes(model):
    edges, dims, joint = model["dag"], model["dims"], model["joint"]
    parents = {axis: [VARIABLES.index(u) for u, v in edges if v == VARIABLES[axis]]
               for axis in range(3)}
    denominators, numerators = {}, {}
    for axis in range(3):
        denominators[axis], numerators[axis] = {}, {}
        for xyz in itertools.product(*(range(size) for size in dims)):
            weight = joint[xyz[0]][xyz[1]][xyz[2]]
            parent_values = tuple(xyz[p] for p in parents[axis])
            numer_key = (parent_values, xyz[axis])
            denominators[axis][parent_values] = denominators[axis].get(parent_values, ZERO) + weight
            numerators[axis][numer_key] = numerators[axis].get(numer_key, ZERO) + weight
    for xyz in itertools.product(*(range(size) for size in dims)):
        product = ONE
        for axis in range(3):
            parent_values = tuple(xyz[p] for p in parents[axis])
            denominator = denominators[axis][parent_values]
            numerator = numerators[axis][(parent_values, xyz[axis])]
            product *= numerator / denominator if denominator else ZERO
        if product != joint[xyz[0]][xyz[1]][xyz[2]]:
            return False
    return True


def _odds_ratio(matrix):
    if any(q <= 0 for row in matrix for q in row):
        return None
    return matrix[0][0] * matrix[1][1] / (matrix[0][1] * matrix[1][0])


def _simpson(model):
    n, m, d = model["dims"]
    if (n, m) != (2, 2):
        return {"defined": False, "marginal_odds_ratio": None,
                "conditional_odds_ratios": [None] * d, "reversal": False, "direction": 0}
    marginal = _odds_ratio(_table_marginal(model, 0, 1))
    conditional, active = [], []
    for z in range(d):
        matrix = _table_marginal(model, 0, 1, {2: z})
        ratio = _odds_ratio(matrix)
        conditional.append(ratio)
        if any(q > 0 for row in matrix for q in row):
            active.append(ratio)
    defined = marginal is not None and all(q is not None for q in active)
    direction = 0
    if defined and all(q > 1 for q in active) and marginal < 1:
        direction = 1
    elif defined and all(q < 1 for q in active) and marginal > 1:
        direction = -1
    return {"defined": defined, "marginal_odds_ratio": marginal,
            "conditional_odds_ratios": conditional, "reversal": direction != 0,
            "direction": direction}


def _table_result(model):
    independences = _ci_results(model)
    dag = None
    if model["dag"] is not None:
        dag = {"factorizes": _factorizes(model), "d_separation": [
            {"a": row["a"], "b": row["b"], "given": row["given"],
             "separated": _d_separated(model["dag"], row["a"], row["b"], row["given"]),
             "independent": row["independent"]} for row in independences]}
    views = [dict(_table_state(model, z, orientation), z=z, orientation=orientation)
             for z in [None, *range(model["dims"][2])] for orientation in ("xy", "yx")]
    return {"id": model["id"], "kind": "table", "views": views,
            "independences": independences, "dag": dag, "simpson": _simpson(model)}


def _indices(n, m):
    for i in range(n):
        for k in range(i + 1, n):
            for j in range(m):
                for ell in range(j + 1, m):
                    yield i, k, j, ell


def _crossings(plan):
    return [{"i": i, "k": k, "j": j, "l": ell}
            for i, k, j, ell in _indices(len(plan), len(plan[0]))
            if plan[i][ell] > 0 and plan[k][j] > 0]


def _cost(plan, cost):
    return sum((q * c for row, costs in zip(plan, cost) for q, c in zip(row, costs)), ZERO)


def _delta(cost, i, k, j, ell):
    return cost[i][ell] + cost[k][j] - cost[i][j] - cost[k][ell]


def _uncrossing(plan, cost):
    for crossing in _crossings(plan):
        i, k, j, ell = (crossing[key] for key in ("i", "k", "j", "l"))
        delta = _delta(cost, i, k, j, ell)
        if delta > 0:
            epsilon = min(plan[i][ell], plan[k][j])
            after = [row[:] for row in plan]
            after[i][ell] -= epsilon
            after[k][j] -= epsilon
            after[i][j] += epsilon
            after[k][ell] += epsilon
            return dict(crossing, epsilon=epsilon, improvement=epsilon * delta, after=after)
    return None


def _monotone(mu, nu):
    left, lower, plan = ZERO, ZERO, []
    for mass in mu:
        right, lower, row = left + mass, ZERO, []
        for other in nu:
            upper = lower + other
            row.append(max(ZERO, min(right, upper) - max(left, lower)))
            lower = upper
        plan.append(row)
        left = right
    return plan


def _tight_forest(slack):
    n, m = len(slack), len(slack[0])
    parents = list(range(n + m))
    def representative(vertex):
        while parents[vertex] != vertex:
            parents[vertex] = parents[parents[vertex]]
            vertex = parents[vertex]
        return vertex
    for i in range(n):
        for j in range(m):
            if slack[i][j] == 0:
                left, right = representative(i), representative(n + j)
                if left == right:
                    return False
                parents[left] = right
    return True


def _transport_result(model, supplied, path):
    fields = ("id", "kind", "plan", "phi", "psi", "slack", "primal", "dual",
              "monge_deltas", "strict_monge", "weak_monge", "crossings", "monotone",
              "monotone_cost", "unique", "uniqueness_basis", "candidate")
    _keys(supplied, fields, path=path)
    n, m = len(model["mu"]), len(model["nu"])
    plan = _matrix(supplied["plan"], path + ".plan", n, m, nonnegative=True)
    _check_plan(plan, model, path + ".plan")
    phi = _vector(supplied["phi"], path + ".phi", n)
    psi = _vector(supplied["psi"], path + ".psi", m)
    cost = model["cost"]
    slack = [[cost[i][j] - phi[i] - psi[j] for j in range(m)] for i in range(n)]
    for i in range(n):
        for j in range(m):
            if slack[i][j] < 0:
                _fail(path + ".phi/psi", "dual feasibility fails")
            if plan[i][j] > 0 and slack[i][j] != 0:
                _fail(path + ".plan", "complementary slackness fails on a positive plan entry")
    primal = _cost(plan, cost)
    dual = sum((q * v for q, v in zip(model["mu"], phi)), ZERO) + sum(
        (q * v for q, v in zip(model["nu"], psi)), ZERO)
    if primal != dual:
        _fail(path, "primal and dual objectives differ")
    deltas = [{"i": i, "k": k, "j": j, "l": ell, "delta": _delta(cost, i, k, j, ell)}
              for i, k, j, ell in _indices(n, m)]
    strict = all(row["delta"] > 0 for row in deltas)
    weak = all(row["delta"] >= 0 for row in deltas)
    basis = "strict_monge" if strict else "tight_forest" if _tight_forest(slack) else None
    monotone = _monotone(model["mu"], model["nu"])
    candidate = model["candidate"]
    candidate_result = None if candidate is None else {
        "plan": candidate, "cost": _cost(candidate, cost), "crossings": _crossings(candidate),
        "uncrossing": _uncrossing(candidate, cost)}
    model["optimal"], model["dual"], model["monotone"] = plan, dual, monotone
    return {"id": model["id"], "kind": "transport", "plan": plan, "phi": phi, "psi": psi,
            "slack": slack, "primal": primal, "dual": dual, "monge_deltas": deltas,
            "strict_monge": strict, "weak_monge": weak, "crossings": _crossings(plan),
            "monotone": monotone, "monotone_cost": _cost(monotone, cost),
            "unique": True if basis else None, "uniqueness_basis": basis,
            "candidate": candidate_result}


def _markov_result(model):
    pi, transition = model["stationary"], model["transition"]
    n = len(pi)
    flux = [[pi[i] * transition[i][j] for j in range(n)] for i in range(n)]
    currents = [[flux[i][j] - flux[j][i] for j in range(n)] for i in range(n)]
    witness = next(({"i": i, "j": j, "current": currents[i][j]}
                    for i in range(n) for j in range(i + 1, n) if currents[i][j]), None)
    return {"id": model["id"], "kind": "markov", "flux": flux,
            "stationary_next": _multiply_vector(pi, transition), "stationary": True,
            "reversible": witness is None, "currents": currents, "witness": witness}


def _cut_state(model, stops):
    nodes, root = model["nodes"], model["root"]
    selected, cut, pending = set(stops), [], [root]
    while pending:
        identity = pending.pop()
        node = nodes[identity]
        if identity in selected or not node["children"]:
            cut.append({"id": identity, "mass": node["mass"], "value": node["value"],
                        "moment": node["mass"] * node["value"]})
        else:
            pending.extend(node["children"])
    cut.sort(key=lambda row: row["id"])
    mass = sum((row["mass"] for row in cut), ZERO)
    mean = sum((row["moment"] for row in cut), ZERO)
    initial = nodes[root]["value"]
    return {"cut": cut, "mass": mass, "mean": mean, "initial": initial,
            "balanced": mass == 1 and mean == initial}


def _tree_result(model):
    nodes = model["nodes"]
    ordered = [nodes[identity] for identity in sorted(nodes)]
    forks = []
    for node in ordered:
        if node["children"]:
            children = [nodes[identity] for identity in node["children"]]
            forks.append({"id": node["id"],
                          "child_mass": sum((child["mass"] for child in children), ZERO),
                          "child_moment": sum((child["mass"] * child["value"] for child in children), ZERO),
                          "parent_moment": node["mass"] * node["value"]})
    levels = [_cut_state(model, [node["id"] for node in ordered
                                if node["children"] and node["depth"] >= depth])
              for depth in range(max(node["depth"] for node in ordered) + 1)]
    counts = {}
    for identity in reversed(model["order"]):
        children = nodes[identity]["children"]
        counts[identity] = 1 + math.prod(counts[child] for child in children) if children else 1
    tail = None
    if model["tail"] is not None:
        family = model["tail"]
        r, a, horizon = family["survival"], family["initial"], family["horizon"]
        tail = [{"n": n, "tail_mass": r ** n, "tail_value": a / r ** n,
                 "tail_moment": a, "stopped_mass": 1 - r ** n, "stopped_value": ZERO,
                 "truncated_mean": a, "limit_mean": ZERO, "defect": a}
                for n in range(horizon + 1)]
    return {"id": model["id"], "kind": "martingale", "nodes": ordered,
            "forks": forks, "levels": levels, "cut_count": str(counts[model["root"]]), "tail": tail}


def _validated(document, expected_source=None):
    _keys(document, ("schema", "source", "source_sha256", "results"), path="certificate")
    if type(document["schema"]) is not str or document["schema"] != "q78-certificate-v1":
        _fail("certificate.schema", "expected q78-certificate-v1")
    models = _parse_source(document["source"])
    if expected_source is not None:
        _parse_source(expected_source)
        _equal(document["source"], expected_source, "certificate.source/input")
    try:
        canonical = json.dumps(document["source"], sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeError) as error:
        _fail("certificate.source", "cannot encode canonical UTF-8 JSON: " + str(error))
    digest = hashlib.sha256(canonical).hexdigest()
    _equal(document["source_sha256"], digest, "certificate.source_sha256")
    _list(document["results"], "certificate.results", length=len(models))
    for i, (model, result) in enumerate(zip(models, document["results"])):
        path = f"certificate.results[{i}]"
        if model["kind"] == "transport":
            expected = _transport_result(model, result, path)
        elif model["kind"] == "table":
            expected = _table_result(model)
        elif model["kind"] == "markov":
            expected = _markov_result(model)
        else:
            expected = _tree_result(model)
        _equal(result, _encode(expected), path)
    return {"ok": True, "source_sha256": digest, "systems": len(models)}, models


def validate(document, expected_source=None):
    """Return a verification summary; raise ValueError on any invalid field."""
    summary, _ = _validated(document, expected_source)
    return summary


def _state_query(models, query):
    if type(query) is not dict:
        _fail("query", "expected an object")
    identity = _text(query.get("system"), "query.system")
    kind = _text(query.get("kind"), "query.kind")
    model = next((item for item in models if item["id"] == identity), None)
    if model is None:
        _fail("query.system", "unknown system id")
    if kind != model["kind"]:
        _fail("query.kind", "query kind does not match selected system")
    if kind == "table":
        _keys(query, ("kind", "system", "orientation"), ("z",), "query")
        orientation = _text(query["orientation"], "query.orientation")
        if orientation not in ("xy", "yx"):
            _fail("query.orientation", "expected xy or yx")
        z = query.get("z")
        if z is not None:
            _integer(z, "query.z", maximum=model["dims"][2] - 1)
        return _encode(_table_state(model, z, orientation))
    if kind == "transport":
        _keys(query, ("kind", "system", "plan", "steps"), path="query")
        name = _text(query["plan"], "query.plan")
        if name not in ("optimal", "candidate", "monotone"):
            _fail("query.plan", "expected optimal, candidate, or monotone")
        steps = _integer(query["steps"], "query.steps", maximum=10000)
        if model[name] is None:
            _fail("query.plan", "source supplies no candidate plan")
        plan, improvements = [row[:] for row in model[name]], []
        for _ in range(steps):
            change = _uncrossing(plan, model["cost"])
            if change is None:
                break
            improvements.append(change["improvement"])
            plan = change["after"]
        cost = _cost(plan, model["cost"])
        rows, cols = _sums(plan)
        return _encode({"plan": plan, "cost": cost, "row_sums": rows, "col_sums": cols,
                        "crossings": _crossings(plan), "dual_gap": cost - model["dual"],
                        "improvements": improvements})
    if kind == "markov":
        _keys(query, ("kind", "system", "steps"), ("distribution",), "query")
        steps = _integer(query["steps"], "query.steps")
        vector = (_vector(query["distribution"], "query.distribution", len(model["stationary"]),
                          probability=True) if "distribution" in query else model["stationary"][:])
        if vector == model["stationary"]:
            return _encode({"distribution": vector, "mass": ONE, "stationary": True})
        power = model["transition"]
        while steps:
            if steps & 1:
                vector = _multiply_vector(vector, power)
            steps //= 2
            if steps:
                power = [_multiply_vector(row, power) for row in power]
        return _encode({"distribution": vector, "mass": sum(vector, ZERO),
                        "stationary": vector == model["stationary"]})
    _keys(query, ("kind", "system", "stops"), path="query")
    stops = _list(query["stops"], "query.stops")
    seen = set()
    for i, identity in enumerate(stops):
        _text(identity, f"query.stops[{i}]")
        if identity in seen:
            _fail("query.stops", "duplicate stop id")
        seen.add(identity)
        if identity not in model["nodes"]:
            _fail("query.stops", "unknown stop id")
        if not model["nodes"][identity]["children"]:
            _fail("query.stops", "leaf ids are not selectable stops")
    return _encode(_cut_state(model, stops))


def state(document, query):
    """Validate a certificate, then derive one exact interactive state."""
    _, models = _validated(document)
    return _state_query(models, query)


def _json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _fail("JSON", "duplicate property " + repr(key))
        result[key] = value
    return result


def _json_constant(value):
    _fail("JSON", "non-finite numeric token " + value)


def _load(path):
    with open(path, "r", encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=_json_pairs, parse_constant=_json_constant)


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        _fail("arguments", message)


def main(argv=None):
    parser = _ArgumentParser(description=__doc__)
    parser.add_argument("certificate", help="Q78 certificate JSON")
    parser.add_argument("--input", help="independently supplied source JSON to bind")
    parser.add_argument("--states", help="JSON array of exact state queries")
    try:
        args = parser.parse_args(argv)
        document = _load(args.certificate)
        source = _load(args.input) if args.input else None
        summary, models = _validated(document, source)
        if args.states:
            queries = _list(_load(args.states), "queries")
            answer = {"ok": True, "states": [_state_query(models, query) for query in queries]}
        else:
            answer = summary
        print(json.dumps(answer, sort_keys=True, ensure_ascii=True, separators=(",", ":")))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, OSError, RecursionError) as error:
        print(json.dumps({"ok": False, "error": str(error)}, ensure_ascii=True, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    sys.exit(main())
