"""Finite, structural native-carrier catalogue with exact arithmetic.

The catalogue is specified independently of successful output:

* Each ordered distributive-lattice reduct supplies its Birkhoff embedding,
  its Boolean embedding when complemented, and scalar ranks when totally
  ordered. All operations must match the stated min/max grammar.
* Each declared field supplies the universal matrix-affine quotient when
  injective. Q additionally supplies every injective rank assignment
  0,...,n-1 up to scalar_limit whose operations are affine.
* Each group reduct supplies every multiset of coset actions with the
  declared orbit and degree bounds whose combined kernel is trivial.
  Permutation and rational orthogonal interpretations are both retained.
* Each full prime-plane ternary relation supplies its prime-field frame
  coordinatization if every operation has a projective native expression.

Only harmless port/basis choices are normalized: the coupling grammar must
test intertwiners. No candidate is removed for being locally dominated.
The affine universality theorem decides existence of arbitrary dimensional
matrix-affine realizations; it does not assert that all injective quotients
of the universal affine realization occur in this finite catalogue.
"""

from collections import deque
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import isqrt


FAMILIES = ("boolean", "birkhoff", "chain", "affine", "permutation", "orthogonal", "projective")
DEFAULT_POLICY = {"families": list(FAMILIES), "fields": ["Q", 2, 3, 5, 7],
                  "scalar_limit": 4, "max_perm_degree": 6, "max_group_orbits": 2}


def _prime(p):
    return type(p) is int and p >= 2 and all(p % d for d in range(2, isqrt(p)+1))


def _validate(spec, policy):
    n = spec.get("n")
    if type(n) is not int or n < 1:
        raise ValueError("local carrier cardinality must be a positive integer")
    symbols = set()
    for key, allowed in (("operations", (0, 1, 2)), ("relations", (1, 2, 3))):
        for item in spec.get(key, []):
            if not isinstance(item.get("symbol"), str) or item["symbol"] in symbols:
                raise ValueError("local signature symbols must be distinct strings")
            symbols.add(item["symbol"])
            arity = item.get("arity")
            if type(arity) is not int or arity not in allowed:
                raise ValueError("unsupported local signature arity")
            table = item.get("table")
            if not isinstance(table, list) or len(table) != n**arity:
                raise ValueError("local table has the wrong flat length")
            if key == "operations":
                if any(type(x) is not int or not 0 <= x < n for x in table):
                    raise ValueError("local operation table entries must index the carrier")
            elif any(x not in (0, 1, False, True) or not isinstance(x, (int, bool)) for x in table):
                raise ValueError("local relation table entries must be Boolean")
    if any(family not in FAMILIES for family in policy["families"]):
        raise ValueError("unknown native carrier family")
    if any(field != "Q" and not _prime(field) for field in policy["fields"]):
        raise ValueError("native fields must be Q or integer primes")
    for name in ("scalar_limit", "max_perm_degree", "max_group_orbits"):
        if type(policy[name]) is not int or policy[name] < 0:
            raise ValueError("native enumeration bounds must be nonnegative integers")


def _generic_relations(spec, le=None, projective=None):
    n = spec["n"]
    result = []
    for relation in spec.get("relations", []):
        arity, table = relation["arity"], relation["table"]
        desc = {"symbol": relation["symbol"], "arity": arity}
        args = list(product(range(n), repeat=arity))
        if not any(table):
            desc["kind"] = "false"
        elif all(table):
            desc["kind"] = "true"
        else:
            for i in range(arity):
                for j in range(i+1, arity):
                    if table == [int(a[i] == a[j]) for a in args]:
                        desc.update(kind="equality", arguments=[i, j])
                        break
                if "kind" in desc:
                    break
            if "kind" not in desc and table == [int(len(set(a)) == 1) for a in args]:
                desc["kind"] = "all_equal"
            if "kind" not in desc and arity == 2 and le is not None:
                if table == [int(le[a][b]) for a, b in args]:
                    desc["kind"] = "le"
                elif table == [int(le[b][a]) for a, b in args]:
                    desc["kind"] = "ge"
            if "kind" not in desc and arity == 3 and projective is not None:
                coords, p = projective
                if table == [int(_det(*(coords[a] for a in row)) % p == 0) for row in args]:
                    desc["kind"] = "projective_collinear"
        if "kind" in desc:
            result.append(desc)
    return result


