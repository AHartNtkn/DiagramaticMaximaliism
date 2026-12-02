"""Exact universal matrix-affine discovery, without coordinate-pool search.

Tables use flat lexicographic addresses and integer source indices.  Field
scalars in reports are canonical [numerator, denominator] pairs over Q and
integers in range(p) over Fp.  See AFFINE-NOTES.md for the universal property
and the deliberately restricted native program grammar.
"""

from collections import deque
from fractions import Fraction


FIELDS = (None, 2, 3, 5, 7)


class _Field:
    def __init__(self, p):
        self.p = p

    def norm(self, value):
        return value % self.p if self.p else value

    def inv(self, value):
        if self.p:
            return pow(value, -1, self.p)
        if value in (1, -1):
            return value
        return 1 / Fraction(value)

    def encoded(self, value):
        if self.p:
            return int(value % self.p)
        value = Fraction(value)
        return [value.numerator, value.denominator]

    def domain(self):
        return {"kind": "Fp", "p": self.p} if self.p else {"kind": "Q"}


def _add_scaled(target, source, scalar, field):
    if not scalar:
        return target
    for j, value in source.items():
        result = field.norm(target.get(j, 0) + scalar * value)
        if result:
            target[j] = result
        else:
            target.pop(j, None)
    return target


def _point(a):
    return {a - 1: 1} if a else {}


class _Span:
    """Incremental row echelon basis using sparse exact rows."""

    def __init__(self, dimension, field):
        self.dimension = dimension
        self.field = field
        self.rows = {}
        self.pivots = []

    def reduce(self, vector):
        result = dict(vector)
        for pivot in self.pivots:
            if pivot in result:
                _add_scaled(result, self.rows[pivot], -result[pivot], self.field)
        return result

    def insert(self, vector):
        result = self.reduce(vector)
        if not result:
            return None
        pivot = min(result)
        inverse = self.field.inv(result[pivot])
        result = {j: self.field.norm(x * inverse) for j, x in result.items()}
        self.rows[pivot] = result
        self.pivots.append(pivot)
        self.pivots.sort()
        return result

    def canonical_rows(self):
        rows = {pivot: dict(row) for pivot, row in self.rows.items()}
        for pivot in reversed(self.pivots):
            for earlier in self.pivots:
                if earlier >= pivot:
                    break
                if pivot in rows[earlier]:
                    _add_scaled(rows[earlier], rows[pivot],
                                -rows[earlier][pivot], self.field)
        return [[rows[pivot].get(j, 0) for j in range(self.dimension)]
                for pivot in self.pivots]


def _linear_apply(columns, vector, field):
    result = {}
    for j, scalar in vector.items():
        _add_scaled(result, columns[j], scalar, field)
    return result


def _encode_rows(rows, field):
    return [[field.encoded(x) for x in row] for row in rows]


def _universal(spec, p):
    field = _Field(p)
    n = len(spec["elements"])
    m = n - 1
    raw = []
    all_columns = []
    for op in spec["operations"]:
        arity = op["arity"]
        table = op["table"]
        if arity not in (0, 1, 2):
            raise ValueError("matrix-affine discovery supports operation arity 0, 1, or 2")
        if len(table) != n ** arity:
            raise ValueError("operation table has the wrong flat length")
        offset = _point(table[0])
        matrices = []
        for i in range(arity):
            stride = n ** (arity - i - 1)
            columns = []
            for a in range(1, n):
                column = _point(table[a * stride])
                _add_scaled(column, offset, -1, field)
                columns.append(column)
            matrices.append(columns)
            all_columns.append(columns)
        raw.append((op, offset, matrices))

    span = _Span(m, field)
    pending = deque()
    for op, offset, matrices in raw:
        if op["arity"] != 2:
            continue
        for address, value in enumerate(op["table"]):
            if len(span.rows) == m:
                break
            a, b = divmod(address, n)
            defect = _point(value)
            _add_scaled(defect, offset, -1, field)
            if a:
                _add_scaled(defect, matrices[0][a - 1], -1, field)
            if b:
                _add_scaled(defect, matrices[1][b - 1], -1, field)
            inserted = span.insert(defect)
            if inserted is not None:
                pending.append(inserted)
    while pending and len(span.rows) < m:
        vector = pending.popleft()
        for columns in all_columns:
            inserted = span.insert(_linear_apply(columns, vector, field))
            if inserted is not None:
                pending.append(inserted)
            if len(span.rows) == m:
                break

    free = [j for j in range(m) if j not in span.rows]
    r = len(free)

    def quotient(vector):
        remainder = span.reduce(vector)
        return [remainder.get(j, 0) for j in free]

    coordinates = [quotient(_point(a)) for a in range(n)]
    groups = {}
    for a, row in enumerate(coordinates):
        groups.setdefault(tuple(row), []).append(a)
    collisions = [block for block in groups.values() if len(block) > 1]
    operations = []
    for op, offset, matrices in raw:
        descended = []
        for columns in matrices:
            reduced_columns = [quotient(columns[j]) for j in free]
            descended.append([[reduced_columns[j][i] for j in range(r)]
                              for i in range(r)])
        operations.append({"symbol": op["symbol"], "arity": op["arity"],
                           "kind": "matrix_affine", "offset": quotient(offset),
                           "matrices": descended})
    record = {
        "domain": field.domain(), "base_index": 0, "dimension": r,
        "kernel_rank": len(span.rows),
        "kernel_basis": _encode_rows(span.canonical_rows(), field),
        "coordinates": _encode_rows(coordinates, field),
        "collisions": collisions, "faithful": not collisions,
    }
    return field, record, coordinates, operations


