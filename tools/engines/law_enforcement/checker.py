#!/usr/bin/env python3
"""Q87 exact certificate checker. Pure stdlib; no compiler or sibling imports.

Usage: python3 -I checker.py SOURCE.json CERTIFICATE.json

The source is part of the untrusted input. Every finite search prefix, rule
measure, overlap, reduction path, monoid axiom, KKT equation, LP optimum face,
finite-state distance, ledger evaluation, and Pareto comparison is replayed.
"""

from collections import deque
from fractions import Fraction
from itertools import combinations
import hashlib
import json
import re
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


class CheckFailure(ValueError):
    pass


def require(condition, where, reason):
    if not condition:
        raise CheckFailure(where + ": " + reason)


def fields(value, required, where, optional=()):
    require(type(value) is dict, where, "expected a JSON record")
    actual = set(value)
    need = set(required)
    allowed = need | set(optional)
    require(need <= actual and actual <= allowed, where,
            "missing or unknown fields")
    return value


def array(value, where):
    require(type(value) is list, where, "expected a JSON list")
    return value


def text(value, where, nonempty=False):
    require(type(value) is str and (not nonempty or bool(value)), where,
            "expected a string" + (" with positive length" if nonempty else ""))
    return value


def integer(value, where, minimum=None, maximum=None):
    require(type(value) is int, where, "expected an integer, excluding booleans")
    require(minimum is None or value >= minimum, where, "integer below allowed range")
    require(maximum is None or value <= maximum, where, "integer above allowed range")
    return value


def rational(value, where, certificate=False):
    if type(value) is int and not certificate:
        return Fraction(value)
    require(type(value) is str, where, "expected an exact canonical rational string")
    require(re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", value) is not None,
            where, "invalid rational syntax")
    parsed = Fraction(value)
    require(str(parsed) == value, where, "rational is not in canonical reduced form")
    return parsed


def vector(value, where, length=None, certificate=False):
    array(value, where)
    require(length is None or len(value) == length, where, "wrong vector length")
    return tuple(rational(v, where + "[" + str(i) + "]", certificate)
                 for i, v in enumerate(value))


def serialized(value):
    return [str(v) for v in value]