def _semilattice(table, n):
    if any(table[a*n+a] != a for a in range(n)):
        return False
    if any(table[a*n+b] != table[b*n+a] for a in range(n) for b in range(a)):
        return False
    return all(table[table[a*n+b]*n+c] == table[a*n+table[b*n+c]]
               for a, b, c in product(range(n), repeat=3))


def _lattice_operations(spec, meet, join, coordinates, binary):
    n = spec["n"]
    result = []
    for op in spec.get("operations", []):
        arity, table = op["arity"], op["table"]
        desc = {"symbol": op["symbol"], "arity": arity}
        if arity == 2 and table == meet:
            desc["kind"] = "min"
        elif arity == 2 and table == join:
            desc["kind"] = "max"
        elif arity == 1 and binary and all(coordinates[table[a]] == [1-x for x in coordinates[a]] for a in range(n)):
            desc["kind"] = "complement"
        elif len(set(table)) == 1:
            desc.update(kind="constant", value=coordinates[table[0]])
        else:
            for i in range(arity):
                if table == [row[i] for row in product(range(n), repeat=arity)]:
                    desc.update(kind="projection", argument=i)
                    break
            else:
                return None
        result.append(desc)
    return result


def _lattices(spec, policy):
    enabled = set(policy["families"])
    n = spec["n"]
    eligible = [op for op in spec.get("operations", []) if op["arity"] == 2 and _semilattice(op["table"], n)]
    candidates = []
    for meet, join in product(eligible, repeat=2):
        m, j = meet["table"], join["table"]
        if not all(m[a*n+j[a*n+b]] == a and j[a*n+m[a*n+b]] == a for a, b in product(range(n), repeat=2)):
            continue
        if not all(m[a*n+j[b*n+c]] == j[m[a*n+b]*n+m[a*n+c]] for a, b, c in product(range(n), repeat=3)):
            continue
        le = [[m[a*n+b] == a for b in range(n)] for a in range(n)]
        bottom = next(a for a in range(n) if all(le[a]))
        irreducibles = []
        for a in range(n):
            if a == bottom:
                continue
            strict_lowers = [b for b in range(n) if b != a and le[b][a]]
            maximal = [b for b in strict_lowers if not any(b != c and le[b][c] for c in strict_lowers)]
            if len(maximal) == 1:
                irreducibles.append(a)
        coords = [[int(le[join_irreducible][a]) for join_irreducible in irreducibles] for a in range(n)]
        common = {"meet_symbol": meet["symbol"], "join_symbol": join["symbol"],
                  "join_irreducibles": irreducibles}
        native = _lattice_operations(spec, m, j, coords, True)
        if native is not None:
            for family in ("boolean", "birkhoff"):
                if family in enabled and (family != "boolean" or n == 2**len(irreducibles)):
                    candidates.append({"family": family, "dimension": len(irreducibles),
                                       "domain": {"kind": "chain_product", "lengths": [2]*len(irreducibles)},
                                       "coordinates": coords, "operations": native,
                                       "relations": _generic_relations(spec, le=le),
                                       "proof": dict(common, kind="birkhoff")})
        total = all(le[a][b] or le[b][a] for a, b in product(range(n), repeat=2))
        if "chain" in enabled and total:
            scalar_coords = [[sum(le[b][a] for b in range(n))-1] for a in range(n)]
            native = _lattice_operations(spec, m, j, scalar_coords, n == 2)
            if native is not None:
                candidates.append({"family": "chain", "dimension": 1,
                                   "domain": {"kind": "chain_product", "lengths": [n]},
                                   "coordinates": scalar_coords, "operations": native,
                                   "relations": _generic_relations(spec, le=le),
                                   "proof": dict(common, kind="chain_rank")})
    return candidates


class _Field:
    def __init__(self, p):
        self.p = p

    def norm(self, x):
        return x % self.p if self.p else x

    def inv(self, x):
        return pow(x, -1, self.p) if self.p else Fraction(1, 1)/x

    def encode(self, x):
        if self.p:
            return int(x % self.p)
        x = Fraction(x)
        return [x.numerator, x.denominator]

    def rows(self, rows):
        return [[self.encode(x) for x in row] for row in rows]

    def domain(self):
        return {"kind": "Fp", "p": self.p} if self.p else {"kind": "Q"}