def _relations(spec):
    n = len(spec["elements"])
    answer = []
    unsupported = []
    for relation in spec["relations"]:
        arity = relation["arity"]
        table = relation["table"]
        if arity not in (1, 2, 3) or len(table) != n ** arity:
            raise ValueError("relation table has invalid arity or flat length")
        if all(value == 0 for value in table):
            kind = "false"
        elif all(value == 1 for value in table):
            kind = "true"
        elif arity == 2 and table == [int(a == b) for a in range(n) for b in range(n)]:
            kind = "equal"
        else:
            unsupported.append(relation["symbol"])
            continue
        answer.append({"symbol": relation["symbol"], "arity": arity, "kind": kind})
    return answer, unsupported


def _native(operations, field):
    for op in operations:
        d = len(op["offset"])
        for matrix in op["matrices"]:
            scalar = matrix[0][0]
            if any(matrix[i][j] != (scalar if i == j else 0)
                   for i in range(d) for j in range(d)):
                return False
        for i in range(d):
            if sum(bool(x) for matrix in op["matrices"] for x in matrix[i]) > 2:
                return False
        if field.p is None:
            scalars = [x for matrix in op["matrices"] for row in matrix for x in row]
            if any(Fraction(x).denominator != 1 or not -2 <= x <= 2 for x in scalars):
                return False
    return True


def _scalar_values(operations, r):
    scalars = []
    for op in operations:
        op_scalars = []
        for matrix in op["matrices"]:
            value = matrix[0][0]
            if any(matrix[i][j] != (value if i == j else 0)
                   for i in range(r) for j in range(r)):
                return None
            op_scalars.append(value)
        scalars.append(op_scalars)
    return scalars


def _scalar_projection(coordinates, operations):
    r = len(coordinates[0])
    if not r:
        return None
    scalars = _scalar_values(operations, r)
    if scalars is None:
        return None
    n = len(coordinates)
    bound = (r - 1) * n * (n - 1) // 2
    for t in range(bound + 1):
        weights = [t ** j for j in range(r)]
        projected = [[sum(a * b for a, b in zip(weights, row))] for row in coordinates]
        if len({row[0] for row in projected}) == n:
            result = []
            for op, values in zip(operations, scalars):
                result.append({"symbol": op["symbol"], "arity": op["arity"],
                               "kind": "matrix_affine",
                               "offset": [sum(a * b for a, b in zip(weights, op["offset"]))],
                               "matrices": [[[value]] for value in values]})
            return weights, projected, result
    raise ArithmeticError("the rational separating-functional root bound was violated")


def _free_finite_projection(coordinates, operations, p):
    n = len(coordinates)
    r = n - 1
    scalars = _scalar_values(operations, r)
    d, capacity = 0, 1
    while capacity < n:
        d += 1
        capacity *= p
    points = []
    for a in range(n):
        digits = []
        for _ in range(d):
            digits.append(a % p)
            a //= p
        points.append(digits)
    projection = [[points[a][j] for a in range(1, n)] for j in range(d)]
    descended = []
    for op, values in zip(operations, scalars):
        offset = [sum(x*y for x, y in zip(row, op["offset"])) % p for row in projection]
        matrices = [[[value if i == j else 0 for j in range(d)] for i in range(d)]
                    for value in values]
        descended.append({"symbol": op["symbol"], "arity": op["arity"],
                          "kind": "matrix_affine", "offset": offset, "matrices": matrices})
    return projection, points, descended


