"""Independent exact verifier for affine.py reports.

This module does not import discovery.  It reconstructs the least invariant
kernel using homogeneous formal point differences and unary slice maps,
then checks emitted programs, every source tuple, and full ambient laws.
"""

from collections import deque
from fractions import Fraction
from itertools import product
from math import gcd


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _domain(domain):
    if domain == {"kind": "Q"}:
        return None
    _require(isinstance(domain, dict) and set(domain) == {"kind", "p"}
             and domain["kind"] == "Fp" and type(domain["p"]) is int
             and domain["p"] in (2, 3, 5, 7), "unsupported affine field")
    return domain["p"]


def _scalar(value, p):
    if p:
        _require(type(value) is int and 0 <= value < p, "noncanonical finite-field scalar")
        return value
    _require(isinstance(value, list) and len(value) == 2
             and all(type(x) is int for x in value), "rational scalar must be an integer pair")
    numerator, denominator = value
    _require(denominator > 0 and gcd(numerator, denominator) == 1,
             "noncanonical rational scalar")
    return Fraction(numerator, denominator)


def _rows(value, count, width, p):
    _require(isinstance(value, list) and len(value) == count, "matrix row count mismatch")
    answer = []
    for row in value:
        _require(isinstance(row, list) and len(row) == width, "matrix column count mismatch")
        answer.append([_scalar(x, p) for x in row])
    return answer


def _source(spec):
    _require(spec.get("schema") == "q105.spec/1", "unsupported source schema")
    n = len(spec["elements"])
    _require(n >= 2, "at least two source elements are required")
    for key, arities in (("operations", (0, 1, 2)), ("relations", (1, 2, 3))):
        symbols = set()
        for item in spec[key]:
            _require(item["symbol"] not in symbols, "duplicate source symbol")
            symbols.add(item["symbol"])
            arity = item["arity"]
            _require(type(arity) is int and arity in arities, "unsupported source arity")
            _require(isinstance(item["table"], list) and len(item["table"]) == n ** arity,
                     "source table has the wrong flat length")
            limit = n if key == "operations" else 2
            _require(all(type(x) is int and 0 <= x < limit for x in item["table"]),
                     "source table entry out of range")
    return n


def _envelope(spec, p):
    """Rebuild W in the mass-zero subspace of K^A, independently."""
    n = len(spec["elements"])

    def norm(value):
        return value % p if p else value

    def combine(left, right, coefficient):
        if coefficient:
            for a, value in right.items():
                updated = norm(left.get(a, 0) + coefficient * value)
                if updated:
                    left[a] = updated
                else:
                    left.pop(a, None)
        return left

    basis = {}
    pivots = []

    def remainder(vector):
        result = dict(vector)
        for a in pivots:
            if a in result:
                combine(result, basis[a], -result[a])
        return result

    def accept(vector):
        reduced = remainder(vector)
        if not reduced:
            return None
        possible = [a for a in reduced if a != 0]
        _require(bool(possible), "a homogeneous kernel row has nonzero total mass")
        pivot = min(possible)
        x = reduced[pivot]
        inverse = pow(x, -1, p) if p else Fraction(1, 1) / x
        reduced = {a: norm(value * inverse) for a, value in reduced.items()}
        basis[pivot] = reduced
        pivots.append(pivot)
        pivots.sort()
        return reduced

    slice_maps = []
    binary_tables = []
    for op in spec["operations"]:
        table = op["table"]
        if op["arity"] == 1:
            slice_maps.append(list(table))
        elif op["arity"] == 2:
            slice_maps.append([table[a * n] for a in range(n)])
            slice_maps.append(table[:n])
            binary_tables.append(table)
    pending = deque()
    for table in binary_tables:
        for a in range(n):
            for b in range(n):
                if len(basis) == n - 1:
                    break
                vector = {}
                for index, coefficient in ((table[a*n+b], 1), (table[a*n], -1),
                                           (table[b], -1), (table[0], 1)):
                    combine(vector, {index: 1}, coefficient)
                accepted = accept(vector)
                if accepted is not None:
                    pending.append(accepted)
    while pending and len(basis) < n - 1:
        vector = pending.popleft()
        for mapping in slice_maps:
            transported = {}
            for a, value in vector.items():
                combine(transported, {mapping[a]: 1}, value)
            accepted = accept(transported)
            if accepted is not None:
                pending.append(accepted)
            if len(basis) == n - 1:
                break
    canonical = {a: dict(row) for a, row in basis.items()}
    for a in reversed(pivots):
        for b in pivots:
            if b >= a:
                break
            if a in canonical[b]:
                combine(canonical[b], canonical[a], -canonical[b][a])
    kernel = [[canonical[a].get(j, 0) for j in range(1, n)] for a in pivots]
    free = [a for a in range(1, n) if a not in basis]
    coordinates = []
    for a in range(n):
        difference = {} if a == 0 else {a: 1, 0: norm(-1)}
        reduced = remainder(difference)
        coordinates.append([reduced.get(j, 0) for j in free])
    classes = {}
    for a, vector in enumerate(coordinates):
        classes.setdefault(tuple(vector), []).append(a)
    collisions = [block for block in classes.values() if len(block) > 1]
    return {"dimension": len(free), "kernel": kernel, "coordinates": coordinates,
            "collisions": collisions, "free_source_indices": free}