def _scaled_add(target, source, scalar, field):
    if scalar:
        for j, x in source.items():
            value = field.norm(target.get(j, 0)+scalar*x)
            if value:
                target[j] = value
            else:
                target.pop(j, None)


def _point(a):
    return {a-1: 1} if a else {}


class _Span:
    def __init__(self, dimension, field):
        self.dimension, self.field = dimension, field
        self.rows = {}
        self.pivots = []

    def reduce(self, vector):
        result = dict(vector)
        for pivot in self.pivots:
            if pivot in result:
                _scaled_add(result, self.rows[pivot], -result[pivot], self.field)
        return result

    def insert(self, vector):
        result = self.reduce(vector)
        if not result:
            return None
        pivot = min(result)
        inverse = self.field.inv(result[pivot])
        result = {j: self.field.norm(x*inverse) for j, x in result.items()}
        self.rows[pivot] = result
        self.pivots.append(pivot)
        self.pivots.sort()
        return result

    def rref(self):
        rows = {pivot: dict(row) for pivot, row in self.rows.items()}
        for pivot in reversed(self.pivots):
            for earlier in self.pivots:
                if earlier >= pivot:
                    break
                if pivot in rows[earlier]:
                    _scaled_add(rows[earlier], rows[pivot], -rows[earlier][pivot], self.field)
        return [[rows[pivot].get(j, 0) for j in range(self.dimension)] for pivot in self.pivots]


def _apply_columns(columns, vector, field):
    result = {}
    for j, value in vector.items():
        _scaled_add(result, columns[j], value, field)
    return result


def _universal_affine(spec, field):
    n = spec["n"]
    m = n-1
    raw, all_matrices = [], []
    for op in spec.get("operations", []):
        offset = _point(op["table"][0])
        matrices = []
        for i in range(op["arity"]):
            stride = n**(op["arity"]-i-1)
            columns = []
            for a in range(1, n):
                column = _point(op["table"][a*stride])
                _scaled_add(column, offset, -1, field)
                columns.append(column)
            matrices.append(columns)
            all_matrices.append(columns)
        raw.append((op, offset, matrices))
    kernel = _Span(m, field)
    queue = deque()
    for op, offset, matrices in raw:
        if op["arity"] != 2:
            continue
        for address, target in enumerate(op["table"]):
            if len(kernel.rows) == m:
                break
            a, b = divmod(address, n)
            defect = _point(target)
            _scaled_add(defect, offset, -1, field)
            if a:
                _scaled_add(defect, matrices[0][a-1], -1, field)
            if b:
                _scaled_add(defect, matrices[1][b-1], -1, field)
            inserted = kernel.insert(defect)
            if inserted is not None:
                queue.append(inserted)
    while queue and len(kernel.rows) < m:
        vector = queue.popleft()
        for matrix in all_matrices:
            inserted = kernel.insert(_apply_columns(matrix, vector, field))
            if inserted is not None:
                queue.append(inserted)
            if len(kernel.rows) == m:
                break
    free = [j for j in range(m) if j not in kernel.rows]
    d = len(free)

    def quotient(vector):
        rest = kernel.reduce(vector)
        return [rest.get(j, 0) for j in free]

    coordinates = [quotient(_point(a)) for a in range(n)]
    proof = {"kind": "universal_affine", "base_index": 0,
             "kernel_basis": field.rows(kernel.rref()), "free_columns": free}
    pairs = [(a, b) for a in range(n) for b in range(a+1, n) if coordinates[a] == coordinates[b]]
    if pairs:
        obstruction = {"family": "affine", "kind": "universal_affine_collision", "domain": field.domain(),
                       "proof": dict(proof, collision=list(pairs[0]))}
        return None, obstruction
    native = []
    for op, offset, matrices in raw:
        descended = []
        for columns in matrices:
            reduced = [quotient(columns[j]) for j in free]
            descended.append(field.rows([[reduced[j][i] for j in range(d)] for i in range(d)]))
        native.append({"symbol": op["symbol"], "arity": op["arity"], "kind": "matrix_affine",
                       "offset": [field.encode(x) for x in quotient(offset)], "matrices": descended})
    return {"family": "affine", "dimension": d, "domain": field.domain(),
            "coordinates": field.rows(coordinates), "operations": native,
            "relations": _generic_relations(spec), "proof": proof}, None