def exact_equal(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is list:
        return len(left) == len(right) and all(exact_equal(a, b) for a, b in zip(left, right))
    if type(left) is dict:
        return set(left) == set(right) and all(exact_equal(left[k], right[k]) for k in right)
    return left == right


def same(actual, expected, where):
    require(exact_equal(actual, expected), where, "does not equal independently checked value")


def named_records(value, where):
    array(value, where)
    ids = set()
    for i, record in enumerate(value):
        require(type(record) is dict and "id" in record, where, "record has no id")
        key = text(record["id"], where + "[" + str(i) + "].id", True)
        require(key not in ids, where, "duplicate id")
        ids.add(key)
    return value


def ids(value, domain, where, nonempty=False):
    array(value, where)
    require(not nonempty or len(value) > 0, where, "empty list is not allowed")
    seen = set()
    for i, name in enumerate(value):
        text(name, where + "[" + str(i) + "]", True)
        require(name in domain, where, "undefined id")
        require(name not in seen, where, "duplicate id")
        seen.add(name)
    return value


def dot(a, b):
    return sum((u * v for u, v in zip(a, b)), Fraction(0))


def solve_square(matrix, rhs):
    """Exact Gaussian elimination; singular active sets have no returned point."""
    n = len(rhs)
    augmented = [list(row) + [b] for row, b in zip(matrix, rhs)]
    for col in range(n):
        pivot = next((i for i in range(col, n) if augmented[i][col] != 0), None)
        if pivot is None:
            return None
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        scale = augmented[col][col]
        augmented[col] = [entry / scale for entry in augmented[col]]
        for row in range(n):
            if row != col and augmented[row][col] != 0:
                factor = augmented[row][col]
                augmented[row] = [a - factor * b for a, b in zip(augmented[row], augmented[col])]
    return tuple(row[-1] for row in augmented)


def vertices(rows, rhs, dimension):
    """All feasible vertices, including for lower-dimensional feasible sets."""
    result = set()
    for chosen in combinations(range(len(rows)), dimension):
        point = solve_square([rows[i] for i in chosen], [rhs[i] for i in chosen])
        if point is not None and all(dot(row, point) <= b for row, b in zip(rows, rhs)):
            result.add(point)
    return sorted(result)


def word(value, alphabet, where, nonempty=False):
    text(value, where, nonempty)
    require(all(letter in alphabet for letter in value), where, "letter outside alphabet")
    return value


def normalize(start, rules, selected):
    """Leftmost reduction, breaking rule ties by original basis index."""
    current = start
    while True:
        found = False
        for position in range(len(current)):
            for index in selected:
                lhs, rhs = rules[index]
                if current.startswith(lhs, position):
                    current = current[:position] + rhs + current[position + len(lhs):]
                    found = True
                    break
            if found:
                break
        if not found:
            return current


def replay_path(start, path, rules, selected, where):
    array(path, where)
    current = start
    allowed = set(selected)
    for step_number, step in enumerate(path):
        loc = where + "[" + str(step_number) + "]"
        fields(step, ("rule", "position"), loc)
        index = integer(step["rule"], loc + ".rule", 0, len(rules) - 1)
        require(index in allowed, loc, "path uses an unselected rule")
        position = integer(step["position"], loc + ".position", 0, len(current))
        lhs, rhs = rules[index]
        require(current.startswith(lhs, position), loc, "rewrite lhs does not match")
        current = current[:position] + rhs + current[position + len(lhs):]
    require(not any(lhs in current for i, (lhs, rhs) in enumerate(rules) if i in allowed),
            where, "path endpoint is reducible")
    return current


def all_overlaps(rules, selected):
    for i in selected:
        li, ri = rules[i]
        for j in selected:
            lj, rj = rules[j]
            for offset in range(1 - len(lj), len(li)):
                left_position = max(0, -offset)
                right_position = max(0, offset)
                span = max(left_position + len(li), right_position + len(lj))
                letters = [None] * span
                for k, letter in enumerate(li):
                    letters[left_position + k] = letter
                consistent = True
                for k, letter in enumerate(lj):
                    slot = right_position + k
                    if letters[slot] is not None and letters[slot] != letter:
                        consistent = False
                        break
                    letters[slot] = letter
                if consistent:
                    merged = "".join(letters)
                    yield {"i": i, "j": j, "offset": offset, "word": merged,
                           "left": merged[:left_position] + ri + merged[left_position + len(li):],
                           "right": merged[:right_position] + rj + merged[right_position + len(lj):]}


def check_monoid(record, alphabet, where):
    fields(record, ("table", "identity", "generators"), where)
    table = array(record["table"], where + ".table")
    n = len(table)
    require(n > 0, where, "a monoid must have at least one element")
    for i, row in enumerate(table):
        array(row, where + ".table")
        require(len(row) == n, where, "monoid table is not square")
        for j, entry in enumerate(row):
            integer(entry, where + ".table[" + str(i) + "][" + str(j) + "]", 0, n - 1)
    identity = integer(record["identity"], where + ".identity", 0, n - 1)
    for a in range(n):
        require(table[a][identity] == a and table[identity][a] == a, where, "identity axiom fails")
        for b in range(n):
            for c in range(n):
                require(table[table[a][b]][c] == table[a][table[b][c]], where, "associativity fails")
    generators = record["generators"]
    fields(generators, alphabet, where + ".generators")
    for letter, value in generators.items():
        integer(value, where + ".generators." + letter, 0, n - 1)
    representatives = [None] * n
    representatives[identity] = ""
    queue = deque([identity])
    while queue:
        element = queue.popleft()
        for letter in alphabet:
            target = table[element][generators[letter]]
            if representatives[target] is None:
                representatives[target] = representatives[element] + letter
                queue.append(target)
    require(all(value is not None for value in representatives), where, "generators do not generate monoid")
    return table, identity, generators, representatives


def evaluate_word(value, monoid):
    table, identity, generators, representatives = monoid
    result = identity
    for letter in value:
        result = table[result][generators[letter]]
    return result


CANDIDATE_FIELDS = ("indices", "terminating", "measure_failure", "sound", "unsound_rule",
                    "critical_pairs", "confluent", "normal_forms", "closure", "complete", "accepted")


def check_candidate(candidate, expected_indices, rules, alphabet, monoid, where):
    fields(candidate, CANDIDATE_FIELDS, where)
    same(candidate["indices"], expected_indices, where + ".indices")
    ranks = {letter: index for index, letter in enumerate(alphabet)}
    measure = lambda w: (len(w), tuple(ranks[c] for c in w))
    bad = next((i for i in expected_indices if measure(rules[i][0]) <= measure(rules[i][1])), None)
    same(candidate["terminating"], bad is None, where + ".terminating")
    same(candidate["measure_failure"], bad, where + ".measure_failure")
    if bad is not None:
        for key in ("sound", "unsound_rule", "confluent", "normal_forms", "closure", "complete"):
            same(candidate[key], None, where + "." + key)
        same(candidate["critical_pairs"], [], where + ".critical_pairs")
        same(candidate["accepted"], False, where + ".accepted")
        return False
    unsound = None if monoid is None else next((i for i in expected_indices
        if evaluate_word(rules[i][0], monoid) != evaluate_word(rules[i][1], monoid)), None)
    sound = None if monoid is None else unsound is None
    same(candidate["sound"], sound, where + ".sound")
    same(candidate["unsound_rule"], unsound, where + ".unsound_rule")
    peaks = array(candidate["critical_pairs"], where + ".critical_pairs")
    overlap_iterator = iter(all_overlaps(rules, expected_indices))
    confluent = True
    for number, peak in enumerate(peaks):
        loc = where + ".critical_pairs[" + str(number) + "]"
        expected = next(overlap_iterator, None)
        require(expected is not None, loc, "extra critical pair")
        fields(peak, tuple(expected) + ("left_path", "right_path", "left_nf", "right_nf"), loc)
        for key, value in expected.items():
            same(peak[key], value, loc + "." + key)
        left_nf = replay_path(expected["left"], peak["left_path"], rules, expected_indices, loc + ".left_path")
        right_nf = replay_path(expected["right"], peak["right_path"], rules, expected_indices, loc + ".right_path")
        same(peak["left_nf"], left_nf, loc + ".left_nf")
        same(peak["right_nf"], right_nf, loc + ".right_nf")
        confluent = confluent and left_nf == right_nf
    require(next(overlap_iterator, None) is None, where, "missing critical pair")
    same(candidate["confluent"], confluent, where + ".confluent")
    complete = None
    if monoid is None:
        same(candidate["normal_forms"], None, where + ".normal_forms")
        same(candidate["closure"], None, where + ".closure")
    else:
        table, identity, generators, representatives = monoid
        nfs = [normalize(value, rules, expected_indices) for value in representatives]
        same(candidate["normal_forms"], nfs, where + ".normal_forms")
        closure = array(candidate["closure"], where + ".closure")
        require(len(closure) == len(table) * len(alphabet), where, "incomplete semantic closure table")
        closure_holds = True
        for m in range(len(table)):
            for j, letter in enumerate(alphabet):
                loc = where + ".closure[" + str(m * len(alphabet) + j) + "]"
                witness = closure[m * len(alphabet) + j]
                fields(witness, ("m", "letter", "start", "target", "path", "nf"), loc)
                start = nfs[m] + letter
                target = nfs[table[m][generators[letter]]]
                for key, expected in (("m", m), ("letter", letter), ("start", start), ("target", target)):
                    same(witness[key], expected, loc + "." + key)
                endpoint = replay_path(start, witness["path"], rules, expected_indices, loc + ".path")
                same(witness["nf"], endpoint, loc + ".nf")
                closure_holds = closure_holds and endpoint == target
        complete = sound and confluent and len(set(nfs)) == len(nfs) and closure_holds
    same(candidate["complete"], complete, where + ".complete")
    accepted = confluent and (complete if monoid is not None else True)
    same(candidate["accepted"], accepted, where + ".accepted")
    return accepted


def check_rewrite(source, certificate, where):
    fields(source, ("id", "alphabet", "mode", "basis"), where + ".source", ("monoid",))
    fields(certificate, ("id", "mode", "selected", "candidates"), where)
    same(certificate["id"], source["id"], where + ".id")
    mode = source["mode"]
    require(type(mode) is str and mode in ("synthesize", "verify"), where, "unknown rewrite mode")
    same(certificate["mode"], mode, where + ".mode")
    alphabet = array(source["alphabet"], where + ".alphabet")
    require(len(alphabet) > 0, where, "empty alphabet is outside declared scope")
    require(all(type(a) is str and len(a) == 1 for a in alphabet), where, "alphabet letters must have length one")
    require(len(set(alphabet)) == len(alphabet), where, "duplicate alphabet letter")
    basis = array(source["basis"], where + ".basis")
    rules = []
    for index, rule in enumerate(basis):
        loc = where + ".basis[" + str(index) + "]"
        fields(rule, ("lhs", "rhs"), loc)
        rules.append((word(rule["lhs"], alphabet, loc + ".lhs", True), word(rule["rhs"], alphabet, loc + ".rhs")))
    require(mode != "synthesize" or "monoid" in source, where, "synthesis requires finite monoid")
    monoid = check_monoid(source["monoid"], alphabet, where + ".monoid") if "monoid" in source else None
    if mode == "verify":
        choices = iter([list(range(len(rules)))])
    else:
        choices = (list(indices) for size in range(len(rules) + 1)
                   for indices in combinations(range(len(rules)), size))
    candidates = array(certificate["candidates"], where + ".candidates")
    selected = None
    for number, candidate in enumerate(candidates):
        require(selected is None, where, "candidate search continues after first success")
        expected = next(choices, None)
        require(expected is not None, where, "extra candidate beyond search basis")
        if check_candidate(candidate, expected, rules, alphabet, monoid,
                           where + ".candidates[" + str(number) + "]"):
            selected = expected
    if selected is None:
        require(next(choices, None) is None, where, "search stopped without success or full exhaustion")
    same(certificate["selected"], selected, where + ".selected")
    return {"alphabet": alphabet, "rules": rules, "selected": selected}


def piece_constraints(piece, where):
    fields(piece, ("bounds", "inequalities"), where)
    bounds = array(piece["bounds"], where + ".bounds")
    dimension = len(bounds)
    require(dimension > 0, where, "region dimension must be positive")
    parsed_bounds = []
    for index, interval in enumerate(bounds):
        bound = vector(interval, where + ".bounds[" + str(index) + "]", 2)
        require(bound[0] <= bound[1], where, "empty bound interval")
        parsed_bounds.append(bound)
    inequalities = array(piece["inequalities"], where + ".inequalities")
    rows, rhs = [], []
    for number, constraint in enumerate(inequalities):
        loc = where + ".inequalities[" + str(number) + "]"
        fields(constraint, ("a", "b", "law"), loc)
        text(constraint["law"], loc + ".law", True)
        rows.append(vector(constraint["a"], loc + ".a", dimension))
        rhs.append(rational(constraint["b"], loc + ".b"))
    for index, (lo, hi) in enumerate(parsed_bounds):
        row = tuple(Fraction(int(j == index)) for j in range(dimension))
        rows.extend((row, tuple(-v for v in row)))
        rhs.extend((hi, -lo))
    require(bool(vertices(rows, rhs, dimension)), where, "empty polytope")
    return dimension, rows, rhs


def check_kkt(point, lambdas, rows, rhs, gradient, where):
    require(all(dot(row, point) <= b for row, b in zip(rows, rhs)), where, "primal infeasibility")
    require(all(value >= 0 for value in lambdas), where, "negative KKT multiplier")
    require(all(value * (dot(row, point) - b) == 0 for value, row, b in zip(lambdas, rows, rhs)),
            where, "complementarity fails")
    require(all(gradient[j] + sum((lambdas[i] * rows[i][j] for i in range(len(rows))), Fraction(0)) == 0
                for j in range(len(point))), where, "stationarity fails")


def linear_program(rows, rhs, dimension, x, metric):
    auxiliary = dimension if metric == "l1" else 1
    total = dimension + auxiliary
    lifted = [tuple(row) + (Fraction(0),) * auxiliary for row in rows]
    targets = list(rhs)
    for index in range(dimension):
        aux_index = dimension + (index if metric == "l1" else 0)
        positive = [Fraction(0)] * total
        negative = [Fraction(0)] * total
        positive[index], positive[aux_index] = Fraction(1), Fraction(-1)
        negative[index], negative[aux_index] = Fraction(-1), Fraction(-1)
        lifted.extend((tuple(positive), tuple(negative)))
        targets.extend((x[index], -x[index]))
    for index in range(auxiliary):
        row = [Fraction(0)] * total
        row[dimension + index] = Fraction(-1)
        lifted.append(tuple(row))
        targets.append(Fraction(0))
    objective = (Fraction(0),) * dimension + (Fraction(1),) * auxiliary
    return lifted, targets, objective


def check_branch(branch, geometry, x, metric, where):
    dimension, rows, rhs = geometry
    keys = ("point", "value", "multipliers")
    if metric != "l2sq":
        keys += ("points", "lp_point")
    fields(branch, keys, where)
    point = vector(branch["point"], where + ".point", dimension, True)
    value = rational(branch["value"], where + ".value", True)
    if metric == "l2sq":
        lambdas = vector(branch["multipliers"], where + ".multipliers", len(rows), True)
        gradient = tuple(2 * (y - raw) for y, raw in zip(point, x))
        check_kkt(point, lambdas, rows, rhs, gradient, where)
        require(value == sum(((y - raw) ** 2 for y, raw in zip(point, x)), Fraction(0)),
                where, "wrong squared Euclidean objective")
        return value, [point]
    lp_rows, lp_rhs, objective = linear_program(rows, rhs, dimension, x, metric)
    lifted = vector(branch["lp_point"], where + ".lp_point", len(objective), True)
    require(lifted[:dimension] == point, where, "LP point does not project to branch point")
    lambdas = vector(branch["multipliers"], where + ".multipliers", len(lp_rows), True)
    check_kkt(lifted, lambdas, lp_rows, lp_rhs, objective, where)
    require(dot(objective, lifted) == value, where, "wrong linear objective")
    metric_value = (sum((abs(y - raw) for y, raw in zip(point, x)), Fraction(0)) if metric == "l1"
                    else max((abs(y - raw) for y, raw in zip(point, x)), default=Fraction(0)))
    require(metric_value == value, where, "LP objective does not equal metric distance")
    all_vertices = vertices(lp_rows, lp_rhs, len(objective))
    require(len(all_vertices) > 0, where, "LP has no feasible vertex")
    optimum = min(dot(objective, vertex) for vertex in all_vertices)
    require(value == optimum, where, "independent LP enumeration refutes claimed optimum")
    projected = sorted({vertex[:dimension] for vertex in all_vertices if dot(objective, vertex) == optimum})
    same(branch["points"], [serialized(p) for p in projected], where + ".points")
    return value, projected


def check_region(source, certificate, where):
    fields(source, ("id", "pieces", "queries"), where + ".source")
    fields(certificate, ("id", "queries"), where)
    same(certificate["id"], source["id"], where + ".id")
    pieces = array(source["pieces"], where + ".pieces")
    require(len(pieces) > 0, where, "empty region union")
    geometry = [piece_constraints(piece, where + ".pieces[" + str(i) + "]") for i, piece in enumerate(pieces)]
    dimension = geometry[0][0]
    require(all(g[0] == dimension for g in geometry), where, "piece dimensions differ")
    queries = named_records(source["queries"], where + ".source.queries")
    require(len(queries) > 0, where, "empty region query list")
    outputs = array(certificate["queries"], where + ".queries")
    require(len(outputs) == len(queries), where, "wrong query count")
    for i, (query, output) in enumerate(zip(queries, outputs)):
        loc = where + ".queries[" + str(i) + "]"
        fields(query, ("id", "x", "metric"), loc + ".source")
        fields(output, ("id", "metric", "x", "legal", "violations", "branches", "value", "points", "unique", "selected"), loc)
        x = vector(query["x"], loc + ".source.x", dimension)
        metric = query["metric"]
        require(type(metric) is str and metric in ("l2sq", "l1", "linf"), loc, "unknown metric")
        for key, expected in (("id", query["id"]), ("metric", metric), ("x", serialized(x))):
            same(output[key], expected, loc + "." + key)
        violations = [[j for j, (row, b) in enumerate(zip(g[1], g[2])) if dot(row, x) > b] for g in geometry]
        same(output["violations"], violations, loc + ".violations")
        same(output["legal"], any(not item for item in violations), loc + ".legal")
        branches = array(output["branches"], loc + ".branches")
        require(len(branches) == len(geometry), loc, "missing or extra geometric branch")
        checked = [check_branch(branch, g, x, metric, loc + ".branches[" + str(j) + "]")
                   for j, (branch, g) in enumerate(zip(branches, geometry))]
        minimum = min(value for value, points in checked)
        points = sorted({point for value, branch_points in checked if value == minimum for point in branch_points})
        same(output["value"], str(minimum), loc + ".value")
        same(output["points"], [serialized(p) for p in points], loc + ".points")
        same(output["unique"], len(points) == 1, loc + ".unique")
        same(output["selected"], serialized(points[0]), loc + ".selected")


def check_discrete(source, certificate, where):
    fields(source, ("id", "states", "edges", "legal", "queries", "metric"), where + ".source")
    fields(certificate, ("id", "queries"), where)
    same(certificate["id"], source["id"], where + ".id")
    states = named_records(source["states"], where + ".states")
    require(len(states) > 0, where, "discrete state list must be nonempty")
    positions = {}
    dimension = None
    for i, state in enumerate(states):
        loc = where + ".states[" + str(i) + "]"
        fields(state, ("id", "coordinates"), loc)
        coordinates = vector(state["coordinates"], loc + ".coordinates", dimension)
        require(len(coordinates) > 0, loc, "discrete coordinate dimension must be positive")
        if dimension is None:
            dimension = len(coordinates)
        positions[state["id"]] = coordinates
    metric = source["metric"]
    require(type(metric) is str and metric in ("graph", "hamming"), where, "unknown discrete metric")
    adjacency = {name: set() for name in positions}
    seen_edges = set()
    for i, edge in enumerate(array(source["edges"], where + ".edges")):
        loc = where + ".edges[" + str(i) + "]"
        array(edge, loc)
        require(len(edge) == 2, loc, "edge must have two endpoints")
        for name in edge:
            text(name, loc, True)
            require(name in positions, loc, "undefined endpoint")
        a, b = edge
        require(a != b, loc, "loops are not allowed")
        unordered = tuple(sorted((a, b)))
        require(unordered not in seen_edges, loc, "duplicate undirected edge")
        seen_edges.add(unordered)
        adjacency[a].add(b)
        adjacency[b].add(a)
    legal = ids(source["legal"], positions, where + ".legal")
    queries = ids(source["queries"], positions, where + ".queries")
    outputs = array(certificate["queries"], where + ".queries")
    require(len(outputs) == len(queries), where, "wrong discrete query count")
    for i, (start, output) in enumerate(zip(queries, outputs)):
        loc = where + ".queries[" + str(i) + "]"
        fields(output, ("id", "legal", "distance", "nearest", "unique", "path"), loc)
        if metric == "hamming":
            distances = {name: sum(a != b for a, b in zip(positions[start], coordinates))
                         for name, coordinates in positions.items()}
        else:
            distances = {start: 0}
            queue = deque([start])
            while queue:
                state = queue.popleft()
                for target in sorted(adjacency[state]):
                    if target not in distances:
                        distances[target] = distances[state] + 1
                        queue.append(target)
        reachable = [name for name in legal if name in distances]
        distance = min((distances[name] for name in reachable), default=None)
        nearest = sorted(name for name in reachable if distances[name] == distance)
        for key, expected in (("id", start), ("legal", start in legal), ("distance", distance),
                              ("nearest", nearest), ("unique", len(nearest) == 1)):
            same(output[key], expected, loc + "." + key)
        if metric == "hamming" or not nearest:
            same(output["path"], None, loc + ".path")
        else:
            path = array(output["path"], loc + ".path")
            require(len(path) == distance + 1, loc, "graph repair path is not shortest")
            require(path[0] == start and path[-1] == nearest[0], loc, "wrong graph repair endpoints")
            for state in path:
                text(state, loc + ".path", True)
                require(state in positions, loc, "undefined path state")
            require(all(b in adjacency[a] for a, b in zip(path, path[1:])), loc, "graph path uses absent edge")


def finite_map(value, native, domain, where):
    mapping = {}
    for i, entry in enumerate(array(value, where)):
        loc = where + "[" + str(i) + "]"
        fields(entry, ("from", "to"), loc)
        start, target = text(entry["from"], loc + ".from", True), text(entry["to"], loc + ".to", True)
        require(start in native and target in domain, loc, "undefined or nonnative protocol id")
        require(start not in mapping, loc, "duplicate protocol input")
        mapping[start] = target
    require(set(mapping) == set(native), where, "protocol is not total on native states")
    return mapping


def check_ledger(source, certificate, rewrites, where):
    fields(source, ("id", "states", "laws", "native", "local", "external"), where + ".source", ("local_rewrite",))
    fields(certificate, ("id", "laws"), where)
    same(certificate["id"], source["id"], where + ".id")
    states = named_records(source["states"], where + ".states")
    values = {}
    dimension = None
    for i, state in enumerate(states):
        loc = where + ".states[" + str(i) + "]"
        fields(state, ("id", "values"), loc)
        point = vector(state["values"], loc + ".values", dimension)
        require(len(point) > 0, loc, "ledger value dimension must be positive")
        if dimension is None:
            dimension = len(point)
        values[state["id"]] = point
    native = ids(source["native"], values, where + ".native", True)
    local = finite_map(source["local"], native, values, where + ".local")
    external = finite_map(source["external"], native, values, where + ".external")
    require(all(local[state] == state for state in native) or "local_rewrite" in source,
            where, "nonidentity local protocol has no rewrite binding")
    if "local_rewrite" in source:
        binding = source["local_rewrite"]
        fields(binding, ("rewrite_id", "words"), where + ".local_rewrite")
        rewrite_id = text(binding["rewrite_id"], where + ".local_rewrite.rewrite_id", True)
        require(rewrite_id in rewrites and rewrites[rewrite_id]["selected"] is not None,
                where, "binding requires an accepted rewrite system")
        system = rewrites[rewrite_id]
        words = binding["words"]
        fields(words, values, where + ".local_rewrite.words")
        for state, state_word in words.items():
            word(state_word, system["alphabet"], where + ".local_rewrite.words." + state)
        require(len(set(words.values())) == len(words), where, "state words are not distinct")
        for state in native:
            require(normalize(words[state], system["rules"], system["selected"]) == words[local[state]],
                    where, "declared local output is not word normal form")
    laws = named_records(source["laws"], where + ".laws")
    outputs = array(certificate["laws"], where + ".laws")
    require(len(outputs) == len(laws), where, "wrong law count")
    native_range, local_range, external_range = set(native), set(local.values()), set(external.values())
    coverage = set()
    for i, (law, output) in enumerate(zip(laws, outputs)):
        loc = where + ".laws[" + str(i) + "]"
        fields(law, ("id", "a", "b"), loc + ".source")
        a = vector(law["a"], loc + ".a", dimension)
        b = rational(law["b"], loc + ".b")
        failures = [sorted(state for state in states_range if dot(a, values[state]) > b)
                    for states_range in (native_range, local_range, external_range)]
        require(failures[0] or not failures[1], loc, "local protocol violates an ambiently satisfied law")
        require(failures[1] or not failures[2], loc, "external protocol violates a locally satisfied law")
        tier = next((label for label, misses in zip(("A", "L", "E"), failures) if not misses), "U")
        if tier != "U":
            coverage.add(law["id"])
        same(output, {"id": law["id"], "tier": tier, "native_failures": failures[0],
                      "local_failures": failures[1], "external_failures": failures[2]}, loc)
    return coverage


def check_pareto(source, certificate, rewrites, ledgers, where):
    fields(source, ("id", "designs"), where + ".source")
    fields(certificate, ("id", "frontier", "dominance"), where)
    same(certificate["id"], source["id"], where + ".id")
    parsed = []
    for i, design in enumerate(named_records(source["designs"], where + ".designs")):
        loc = where + ".designs[" + str(i) + "]"
        fields(design, ("id", "coverage", "cost"), loc, ("ledger_id", "anchors", "rewrite_id"))
        coverage = array(design["coverage"], loc + ".coverage")
        for name in coverage:
            text(name, loc + ".coverage", True)
        require(len(set(coverage)) == len(coverage), loc, "duplicate coverage law")
        cost = vector(design["cost"], loc + ".cost", 4)
        require(all(value >= 0 for value in cost), loc, "objective values must be nonnegative")
        if "ledger_id" in design:
            ledger_id = text(design["ledger_id"], loc + ".ledger_id", True)
            require(ledger_id in ledgers, loc, "undefined ledger binding")
            require(set(coverage) == ledgers[ledger_id], loc, "coverage disagrees with evaluated ledger")
        if "rewrite_id" in design:
            rewrite_id = text(design["rewrite_id"], loc + ".rewrite_id", True)
            require(rewrite_id in rewrites and rewrites[rewrite_id]["selected"] is not None,
                    loc, "rewrite cost binding requires accepted rewrite")
            require(cost[1] == len(rewrites[rewrite_id]["selected"]), loc, "rewrite cost differs from selected rule count")
        if "anchors" in design:
            anchors = array(design["anchors"], loc + ".anchors")
            require(len(anchors) >= 2, loc, "margin requires at least two target anchors")
            parsed_anchors = []
            dimension = None
            for j, anchor in enumerate(anchors):
                point = vector(anchor, loc + ".anchors[" + str(j) + "]", dimension)
                if dimension is None:
                    dimension = len(point)
                    require(dimension > 0, loc, "anchor dimension must be positive")
                parsed_anchors.append(point)
            distances = [max(abs(a - b) for a, b in zip(left, right))
                         for left, right in combinations(parsed_anchors, 2)]
            diameter = max(distances)
            require(diameter > 0, loc, "normalized anchor margin requires positive diameter")
            margin = min(distances) / (2 * diameter)
            require(cost[0] == dimension, loc, "ambient dimension differs from anchor dimension")
            require(cost[3] == margin, loc, "declared margin differs from exact anchor margin")
        parsed.append((design["id"], set(coverage), cost))
    dominance = []
    for name_a, coverage_a, cost_a in parsed:
        for name_b, coverage_b, cost_b in parsed:
            weak = coverage_a >= coverage_b and all(cost_a[j] <= cost_b[j] for j in range(3)) and cost_a[3] >= cost_b[3]
            strict = coverage_a > coverage_b or any(cost_a[j] < cost_b[j] for j in range(3)) or cost_a[3] > cost_b[3]
            if name_a != name_b and weak and strict:
                dominance.append({"better": name_a, "worse": name_b})
    dominance.sort(key=lambda pair: (pair["better"], pair["worse"]))
    dominated = {pair["worse"] for pair in dominance}
    frontier = sorted(name for name, coverage, cost in parsed if name not in dominated)
    same(certificate["dominance"], dominance, where + ".dominance")
    same(certificate["frontier"], frontier, where + ".frontier")


def check(source, certificate):
    sections = ("rewrites", "regions", "discrete", "ledgers", "pareto")
    fields(source, ("schema", "id") + sections, "source")
    fields(certificate, ("schema", "id", "source_sha256") + sections, "certificate")
    same(source["schema"], "q87.enforcement/1", "source.schema")
    same(certificate["schema"], "q87.certificate/1", "certificate.schema")
    text(source["id"], "source.id", True)
    same(certificate["id"], source["id"], "certificate.id")
    canonical = json.dumps(source, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    same(certificate["source_sha256"], hashlib.sha256(canonical).hexdigest(), "certificate.source_sha256")
    for section in sections:
        named_records(source[section], "source." + section)
        array(certificate[section], "certificate." + section)
        require(len(source[section]) == len(certificate[section]), section, "wrong record count")
    rewrites = {}
    for index, (original, witness) in enumerate(zip(source["rewrites"], certificate["rewrites"])):
        rewrites[original["id"]] = check_rewrite(original, witness, "rewrites[" + str(index) + "]")
    for section, procedure in (("regions", check_region), ("discrete", check_discrete)):
        for index, (original, witness) in enumerate(zip(source[section], certificate[section])):
            procedure(original, witness, section + "[" + str(index) + "]")
    ledgers = {}
    for index, (original, witness) in enumerate(zip(source["ledgers"], certificate["ledgers"])):
        ledgers[original["id"]] = check_ledger(original, witness, rewrites, "ledgers[" + str(index) + "]")
    for index, (original, witness) in enumerate(zip(source["pareto"], certificate["pareto"])):
        check_pareto(original, witness, rewrites, ledgers, "pareto[" + str(index) + "]")
    return source["id"]


def load_json(path):
    def unique_keys(pairs):
        record = {}
        for key, value in pairs:
            if key in record:
                raise CheckFailure("JSON record has duplicate key " + repr(key))
            record[key] = value
        return record

    def no_approximate_number(value):
        raise CheckFailure("floating-point and nonfinite JSON numbers are forbidden")

    with open(path, "r", encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=unique_keys,
                         parse_float=no_approximate_number, parse_constant=no_approximate_number)


def main(argv):
    if len(argv) != 3:
        print("usage: python3 -I checker.py SOURCE.json CERTIFICATE.json", file=sys.stderr)
        return 2
    try:
        identifier = check(load_json(argv[1]), load_json(argv[2]))
    except (CheckFailure, OSError, ValueError, TypeError, KeyError, IndexError, RecursionError) as error:
        print("REJECT: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, "id": identifier}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