def _rank(rows, p):
    work = [list(row) for row in rows]
    if not work:
        return 0
    rank = 0
    for column in range(len(work[0])):
        pivot = next((j for j in range(rank, len(work)) if work[j][column]), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        value = work[rank][column]
        inverse = pow(value, -1, p) if p else Fraction(1, 1) / value
        work[rank] = [(x * inverse) % p if p else x * inverse for x in work[rank]]
        for j in range(rank + 1, len(work)):
            coefficient = work[j][column]
            if coefficient:
                work[j] = [(x - coefficient*y) % p if p else x - coefficient*y
                           for x, y in zip(work[j], work[rank])]
        rank += 1
        if rank == len(work):
            break
    return rank


def _programs(spec, candidate, p, d):
    supplied = candidate["operations"]
    _require(isinstance(supplied, list) and len(supplied) == len(spec["operations"]),
             "missing native operation")
    source = {op["symbol"]: op for op in spec["operations"]}
    parsed = {}
    for op in supplied:
        symbol = op["symbol"]
        _require(symbol in source and symbol not in parsed, "unknown or duplicate native operation")
        arity = source[symbol]["arity"]
        _require(op["kind"] == "matrix_affine" and op["arity"] == arity,
                 "native operation kind or arity mismatch")
        offset = _rows([op["offset"]], 1, d, p)[0]
        _require(isinstance(op["matrices"], list) and len(op["matrices"]) == arity,
                 "native operation coefficient count mismatch")
        matrices = [_rows(matrix, d, d, p) for matrix in op["matrices"]]
        for matrix in matrices:
            scalar = matrix[0][0]
            _require(all(matrix[i][j] == (scalar if i == j else 0)
                         for i in range(d) for j in range(d)),
                     "positive affine grammar requires scalar coefficient matrices")
        terms = []
        for row in range(d):
            nonzero = [(argument, j, matrix[row][j])
                       for argument, matrix in enumerate(matrices)
                       for j in range(d) if matrix[row][j]]
            _require(len(nonzero) <= 2, "native row exceeds two nonzero coefficients")
            terms.append(nonzero)
        if p is None:
            scalars = [x for matrix in matrices for row in matrix for x in row]
            _require(all(x.denominator == 1 and -2 <= x <= 2 for x in scalars),
                     "rational native scalar is outside the declared integer grammar")
        parsed[symbol] = {"arity": arity, "offset": offset,
                          "matrices": matrices, "row_terms": terms}
    return parsed


def _native_value(program, arguments, p):
    result = []
    for offset, terms in zip(program["offset"], program["row_terms"]):
        value = offset + sum(coefficient * arguments[a][j] for a, j, coefficient in terms)
        result.append(value % p if p else value)
    return result


def _ambient_term(term, variables, d, programs, p):
    _require(isinstance(term, list) and len(term) >= 2, "invalid equation term")
    if term[0] == "v":
        _require(len(term) == 2 and type(term[1]) is int and 0 <= term[1] < variables,
                 "invalid equation variable")
        return [{(term[1], row): 1} for row in range(d)]
    _require(term[0] == "op" and term[1] in programs, "unknown equation operation")
    program = programs[term[1]]
    _require(len(term) == program["arity"] + 2, "equation operation arity mismatch")
    children = [_ambient_term(child, variables, d, programs, p) for child in term[2:]]
    answer = []
    for offset, terms in zip(program["offset"], program["row_terms"]):
        row = {None: offset} if offset else {}
        for argument, coordinate, coefficient in terms:
            for key, value in children[argument][coordinate].items():
                updated = row.get(key, 0) + coefficient * value
                if p:
                    updated %= p
                if updated:
                    row[key] = updated
                else:
                    row.pop(key, None)
        answer.append(row)
    return answer


def _scalar_coefficients(spec, envelope, p):
    r = envelope["dimension"]
    points = envelope["coordinates"]
    n = len(points)
    free = envelope["free_source_indices"]
    for op in spec["operations"]:
        origin = points[op["table"][0]]
        for argument in range(op["arity"]):
            stride = n ** (op["arity"] - argument - 1)
            columns = []
            for source_index in free:
                column = [x-y for x, y in zip(points[op["table"][source_index * stride]], origin)]
                columns.append([x % p for x in column] if p else column)
            scalar = columns[0][0]
            if any(columns[j][i] != (scalar if i == j else 0)
                   for j in range(r) for i in range(r)):
                return False
    return True


def _candidate(spec, candidate, envelope, p):
    n = len(spec["elements"])
    d = candidate["dimension"]
    _require(type(d) is int and 0 < d < n, "affine candidate is not strictly compressed")
    _require(not envelope["collisions"], "a universal collision prevents faithful affine realization")
    coordinates = _rows(candidate["coordinates"], n, d, p)
    _require(len({tuple(row) for row in coordinates}) == n, "candidate is not faithful")
    proof = candidate["proof"]
    r = envelope["dimension"]
    _require(_scalar_coefficients(spec, envelope, p),
             "positive synthesis requires scalar universal coefficient matrices")
    _require(proof["universal_dimension"] == r, "wrong universal dimension in candidate proof")
    projection = _rows(proof["projection"], d, r, p)
    _require(_rank(projection, p) == d, "candidate projection is not onto its declared ambient space")
    projected = []
    for point in envelope["coordinates"]:
        image = [sum(a*b for a, b in zip(row, point)) for row in projection]
        projected.append([x % p for x in image] if p else image)
    _require(projected == coordinates, "candidate coordinates do not match its affine quotient proof")
    if proof["kind"] == "universal_quotient":
        _require(d == r and projection == [[int(i == j) for j in range(r)] for i in range(r)],
                 "universal quotient proof must use its canonical coordinates")
    elif proof["kind"] == "scalar_projection":
        _require(p is None and d == 1 and _scalar_coefficients(spec, envelope, p),
                 "scalar projection claim has nonscalar descended coefficients")
    elif proof["kind"] == "free_scalar_projection":
        _require(p is not None and r == n - 1 and not envelope["kernel"],
                 "free scalar projection requires the free finite-field quotient")
    else:
        raise ValueError("unknown affine candidate proof")
    if "minimal_dimension" in proof:
        _require(proof["minimal_dimension"] == d, "minimal dimension claim differs from candidate")
        _require((p is None and d == 1) or (p is not None and p ** (d-1) < n),
                 "unsupported minimum-dimension claim")
    programs = _programs(spec, candidate, p, d)
    for source_op in spec["operations"]:
        program = programs[source_op["symbol"]]
        for address, arguments in enumerate(product(range(n), repeat=source_op["arity"])):
            actual = _native_value(program, [coordinates[a] for a in arguments], p)
            _require(actual == coordinates[source_op["table"][address]],
                     "native operation does not preserve a source tuple")
    supplied_relations = candidate["relations"]
    _require(len(supplied_relations) == len(spec["relations"]), "missing native relation")
    source_relations = {relation["symbol"]: relation for relation in spec["relations"]}
    seen = set()
    for relation in supplied_relations:
        symbol = relation["symbol"]
        _require(symbol in source_relations and symbol not in seen, "unknown or duplicate native relation")
        seen.add(symbol)
        source_relation = source_relations[symbol]
        arity = source_relation["arity"]
        _require(relation["arity"] == arity and relation["kind"] in ("true", "false", "equal"),
                 "unsupported native relation")
        _require(relation["kind"] != "equal" or arity == 2, "equality relation must be binary")
        for address, arguments in enumerate(product(range(n), repeat=arity)):
            if relation["kind"] == "equal":
                value = int(coordinates[arguments[0]] == coordinates[arguments[1]])
            else:
                value = int(relation["kind"] == "true")
            _require(value == source_relation["table"][address], "native relation differs on a source tuple")
    _require(candidate["absorbed"] == list(range(len(spec["equations"]))),
             "candidate must account for every requested equation")
    for equation in spec["equations"]:
        variables = equation["variables"]
        _require(type(variables) is int and variables >= 0, "invalid variable count")
        left = _ambient_term(equation["left"], variables, d, programs, p)
        right = _ambient_term(equation["right"], variables, d, programs, p)
        _require(left == right, "equation fails on the full affine ambient domain")


def verify(spec, report):
    """Return True, or raise ValueError for an invalid mathematical claim."""
    n = _source(spec)
    records = report["summary"]["affine_quotients"]
    _require(isinstance(records, list) and len(records) == 5, "five affine universal summaries are required")
    envelopes = {}
    for record in records:
        p = _domain(record["domain"])
        _require(p not in envelopes, "duplicate affine universal summary")
        exact = _envelope(spec, p)
        envelopes[p] = exact
        r = exact["dimension"]
        _require(record["base_index"] == 0 and record["dimension"] == r
                 and record["kernel_rank"] == n - 1 - r, "incorrect affine quotient dimension")
        kernel = _rows(record["kernel_basis"], n - 1 - r, n - 1, p)
        _require(kernel == exact["kernel"], "submitted kernel is not the least invariant defect span")
        _require(_rows(record["coordinates"], n, r, p) == exact["coordinates"],
                 "incorrect canonical quotient coordinates")
        _require(record["collisions"] == exact["collisions"], "incorrect affine collision classes")
        _require(type(record["faithful"]) is bool and record["faithful"] == (not exact["collisions"]),
                 "incorrect affine faithfulness claim")
    for obstruction in report["obstructions"]:
        _require(obstruction.get("family") == "matrix_affine", "unsupported affine obstruction family")
        p = _domain(obstruction["domain"])
        exact = envelopes[p]
        _require(obstruction["kind"] == "forced_collision", "unknown affine obstruction")
        pair = obstruction["pair"]
        _require(isinstance(pair, list) and len(pair) == 2
                 and all(type(a) is int and 0 <= a < n for a in pair) and pair[0] != pair[1],
                 "invalid affine collision pair")
        _require(exact["coordinates"][pair[0]] == exact["coordinates"][pair[1]],
                 "claimed forced collision is absent from the universal quotient")
        r = exact["dimension"]
        _require(obstruction["universal_dimension"] == r
                 and type(obstruction["full_collapse"]) is bool
                 and obstruction["full_collapse"] == (r == 0), "incorrect full-collapse claim")
        proof = obstruction["proof"]
        _require(proof["kind"] == "least_invariant_kernel"
                 and _rows(proof["kernel_basis"], n - 1 - r, n - 1, p) == exact["kernel"],
                 "incorrect affine obstruction kernel proof")
    for candidate in report["candidates"]:
        _require(candidate.get("family") == "matrix_affine", "unsupported affine candidate family")
        p = _domain(candidate["domain"])
        _candidate(spec, candidate, envelopes[p], p)
    return True