def _scalar_affine(spec):
    n = spec["n"]
    for assignment in permutations(range(n)):
        zero = assignment.index(0)
        one = assignment.index(1)
        native = []
        for op in spec.get("operations", []):
            arity, table = op["arity"], op["table"]
            zero_address = sum(zero*n**(arity-i-1) for i in range(arity))
            offset = assignment[table[zero_address]]
            slopes = [assignment[table[zero_address+(one-zero)*n**(arity-i-1)]]-offset for i in range(arity)]
            if any(assignment[target] != offset+sum(slopes[i]*assignment[a] for i, a in enumerate(args))
                   for args, target in zip(product(range(n), repeat=arity), table)):
                break
            native.append({"symbol": op["symbol"], "arity": arity, "kind": "matrix_affine",
                           "offset": [[offset, 1]], "matrices": [[[[slope, 1]]] for slope in slopes]})
        else:
            yield {"family": "affine", "dimension": 1, "domain": {"kind": "Q"},
                   "coordinates": [[[value, 1]] for value in assignment], "operations": native,
                   "relations": _generic_relations(spec),
                   "proof": {"kind": "scalar_rank", "assignment": list(assignment)}}


def _group(table, n):
    rows = [table[a*n:(a+1)*n] for a in range(n)]
    identities = [e for e in range(n) if rows[e] == list(range(n)) and all(rows[a][e] == a for a in range(n))]
    if not identities:
        return None
    e = identities[0]
    inverse = []
    for a in range(n):
        choices = [b for b in range(n) if rows[a][b] == e == rows[b][a]]
        if len(choices) != 1:
            return None
        inverse.append(choices[0])
    if not all(rows[rows[a][b]][c] == rows[a][rows[b][c]] for a, b, c in product(range(n), repeat=3)):
        return None
    return rows, e, inverse


def _group_roles(spec, rows, e, inverse):
    n = spec["n"]
    multiply = [x for row in rows for x in row]
    reverse = [rows[b][a] for a in range(n) for b in range(n)]
    roles = []
    for op in spec.get("operations", []):
        arity, table = op["arity"], op["table"]
        desc = {"symbol": op["symbol"], "arity": arity}
        if len(set(table)) == 1:
            desc.update(kind="group_identity" if table[0] == e else "constant", element=table[0])
        elif arity == 1 and table == inverse:
            desc["kind"] = "group_inverse"
        elif arity == 2 and table == multiply:
            desc["kind"] = "group_multiply"
        elif arity == 2 and table == reverse:
            desc.update(kind="group_multiply", reverse=True)
        else:
            for i in range(arity):
                if table == [row[i] for row in product(range(n), repeat=arity)]:
                    desc.update(kind="projection", argument=i)
                    break
            else:
                return None
        roles.append(desc)
    return roles


def _all_subgroups(rows, e, inverse):
    """Close each known subgroup after adding every possible generator."""
    n = len(rows)

    def generated(generators):
        moves = set(generators) | {inverse[a] for a in generators}
        seen, queue = {e}, [e]
        for a in queue:
            for b in moves:
                value = rows[a][b]
                if value not in seen:
                    seen.add(value)
                    queue.append(value)
        return frozenset(seen)

    first = frozenset((e,))
    subgroups, queue = {first}, [first]
    for subgroup in queue:
        for a in range(n):
            if a not in subgroup:
                extension = generated(subgroup | {a})
                if extension not in subgroups:
                    subgroups.add(extension)
                    queue.append(extension)
    return sorted(subgroups, key=lambda h: (len(h), tuple(sorted(h))))


def _coset_action(rows, e, subgroup):
    n = len(rows)
    membership = [-1]*n
    representatives, cosets = [], []
    for a in range(n):
        if membership[a] != -1:
            continue
        coset = sorted(rows[a][h] for h in subgroup)
        for value in coset:
            membership[value] = len(representatives)
        representatives.append(a)
        cosets.append(coset)
    action = [[membership[rows[g][r]] for r in representatives] for g in range(n)]
    identity = list(range(len(representatives)))
    kernel = frozenset(g for g in range(n) if action[g] == identity)
    return {"subgroup": sorted(subgroup), "degree": len(representatives), "cosets": cosets,
            "action": action, "kernel": kernel}