def _term_form(term, variables, dimension, operations, field):
    if not isinstance(term, list) or len(term) < 2:
        raise ValueError("invalid equation term")
    if term[0] == "v":
        if len(term) != 2 or type(term[1]) is not int or not 0 <= term[1] < variables:
            raise ValueError("invalid equation variable")
        return [{1 + term[1] * dimension + i: 1} for i in range(dimension)]
    if term[0] != "op" or term[1] not in operations:
        raise ValueError("unknown equation operation")
    operation = operations[term[1]]
    if len(term) != 2 + operation["arity"]:
        raise ValueError("equation operation arity mismatch")
    children = [_term_form(child, variables, dimension, operations, field) for child in term[2:]]
    result = [{0: x} if x else {} for x in operation["offset"]]
    for matrix, child in zip(operation["matrices"], children):
        for i, row in enumerate(matrix):
            for j, scalar in enumerate(row):
                _add_scaled(result[i], child[j], scalar, field)
    return result


def _laws_hold(spec, dimension, operations, field):
    lookup = {operation["symbol"]: operation for operation in operations}
    for equation in spec["equations"]:
        variables = equation["variables"]
        if type(variables) is not int or variables < 0:
            raise ValueError("equation variables must be a nonnegative integer")
        left = _term_form(equation["left"], variables, dimension, lookup, field)
        right = _term_form(equation["right"], variables, dimension, lookup, field)
        if left != right:
            return False
    return True


def _encoded_operations(operations, field):
    return [{"symbol": op["symbol"], "arity": op["arity"], "kind": "matrix_affine",
             "offset": [field.encoded(x) for x in op["offset"]],
             "matrices": [_encode_rows(matrix, field) for matrix in op["matrices"]]}
            for op in operations]


def discover(spec):
    """Compute universal quotients and native candidates over Q,F2,F3,F5,F7.

    An unsupported grammar/relation is not reported as an impossibility.
    Forced collisions in the least universal quotient are exact obstructions
    to every faithful fixed-matrix-affine realization over that field.
    """
    n = len(spec["elements"])
    if n < 2:
        raise ValueError("matrix-affine discovery requires at least two source elements")
    relation_programs, unsupported_relations = _relations(spec)
    report = {"summary": {"affine_quotients": []},
              "candidates": [], "obstructions": [], "notes": []}
    if unsupported_relations:
        report["notes"].append({"kind": "unsupported_relations", "family": "matrix_affine",
                                "symbols": unsupported_relations})
    for p in FIELDS:
        field, record, coordinates, operations = _universal(spec, p)
        report["summary"]["affine_quotients"].append(record)
        r = record["dimension"]
        if record["collisions"]:
            pair = record["collisions"][0][:2]
            report["obstructions"].append({
                "family": "matrix_affine", "domain": field.domain(),
                "kind": "forced_collision", "pair": pair,
                "universal_dimension": r, "full_collapse": r == 0,
                "proof": {"kind": "least_invariant_kernel",
                          "kernel_basis": record["kernel_basis"]},
            })
            continue
        if unsupported_relations:
            continue
        if _scalar_values(operations, r) is None:
            report["notes"].append({"kind": "unsupported_basis_optimization",
                                    "family": "matrix_affine", "domain": field.domain(),
                                    "universal_dimension": r})
            continue
        projection = [[int(i == j) for j in range(r)] for i in range(r)]
        proof = {"kind": "universal_quotient", "universal_dimension": r}
        if p is None:
            compressed = _scalar_projection(coordinates, operations)
            if compressed is not None and _native(compressed[2], field):
                weights, coordinates, operations = compressed
                projection = [weights]
                proof.update({"kind": "scalar_projection", "minimal_dimension": 1})
        elif record["kernel_rank"] == 0:
            projection, coordinates, operations = _free_finite_projection(coordinates, operations, p)
            proof["kind"] = "free_scalar_projection"
        d = len(coordinates[0])
        if not _native(operations, field):
            report["notes"].append({"kind": "unsupported_native_grammar",
                                    "family": "matrix_affine", "domain": field.domain(),
                                    "universal_dimension": r})
            continue
        if not _laws_hold(spec, d, operations, field):
            report["notes"].append({"kind": "unabsorbed_equation", "family": "matrix_affine",
                                    "domain": field.domain()})
            continue
        if p is not None and p ** (d - 1) < n:
            proof["minimal_dimension"] = d
            proof["minimality_reason"] = "field_cardinality"
        proof["projection"] = _encode_rows(projection, field)
        report["candidates"].append({
            "family": "matrix_affine", "domain": field.domain(), "dimension": d,
            "coordinates": _encode_rows(coordinates, field),
            "operations": _encoded_operations(operations, field),
            "relations": relation_programs,
            "absorbed": list(range(len(spec["equations"]))), "proof": proof,
        })
    return report