def _native_group(roles, coordinates):
    native = []
    for role in roles:
        desc = {key: value for key, value in role.items() if key != "element"}
        if desc["kind"] == "constant":
            desc["value"] = coordinates[role["element"]]
        native.append(desc)
    return native


def _orthogonal_coordinates(selected, n):
    coords = [[] for _ in range(n)]
    blocks = []
    for action in selected:
        degree = action["degree"]
        r = degree-1
        if not r:
            continue
        blocks.append({"size": r, "gram": [[[1+int(i == j), 1] for j in range(r)] for i in range(r)]})
        for g in range(n):
            permutation = action["action"][g]
            coords[g].extend([[int(i == permutation[j])-int(i == permutation[-1]), 1]
                              for i in range(r) for j in range(r)])
    return coords, blocks


def _groups(spec, policy):
    enabled, n = set(policy["families"]), spec["n"]
    candidates = []
    for operation in spec.get("operations", []):
        if operation["arity"] != 2:
            continue
        recognized = _group(operation["table"], n)
        if recognized is None:
            continue
        rows, e, inverse = recognized
        roles = _group_roles(spec, rows, e, inverse)
        if roles is None:
            continue
        subgroups = _all_subgroups(rows, e, inverse)
        actions = [_coset_action(rows, e, h) for h in subgroups]
        for count in range(policy["max_group_orbits"]+1):
            for indices in combinations_with_replacement(range(len(actions)), count):
                selected = [actions[i] for i in indices]
                degree = sum(action["degree"] for action in selected)
                if degree > policy["max_perm_degree"]:
                    continue
                kernel = set(range(n))
                for action in selected:
                    kernel.intersection_update(action["kernel"])
                if kernel != {e}:
                    continue
                coordinates = [[] for _ in range(n)]
                offset = 0
                for action in selected:
                    for g in range(n):
                        coordinates[g].extend(offset+x for x in action["action"][g])
                    offset += action["degree"]
                proof = {"kind": "coset_action", "group_operation": operation["symbol"],
                         "identity": e, "inverses": inverse,
                         "subgroups": [action["subgroup"] for action in selected],
                         "cosets": [action["cosets"] for action in selected],
                         "degrees": [action["degree"] for action in selected],
                         "kernels": [sorted(action["kernel"]) for action in selected]}
                if "permutation" in enabled:
                    candidates.append({"family": "permutation", "dimension": degree,
                                       "domain": {"kind": "permutation", "degree": degree},
                                       "coordinates": coordinates, "operations": _native_group(roles, coordinates),
                                       "relations": _generic_relations(spec), "proof": proof})
                if "orthogonal" in enabled and "Q" in policy["fields"]:
                    matrices, blocks = _orthogonal_coordinates(selected, n)
                    candidates.append({"family": "orthogonal", "dimension": len(matrices[0]),
                                       "domain": {"kind": "orthogonal_blocks", "field": "Q", "blocks": blocks,
                                                  "action_rank": sum(b["size"] for b in blocks)},
                                       "coordinates": matrices, "operations": _native_group(roles, matrices),
                                       "relations": _generic_relations(spec),
                                       "proof": dict(proof, kind="coset_orthogonal")})
    return candidates


def _det(a, b, c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])


def _plane(relation, n):
    root = isqrt(4*n-3)
    p = (root-1)//2
    if p*p+p+1 != n or not _prime(p):
        return None
    table = relation["table"]
    line_sets = set()
    for a, b in combinations(range(n), 2):
        line = frozenset(c for c in range(n) if table[(a*n+b)*n+c])
        if len(line) != p+1 or a not in line or b not in line:
            return None
        line_sets.add(line)
    lines = sorted(line_sets, key=lambda line: tuple(sorted(line)))
    if len(lines) != n:
        return None
    pair = [[-1]*n for _ in range(n)]
    for i, line in enumerate(lines):
        for a, b in combinations(sorted(line), 2):
            if pair[a][b] != -1:
                return None
            pair[a][b] = pair[b][a] = i
    if any(bool(table[(a*n+b)*n+c]) != (a == b or (pair[a][b] >= 0 and c in lines[pair[a][b]]))
           for a, b, c in product(range(n), repeat=3)):
        return None
    meet = [[-1]*n for _ in range(n)]
    for i in range(n):
        for j in range(i):
            intersection = lines[i] & lines[j]
            if len(intersection) != 1:
                return None
            meet[i][j] = meet[j][i] = next(iter(intersection))
    return p, lines, pair, meet


def _plane_coordinates(p, lines, pair, meet):
    n = len(lines)
    xinf, yinf = 0, 1
    infinity = pair[xinf][yinf]
    origin = next(a for a in range(n) if a not in lines[infinity])
    xaxis, yaxis = pair[origin][xinf], pair[origin][yinf]
    unit = next(a for a in range(n) if a not in lines[infinity] and a not in lines[xaxis] and a not in lines[yaxis])
    diagonal = pair[origin][unit]
    axis = sorted(lines[xaxis]-{xinf})
    one = meet[pair[unit][yinf]][xaxis]
    ypoints = {}
    for a in axis:
        diagonal_point = meet[pair[a][yinf]][diagonal]
        ypoints[a] = meet[pair[diagonal_point][xinf]][yaxis]
    if len(set(ypoints.values())) != p:
        return None
    inverse_y = {v: k for k, v in ypoints.items()}
    slopes = {}
    for a in axis:
        at_one = meet[pair[one][yinf]][pair[ypoints[a]][xinf]]
        slopes[a] = meet[pair[origin][at_one]][infinity]
    if len(set(slopes.values())) != p:
        return None

    def ternary(x, m, b):
        point = meet[pair[x][yinf]][pair[ypoints[b]][slopes[m]]]
        return inverse_y[meet[pair[point][xinf]][yaxis]]

    labels, current = [], origin
    for _ in range(p):
        if current in labels:
            return None
        labels.append(current)
        current = ternary(current, one, one)
    if current != origin or labels[1] != one:
        return None
    if any(ternary(labels[x], labels[m], labels[b]) != labels[(x*m+b) % p]
           for x, m, b in product(range(p), repeat=3)):
        return None
    numbers = {a: i for i, a in enumerate(labels)}
    slope_numbers = {slopes[a]: numbers[a] for a in axis}
    coordinates = []
    for a in range(n):
        if a == yinf:
            vector = [0, 1, 0]
        elif a in lines[infinity]:
            vector = [1, slope_numbers[a], 0]
        else:
            xpoint = meet[pair[a][yinf]][xaxis]
            ypoint = meet[pair[a][xinf]][yaxis]
            vector = [numbers[xpoint], numbers[inverse_y[ypoint]], 1]
        scale = pow(next(x for x in vector if x), -1, p)
        coordinates.append([x*scale % p for x in vector])
    return coordinates, {"horizontal_infinity": xinf, "vertical_infinity": yinf,
                         "origin": origin, "unit": unit}, labels


def _inverse_matrix(matrix, p):
    n = len(matrix)
    rows = [[x % p for x in row]+[int(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = next((i for i in range(col, n) if rows[i][col]), None)
        if pivot is None:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = pow(rows[col][col], -1, p)
        rows[col] = [x*scale % p for x in rows[col]]
        for i in range(n):
            if i != col and rows[i][col]:
                factor = rows[i][col]
                rows[i] = [(a-factor*b) % p for a, b in zip(rows[i], rows[col])]
    return [row[n:] for row in rows]


def _matvec(matrix, vector, p):
    return [sum(x*y for x, y in zip(row, vector)) % p for row in matrix]


def _projective_linear(coordinates, table, p, frame):
    indices = [frame["horizontal_infinity"], frame["vertical_infinity"], frame["origin"], frame["unit"]]
    source = [[coordinates[indices[j]][i] for j in range(3)] for i in range(3)]
    target = [[coordinates[table[indices[j]]][i] for j in range(3)] for i in range(3)]
    inv_source, inv_target = _inverse_matrix(source, p), _inverse_matrix(target, p)
    if inv_source is None or inv_target is None:
        return None
    u = _matvec(inv_source, coordinates[indices[3]], p)
    v = _matvec(inv_target, coordinates[table[indices[3]]], p)
    if not all(u) or not all(v):
        return None
    scalings = [v[i]*pow(u[i], -1, p) % p for i in range(3)]
    matrix = [[sum(target[i][k]*scalings[k]*inv_source[k][j] for k in range(3)) % p
               for j in range(3)] for i in range(3)]
    scale = pow(next(x for row in matrix for x in row if x), -1, p)
    matrix = [[x*scale % p for x in row] for row in matrix]
    for a, vector in enumerate(coordinates):
        image = _matvec(matrix, vector, p)
        if not any(image):
            return None
        normalizer = pow(next(x for x in image if x), -1, p)
        if [x*normalizer % p for x in image] != coordinates[table[a]]:
            return None
    return matrix


def _projective_operations(spec, coords, p, frame):
    n = spec["n"]
    native = []
    for op in spec.get("operations", []):
        arity, table = op["arity"], op["table"]
        desc = {"symbol": op["symbol"], "arity": arity}
        if len(set(table)) == 1:
            desc.update(kind="constant", value=coords[table[0]])
        else:
            for i in range(arity):
                if table == [row[i] for row in product(range(n), repeat=arity)]:
                    desc.update(kind="projection", argument=i)
                    break
            else:
                matrix = _projective_linear(coords, table, p, frame) if arity == 1 else None
                if matrix is None:
                    return None
                desc.update(kind="projective_linear", matrix=matrix)
        native.append(desc)
    return native


def _projectives(spec, policy):
    candidates = []
    for relation in spec.get("relations", []):
        if relation["arity"] != 3:
            continue
        plane = _plane(relation, spec["n"])
        if plane is None or plane[0] not in policy["fields"]:
            continue
        coordinated = _plane_coordinates(*plane)
        if coordinated is None:
            continue
        p, lines, _, _ = plane
        coordinates, frame, labels = coordinated
        native = _projective_operations(spec, coordinates, p, frame)
        if native is None:
            continue
        candidates.append({"family": "projective", "dimension": 3,
                           "domain": {"kind": "projective", "field": "Fp", "characteristic": p,
                                      "vector_dimension": 3, "projective_dimension": 2,
                                      "normalization": "first_nonzero_one"},
                           "coordinates": coordinates, "operations": native,
                           "relations": _generic_relations(spec, projective=(coordinates, p)),
                           "proof": {"kind": "planar_ternary_ring", "relation": relation["symbol"],
                                     "frame": frame, "field_labels": labels,
                                     "lines": [sorted(line) for line in lines]}})
    return candidates


def discover(local_spec, policy=None):
    """Enumerate every candidate in the explicitly bounded structural catalogue.

    Failed enumeration yields catalogue_empty, a finite-catalogue statement.
    universal_affine_collision additionally excludes every injective affine
    interpretation over its named field, regardless of ambient dimension.
    """
    actual = dict(DEFAULT_POLICY)
    actual.update(policy or {})
    _validate(local_spec, actual)
    n = local_spec["n"]
    if n == 1:
        return {"candidates": [{"family": "trivial", "dimension": 0, "domain": {"kind": "singleton"},
                                "coordinates": [[]],
                                "operations": [{"symbol": op["symbol"], "arity": op["arity"],
                                                "kind": "constant", "value": []}
                                               for op in local_spec.get("operations", [])],
                                "relations": _generic_relations(local_spec), "proof": {"kind": "singleton"}}],
                "obstructions": []}
    enabled = set(actual["families"])
    candidates, obstructions = [], []
    if enabled & {"boolean", "birkhoff", "chain"}:
        candidates.extend(_lattices(local_spec, actual))
    if "affine" in enabled:
        for declared in actual["fields"]:
            field = _Field(None if declared == "Q" else declared)
            candidate, obstruction = _universal_affine(local_spec, field)
            if candidate is not None:
                candidates.append(candidate)
                if declared == "Q" and n <= actual["scalar_limit"]:
                    candidates.extend(_scalar_affine(local_spec))
            if obstruction is not None:
                obstructions.append(obstruction)
    if enabled & {"permutation", "orthogonal"}:
        candidates.extend(_groups(local_spec, actual))
    if "projective" in enabled:
        candidates.extend(_projectives(local_spec, actual))
    for family in actual["families"]:
        if not any(candidate["family"] == family for candidate in candidates):
            obstructions.append({"family": family, "kind": "catalogue_empty", "scope": "declared_structural_catalogue"})
    return {"candidates": candidates, "obstructions": obstructions}
