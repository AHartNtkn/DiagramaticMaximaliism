"""Independent exact arithmetic and native-carrier semantics.

This module deliberately has no dependency on a discovery module.  Its
enumeration procedures are mathematical checks on the raw finite tables.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
import json
import math


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rational(value):
    if type(value) is int:
        return Fraction(value)
    require(type(value) is list and len(value) == 2 and
            all(type(x) is int for x in value) and value[1] > 0,
            "a rational scalar must be an integer or [numerator,positive denominator]")
    result = Fraction(*value)
    require([result.numerator, result.denominator] == value, "rational scalar is not reduced")
    return result


def encode(value):
    return [value.numerator, value.denominator] if isinstance(value, Fraction) else value


def field(domain):
    kind = domain.get("kind")
    if kind in ("Q", "rational", "rational_affine"):
        return 0
    if kind in ("Fp", "prime_field", "finite_affine", "projective"):
        p = domain.get("p", domain.get("characteristic"))
        require(type(p) is int and p >= 2 and all(p % k for k in range(2, math.isqrt(p)+1)),
                "field characteristic is not prime")
        return p
    raise ValueError("unknown scalar field")


def scalar(value, p):
    if not p:
        return rational(value)
    require(type(value) is int and 0 <= value < p, "noncanonical finite-field scalar")
    return value


def normalize_projective(vector, p):
    vector = [x % p for x in vector]
    first = next((x for x in vector if x), None)
    require(first is not None, "projective zero vector")
    inv = pow(first, -1, p)
    return [x * inv % p for x in vector]


def evaluate(domain, descriptor, arguments):
    """Evaluate a declared ambient formula without consulting source indices."""
    kind = descriptor.get("kind")
    if kind == "constant":
        return descriptor["value"]
    if kind == "projection":
        i = descriptor.get("argument", descriptor.get("index"))
        require(type(i) is int and 0 <= i < len(arguments), "invalid argument projection")
        return arguments[i]
    if kind in ("min", "max"):
        require(len(arguments) == 2 and len(arguments[0]) == len(arguments[1]), "invalid lattice arguments")
        function = min if kind == "min" else max
        return [function(a, b) for a, b in zip(*arguments)]
    if kind == "complement":
        require(len(arguments) == 1, "invalid complement arity")
        lengths = domain.get("lengths", [2] * len(arguments[0]))
        return [length - 1 - x for length, x in zip(lengths, arguments[0])]
    if kind == "matrix_affine":
        p = field(domain)
        offsets = descriptor["offset"]
        matrices = descriptor["matrices"]
        require(len(matrices) == len(arguments), "affine argument count")
        result = []
        for i, offset in enumerate(offsets):
            value = scalar(offset, p)
            for matrix, argument in zip(matrices, arguments):
                require(len(matrix) == len(offsets) and len(matrix[i]) == len(argument), "affine matrix dimensions")
                value += sum(scalar(a, p) * scalar(b, p) for a, b in zip(matrix[i], argument))
            result.append(value % p if p else encode(value))
        return result
    if kind == "group_identity":
        if domain["kind"] == "orthogonal_blocks":
            return [[int(i == j), 1] for block in domain["blocks"] for i in range(block["size"]) for j in range(block["size"])]
        return list(range(domain["degree"]))
    if kind in ("group_multiply", "group_inverse") and domain["kind"] == "orthogonal_blocks":
        result = []
        cursor = 0
        for block in domain["blocks"]:
            size = block["size"]
            matrices = [[[rational(argument[cursor+i*size+j]) for j in range(size)] for i in range(size)] for argument in arguments]
            if kind == "group_inverse":
                require(len(matrices) == 1, "orthogonal inverse arity")
                answer = invert(matrices[0], 0)
                require(answer is not None, "singular group matrix")
            else:
                require(len(matrices) == 2, "orthogonal product arity")
                a, b = matrices[::-1] if descriptor.get("reverse", False) else matrices
                answer = [[sum(a[i][k]*b[k][j] for k in range(size)) for j in range(size)] for i in range(size)]
            result.extend(encode(x) for row in answer for x in row)
            cursor += size * size
        return result
    if kind == "group_inverse":
        require(len(arguments) == 1, "group inverse arity")
        answer = [0] * len(arguments[0])
        for a, b in enumerate(arguments[0]):
            answer[b] = a
        return answer
    if kind == "group_multiply":
        require(len(arguments) == 2 and len(arguments[0]) == len(arguments[1]), "group multiply arity")
        left, right = arguments
        if descriptor.get("reverse", False):
            left, right = right, left
        return [left[right[i]] for i in range(len(left))]
    if kind == "projective_linear":
        require(len(arguments) == 1, "projective map arity")
        p = field(domain)
        matrix = descriptor["matrix"]
        require(len(matrix) == 3 and all(len(row) == 3 for row in matrix), "projective matrix dimensions")
        return normalize_projective([sum(scalar(a, p) * scalar(b, p) for a, b in zip(row, arguments[0])) for row in matrix], p)
    raise ValueError("unknown native operation kind: " + str(kind))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def rref(rows, p, width=None):
    if width is None:
        width = len(rows[0]) if rows else 0
    rows = [[x % p if p else Fraction(x) for x in row] for row in rows if any(row)]
    pivots = []
    rank = 0
    for column in range(width):
        pivot = next((i for i in range(rank, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        scale = pow(rows[rank][column], -1, p) if p else 1 / rows[rank][column]
        rows[rank] = [(x*scale) % p if p else x*scale for x in rows[rank]]
        for i, row in enumerate(rows):
            if i != rank and row[column]:
                factor = row[column]
                rows[i] = [(a-factor*b) % p if p else a-factor*b for a, b in zip(row, rows[rank])]
        pivots.append(column)
        rank += 1
        if rank == len(rows):
            break
    return rows[:rank], pivots


def solve(coefficients, target, p, width=None):
    if width is None:
        width = len(coefficients[0]) if coefficients else 0
    rows, pivots = rref([list(row) + [value] for row, value in zip(coefficients, target)], p, width + 1)
    if width in pivots:
        return None
    result = [0 if p else Fraction(0) for _ in range(width)]
    for row, pivot in zip(rows, pivots):
        result[pivot] = row[-1]
    return result


def invert(matrix, p):
    n = len(matrix)
    columns = [solve(matrix, [int(i == j) for i in range(n)], p, n) for j in range(n)]
    if any(column is None for column in columns):
        return None
    return [[columns[j][i] for j in range(n)] for i in range(n)]


def universal_coordinates(n, operations, p):
    """Compute the free pointed vector-space quotient by all affine defects."""
    width = n - 1
    basis = [[int(a == i + 1) for i in range(width)] for a in range(n)]
    generators = []
    linear_maps = []
    for operation in operations:
        table, arity = operation["table"], operation["arity"]
        if arity == 1:
            linear_maps.append([[basis[table[a]][i]-basis[table[0]][i] for i in range(width)] for a in range(1, n)])
        elif arity == 2:
            origin = basis[table[0]]
            linear_maps.append([[basis[table[a*n]][i]-origin[i] for i in range(width)] for a in range(1, n)])
            linear_maps.append([[basis[table[a]][i]-origin[i] for i in range(width)] for a in range(1, n)])
            generators.extend([[basis[table[a*n+b]][i]-basis[table[a*n]][i]-basis[table[b]][i]+origin[i]
                                for i in range(width)] for a in range(n) for b in range(n)])
    kernel, pivots = rref(generators, p, width)
    while True:
        propagated = [[sum(coefficient * mapping[j][i] for j, coefficient in enumerate(vector))
                       for i in range(width)] for vector in kernel for mapping in linear_maps]
        expanded, next_pivots = rref(kernel + propagated, p, width)
        if len(expanded) == len(kernel):
            break
        kernel, pivots = expanded, next_pivots
    free = [i for i in range(width) if i not in pivots]
    coordinates = []
    for source in basis:
        row = [x % p if p else Fraction(x) for x in source]
        for relation, pivot in zip(kernel, pivots):
            coefficient = row[pivot]
            row = [(a-coefficient*b) % p if p else a-coefficient*b for a, b in zip(row, relation)]
        coordinates.append([row[i] for i in free])
    return coordinates, kernel, pivots


def affine_fits(local, coordinates, p):
    n, dimension = local["n"], len(coordinates[0])
    for operation in local["operations"]:
        rows = [[1] + [coordinate for a in args for coordinate in coordinates[a]]
                for args in product(range(n), repeat=operation["arity"])]
        for coordinate in range(dimension):
            if solve(rows, [coordinates[a][coordinate] for a in operation["table"]], p) is None:
                return False
    return True


def lattice_orders(local):
    n = local["n"]
    binary = [(i, op["table"]) for i, op in enumerate(local["operations"]) if op["arity"] == 2]
    for mi, meet in binary:
        for ji, join in binary:
            if any(meet[a*n+a] != a or join[a*n+a] != a for a in range(n)):
                continue
            if any(meet[a*n+b] != meet[b*n+a] or join[a*n+b] != join[b*n+a] or
                   meet[a*n+join[a*n+b]] != a or join[a*n+meet[a*n+b]] != a
                   for a in range(n) for b in range(n)):
                continue
            if any(meet[meet[a*n+b]*n+c] != meet[a*n+meet[b*n+c]] or
                   join[join[a*n+b]*n+c] != join[a*n+join[b*n+c]] or
                   meet[a*n+join[b*n+c]] != join[meet[a*n+b]*n+meet[a*n+c]]
                   for a in range(n) for b in range(n) for c in range(n)):
                continue
            order = [[meet[a*n+b] == a for b in range(n)] for a in range(n)]
            bottom = next(a for a in range(n) if all(order[a]))
            irreducibles = [a for a in range(n) if a != bottom and
                            not any(b != a and c != a and join[b*n+c] == a for b in range(n) for c in range(n))]
            yield mi, ji, order, irreducibles


def lattice_fits(local, coordinates, complement):
    n = local["n"]
    for operation in local["operations"]:
        args = list(product(range(n), repeat=operation["arity"]))
        values = [coordinates[a] for a in operation["table"]]
        patterns = []
        if operation["arity"] == 2:
            patterns.extend([[list(map(function, coordinates[a], coordinates[b])) for a, b in args] for function in (min, max)])
        if complement and operation["arity"] == 1:
            patterns.append([[1-x for x in coordinates[a]] for a, in args])
        if len(set(operation["table"])) == 1:
            continue
        patterns.extend([[coordinates[row[i]] for row in args] for i in range(operation["arity"])])
        if values not in patterns:
            return False
    return True


def groups(local):
    n = local["n"]
    for op_index, operation in enumerate(local["operations"]):
        if operation["arity"] != 2:
            continue
        table = operation["table"]
        identity = next((e for e in range(n) if all(table[e*n+a] == a == table[a*n+e] for a in range(n))), None)
        if identity is None:
            continue
        inverses = [next((b for b in range(n) if table[a*n+b] == identity == table[b*n+a]), None) for a in range(n)]
        if None in inverses:
            continue
        if any(table[table[a*n+b]*n+c] != table[a*n+table[b*n+c]] for a in range(n) for b in range(n) for c in range(n)):
            continue
        supported = True
        for other in local["operations"]:
            arity, values = other["arity"], other["table"]
            possibilities = []
            if len(set(values)) == 1:
                continue
            if arity == 1:
                possibilities.extend((inverses, list(range(n))))
            elif arity == 2:
                possibilities.extend((table, [table[b*n+a] for a in range(n) for b in range(n)],
                                      [a for a in range(n) for _ in range(n)], [b for _ in range(n) for b in range(n)]))
            if values not in possibilities:
                supported = False
                break
        if supported:
            yield op_index, table, identity, inverses


def subgroups(n, table, identity):
    known = {frozenset([identity])}
    pending = [frozenset([identity])]
    while pending:
        subgroup = pending.pop()
        for added in range(n):
            if added in subgroup:
                continue
            closure = set(subgroup) | {added}
            while True:
                expanded = closure | {table[a*n+b] for a in closure for b in closure}
                if expanded == closure:
                    break
                closure = expanded
            frozen = frozenset(closure)
            if frozen not in known:
                known.add(frozen)
                pending.append(frozen)
    return sorted((sorted(group) for group in known), key=lambda group: (len(group), group))


def coset_action(n, table, subgroup):
    cosets = []
    used = set()
    for representative in range(n):
        if representative not in used:
            coset = sorted(table[representative*n+h] for h in subgroup)
            cosets.append(coset)
            used.update(coset)
    membership = {a: i for i, coset in enumerate(cosets) for a in coset}
    return [[membership[table[a*n+coset[0]]] for coset in cosets] for a in range(n)], cosets


def catalogue_key(family, domain, coordinates, proof_kind=None):
    return canonical([family, domain, [[encode(x) for x in row] for row in coordinates], proof_kind])


def catalogue_keys(local, policy):
    """Independently enumerate all catalogue classes, including duplicates."""
    n = local["n"]
    if n == 1:
        return [catalogue_key("trivial", {"kind": "singleton"}, [[]], "singleton")]
    enabled = set(policy["families"])
    result = []
    if enabled.intersection({"boolean", "birkhoff", "chain"}):
        for _, _, order, irreducibles in lattice_orders(local):
            coordinates = [[int(order[j][a]) for j in irreducibles] for a in range(n)]
            if lattice_fits(local, coordinates, True):
                for family in ("birkhoff", "boolean"):
                    if family in enabled and (family != "boolean" or n == 2 ** len(irreducibles)):
                        result.append(catalogue_key(family, {"kind": "chain_product", "lengths": [2]*len(irreducibles)}, coordinates))
            if "chain" in enabled and all(order[a][b] or order[b][a] for a in range(n) for b in range(n)):
                coordinates = [[sum(order[b][a] for b in range(n))-1] for a in range(n)]
                if lattice_fits(local, coordinates, n == 2):
                    result.append(catalogue_key("chain", {"kind": "chain_product", "lengths": [n]}, coordinates))
    if "affine" in enabled:
        for declared in policy["fields"]:
            p = 0 if declared == "Q" else declared
            domain = {"kind": "Q"} if not p else {"kind": "Fp", "p": p}
            coordinates, _, _ = universal_coordinates(n, local["operations"], p)
            if len({tuple(row) for row in coordinates}) == n:
                result.append(catalogue_key("affine", domain, coordinates, "universal_affine"))
        if "Q" in policy["fields"] and n <= policy["scalar_limit"]:
            for assignment in permutations(range(n)):
                coordinates = [[Fraction(a)] for a in assignment]
                if affine_fits(local, coordinates, 0):
                    result.append(catalogue_key("affine", {"kind": "Q"}, coordinates, "scalar_rank"))
    if enabled.intersection({"permutation", "orthogonal"}):
        for _, table, identity, _ in groups(local):
            subgroup_list = subgroups(n, table, identity)
            actions = [coset_action(n, table, subgroup)[0] for subgroup in subgroup_list]
            for orbit_count in range(1, policy["max_group_orbits"] + 1):
                for selected in combinations_with_replacement(range(len(actions)), orbit_count):
                    degrees = [len(actions[index][0]) for index in selected]
                    if sum(degrees) > policy["max_perm_degree"]:
                        continue
                    coordinates = []
                    for a in range(n):
                        row = []
                        for index in selected:
                            offset = len(row)
                            row.extend(offset+x for x in actions[index][a])
                        coordinates.append(row)
                    if len({tuple(row) for row in coordinates}) != n:
                        continue
                    if "permutation" in enabled:
                        result.append(catalogue_key("permutation", {"kind": "permutation", "degree": sum(degrees)}, coordinates))
                    if "orthogonal" in enabled and "Q" in policy["fields"]:
                        blocks = [{"size": d-1, "gram": [[[int(i == j)+1, 1] for j in range(d-1)] for i in range(d-1)]} for d in degrees if d > 1]
                        domain = {"kind": "orthogonal_blocks", "field": "Q", "blocks": blocks,
                                  "action_rank": sum(d-1 for d in degrees)}
                        orthogonal = []
                        for a in range(n):
                            row = []
                            for index in selected:
                                permutation = actions[index][a]
                                d = len(permutation)
                                row.extend(Fraction(int(i == permutation[j])-int(i == permutation[d-1])) for i in range(d-1) for j in range(d-1))
                            orthogonal.append(row)
                        result.append(catalogue_key("orthogonal", domain, orthogonal))
    if "projective" in enabled:
        result.extend(projective_catalogue_keys(local, policy))
    return result


def cross3(a, b, p):
    return [(a[1]*b[2]-a[2]*b[1]) % p,
            (a[2]*b[0]-a[0]*b[2]) % p,
            (a[0]*b[1]-a[1]*b[0]) % p]


def determinant(a, b, c):
    return sum(x*y for x, y in zip(a, [b[1]*c[2]-b[2]*c[1],
                                      b[2]*c[0]-b[0]*c[2], b[0]*c[1]-b[1]*c[0]]))


def plane_coordinates(local, relation, p):
    """Independent frame construction by closure under joins and intersections.

    A projective frame generates the full prime subplane.  Assign coordinates
    to its four points, then propagate intersections of every assigned pair
    of lines.  A disagreement, failure to generate, or incidence mismatch
    rejects the proposed prime plane.
    """
    n = local["n"]
    if relation["arity"] != 3 or n != p*p+p+1:
        return None
    table = relation["table"]
    source_lines = {frozenset(c for c in range(n) if table[(a*n+b)*n+c])
                    for a, b in combinations(range(n), 2)}
    if len(source_lines) != n or any(len(line) != p+1 for line in source_lines):
        return None
    lines = sorted(source_lines, key=lambda line: tuple(sorted(line)))
    line_of = {}
    for index, line in enumerate(lines):
        for pair in combinations(sorted(line), 2):
            if pair in line_of:
                return None
            line_of[pair] = index
    if len(line_of) != n*(n-1)//2:
        return None
    if any(bool(table[(a*n+b)*n+c]) != (a == b or c in lines[line_of[tuple(sorted((a, b)))]])
           for a, b, c in product(range(n), repeat=3)):
        return None
    if any(len(first & second) != 1 for first, second in combinations(lines, 2)):
        return None
    infinity = lines[line_of[(0, 1)]]
    origin = next(a for a in range(n) if a not in infinity)
    horizontal = lines[line_of[tuple(sorted((origin, 0)))]]
    vertical = lines[line_of[tuple(sorted((origin, 1)))]]
    unit = next(a for a in range(n) if a not in infinity | horizontal | vertical)
    points = {0: [1, 0, 0], 1: [0, 1, 0], origin: [0, 0, 1], unit: [1, 1, 1]}
    assigned_lines = {}
    while True:
        previous = len(points)
        for a, b in combinations(sorted(points), 2):
            line_index = line_of[(a, b)]
            coordinate = normalize_projective(cross3(points[a], points[b], p), p)
            if line_index in assigned_lines and coordinate != assigned_lines[line_index]:
                return None
            assigned_lines[line_index] = coordinate
        for first, second in combinations(sorted(assigned_lines), 2):
            source = next(iter(lines[first] & lines[second]))
            vector = cross3(assigned_lines[first], assigned_lines[second], p)
            if not any(vector):
                return None
            coordinate = normalize_projective(vector, p)
            if source in points and points[source] != coordinate:
                return None
            points[source] = coordinate
        if len(points) == previous:
            break
    if len(points) != n or len({tuple(v) for v in points.values()}) != n:
        return None
    coordinates = [points[a] for a in range(n)]
    if any(bool(value) != (determinant(*(coordinates[a] for a in args)) % p == 0)
           for args, value in zip(product(range(n), repeat=3), table)):
        return None
    frame = {"horizontal_infinity": 0, "vertical_infinity": 1, "origin": origin, "unit": unit}
    labels = [next(a for a in range(n) if points[a] == normalize_projective([x, 0, 1], p)) for x in range(p)]
    return coordinates, frame, labels, [sorted(line) for line in lines]


def projective_map(source, target, p):
    """The unique possible PGL map on a full prime projective plane."""
    frame = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]]
    try:
        ids = [source.index(vector) for vector in frame]
    except ValueError:
        return None
    columns = [target[a] for a in ids[:3]]
    basis = [[columns[j][i] for j in range(3)] for i in range(3)]
    inverse = invert(basis, p)
    if inverse is None:
        return None
    scaling = [sum(a*b for a, b in zip(row, target[ids[3]])) % p for row in inverse]
    if not all(scaling):
        return None
    matrix = [[basis[i][j]*scaling[j] % p for j in range(3)] for i in range(3)]
    for a, b in zip(source, target):
        image = normalize_projective([sum(x*y for x, y in zip(row, a)) for row in matrix], p)
        if image != b:
            return None
    return matrix


def projective_fits(local, coordinates, p):
    n = local["n"]
    for operation in local["operations"]:
        arity, table = operation["arity"], operation["table"]
        if len(set(table)) == 1:
            continue
        if any(table == [args[i] for args in product(range(n), repeat=arity)] for i in range(arity)):
            continue
        if arity != 1 or projective_map(coordinates, [coordinates[a] for a in table], p) is None:
            return False
    return True


def projective_catalogue_keys(local, policy):
    result = []
    n = local["n"]
    p = (math.isqrt(4*n-3)-1)//2
    if p not in policy["fields"] or p*p+p+1 != n:
        return result
    for relation in local.get("relations", []):
        coordinated = plane_coordinates(local, relation, p)
        if coordinated is None:
            continue
        coordinates = coordinated[0]
        if projective_fits(local, coordinates, p):
            domain = {"kind": "projective", "field": "Fp", "characteristic": p,
                      "vector_dimension": 3, "projective_dimension": 2,
                      "normalization": "first_nonzero_one"}
            result.append(catalogue_key("projective", domain, coordinates))
    return result


def relation_value(domain, descriptor, arguments):
    kind = descriptor["kind"]
    if kind == "false":
        return False
    if kind == "true":
        return True
    if kind == "equality":
        first, second = descriptor["arguments"]
        return arguments[first] == arguments[second]
    if kind == "all_equal":
        return all(argument == arguments[0] for argument in arguments[1:])
    if kind in ("le", "ge"):
        require(len(arguments) == 2, "order relation arity")
        left, right = arguments if kind == "le" else arguments[::-1]
        return all(a <= b for a, b in zip(left, right))
    if kind == "projective_collinear":
        require(len(arguments) == 3, "projective incidence arity")
        return determinant(*arguments) % field(domain) == 0
    raise ValueError("unknown native relation descriptor")


def relation_descriptors(local, candidate):
    n, family = local["n"], candidate["family"]
    coords, domain = candidate["coordinates"], candidate["domain"]
    result = []
    for relation in local.get("relations", []):
        arity = relation["arity"]
        options = [{"kind": "false"}, {"kind": "true"}]
        options.extend({"kind": "equality", "arguments": [a, b]} for a, b in combinations(range(arity), 2))
        options.append({"kind": "all_equal"})
        if family in ("boolean", "birkhoff", "chain") and arity == 2:
            options.extend(({"kind": "le"}, {"kind": "ge"}))
        if family == "projective" and arity == 3:
            options.append({"kind": "projective_collinear"})
        for option in options:
            if [int(relation_value(domain, option, [coords[a] for a in args])) for args in product(range(n), repeat=arity)] == relation["table"]:
                result.append(dict(option, symbol=relation["symbol"], arity=arity))
                break
    return result


def candidate_key(candidate):
    proof_kind = candidate["proof"]["kind"] if candidate["family"] in ("affine", "trivial") else None
    return canonical([candidate["family"], candidate["domain"], candidate["coordinates"], proof_kind])


def verify_candidate(local, candidate, policy):
    require(set(candidate) == {"family", "dimension", "domain", "coordinates", "operations", "relations", "proof"}, "carrier fields")
    n, dimension = local["n"], candidate["dimension"]
    family, domain, coordinates, proof = (candidate[key] for key in ("family", "domain", "coordinates", "proof"))
    require(type(dimension) is int and dimension >= 0, "invalid carrier dimension")
    require(type(coordinates) is list and len(coordinates) == n and all(type(row) is list and len(row) == dimension for row in coordinates), "carrier coordinate dimensions")
    require(len({canonical(row) for row in coordinates}) == n, "carrier map is not injective")
    require(family in policy["families"] or (n == 1 and family == "trivial"), "undeclared carrier family")
    kind = domain.get("kind")
    if kind in ("Q", "orthogonal_blocks"):
        require(all(type(value) is list and rational(value) == Fraction(*value) for row in coordinates for value in row), "rational carrier coordinates")
    elif kind == "Fp":
        p = field(domain)
        require(all(type(value) is int and 0 <= value < p for row in coordinates for value in row), "finite-field coordinates")
    elif kind == "chain_product":
        require(len(domain["lengths"]) == dimension and all(type(length) is int and length >= 1 for length in domain["lengths"]), "chain dimensions")
        require(all(type(value) is int and 0 <= value < length for row in coordinates for value, length in zip(row, domain["lengths"])), "chain coordinate bounds")
    elif kind == "permutation":
        require(domain["degree"] == dimension and all(sorted(row) == list(range(dimension)) for row in coordinates), "permutation coordinates")
    elif kind == "projective":
        p = field(domain)
        require(dimension == 3 and all(row == normalize_projective(row, p) for row in coordinates), "projective coordinates")
    else:
        require(kind == "singleton" and n == 1 and dimension == 0, "unknown native domain")
    allowed = {
        "trivial": {"constant"},
        "boolean": {"min", "max", "complement", "constant", "projection"},
        "birkhoff": {"min", "max", "complement", "constant", "projection"},
        "chain": {"min", "max", "complement", "constant", "projection"},
        "affine": {"matrix_affine"},
        "permutation": {"group_identity", "group_inverse", "group_multiply", "constant", "projection"},
        "orthogonal": {"group_identity", "group_inverse", "group_multiply", "constant", "projection"},
        "projective": {"constant", "projection", "projective_linear"}}
    require(len(candidate["operations"]) == len(local["operations"]), "missing within-sort realization law")
    for source, descriptor in zip(local["operations"], candidate["operations"]):
        require((source["symbol"], source["arity"]) == (descriptor.get("symbol"), descriptor.get("arity")), "native operation signature")
        require(descriptor["kind"] in allowed[family], "operation formula outside family grammar")
        for args, expected in zip(product(range(n), repeat=source["arity"]), source["table"]):
            require(evaluate(domain, descriptor, [coordinates[a] for a in args]) == coordinates[expected], "native within-sort equation fails")
    require(candidate["relations"] == relation_descriptors(local, candidate), "native relation catalogue is incomplete or incorrect")
    if family == "trivial":
        require(proof == {"kind": "singleton"}, "singleton proof")
    elif family in ("boolean", "birkhoff", "chain"):
        source_ops = local["operations"]
        options = [(mi, ji, order, irreducibles) for mi, ji, order, irreducibles in lattice_orders(local)
                   if source_ops[mi]["symbol"] == proof.get("meet_symbol") and source_ops[ji]["symbol"] == proof.get("join_symbol")]
        require(len(options) == 1, "lattice reduct is invalid")
        _, _, order, irreducibles = options[0]
        require(proof == {"kind": "chain_rank" if family == "chain" else "birkhoff", "meet_symbol": proof["meet_symbol"],
                          "join_symbol": proof["join_symbol"], "join_irreducibles": irreducibles}, "lattice proof")
        expected = [[sum(order[b][a] for b in range(n))-1] for a in range(n)] if family == "chain" else [[int(order[j][a]) for j in irreducibles] for a in range(n)]
        require(coordinates == expected, "incorrect lattice embedding")
    elif family == "affine":
        p = field(domain)
        require((p or "Q") in policy["fields"], "undeclared affine field")
        if proof.get("kind") == "scalar_rank":
            require(not p and n <= policy["scalar_limit"] and sorted(proof.get("assignment", [])) == list(range(n)), "scalar enumeration witness")
            require(coordinates == [[[a, 1]] for a in proof["assignment"]], "scalar rank coordinates")
            require(set(proof) == {"kind", "assignment"}, "scalar proof fields")
        else:
            expected, kernel, pivots = universal_coordinates(n, local["operations"], p)
            require(proof == {"kind": "universal_affine", "base_index": 0,
                              "kernel_basis": [[encode(x) for x in row] for row in kernel],
                              "free_columns": [i for i in range(n-1) if i not in pivots]}, "universal affine quotient proof")
            require(coordinates == [[encode(x) for x in row] for row in expected], "universal affine coordinates")
    elif family in ("permutation", "orthogonal"):
        recognized = [record for record in groups(local) if local["operations"][record[0]]["symbol"] == proof.get("group_operation")]
        require(len(recognized) == 1, "group reduct is invalid")
        _, table, identity, inverse = recognized[0]
        known = subgroups(n, table, identity)
        selected = proof["subgroups"]
        require(selected == sorted(selected, key=lambda group: (len(group), group)) and all(group in known for group in selected), "subgroup witness")
        require(len(selected) <= policy["max_group_orbits"], "orbit limit")
        actions = [coset_action(n, table, subgroup) for subgroup in selected]
        degrees = [len(action[0][0]) for action in actions]
        require(sum(degrees) <= policy["max_perm_degree"], "permutation degree limit")
        kernels = [[a for a in range(n) if action[0][a] == list(range(len(action[0][a])))] for action in actions]
        require(proof == {"kind": "coset_action" if family == "permutation" else "coset_orthogonal",
                          "group_operation": proof["group_operation"], "identity": identity, "inverses": inverse,
                          "subgroups": selected, "cosets": [action[1] for action in actions], "degrees": degrees,
                          "kernels": kernels}, "coset action proof")
        expected = []
        for a in range(n):
            row = []
            for action, cosets in actions:
                permutation = action[a]
                if family == "permutation":
                    offset = len(row)
                    row.extend(offset+x for x in permutation)
                else:
                    degree = len(permutation)
                    row.extend([[int(i == permutation[j])-int(i == permutation[-1]), 1]
                                for i in range(degree-1) for j in range(degree-1)])
            expected.append(row)
        require(coordinates == expected, "coset action coordinates")
        if family == "orthogonal":
            require("Q" in policy["fields"], "undeclared rational matrix field")
            blocks = [{"size": degree-1, "gram": [[[1+int(i == j), 1] for j in range(degree-1)] for i in range(degree-1)]} for degree in degrees if degree > 1]
            require(domain == {"kind": "orthogonal_blocks", "field": "Q", "blocks": blocks, "action_rank": sum(degree-1 for degree in degrees)}, "orthogonal Gram witness")
    else:
        p = field(domain)
        require(p in policy["fields"], "undeclared projective field")
        relations = [relation for relation in local.get("relations", []) if relation["symbol"] == proof.get("relation")]
        require(len(relations) == 1, "projective defining relation")
        computed = plane_coordinates(local, relations[0], p)
        require(computed is not None, "prime-plane reconstruction failed")
        expected, frame, labels, lines = computed
        require(proof == {"kind": "planar_ternary_ring", "relation": relations[0]["symbol"],
                          "frame": frame, "field_labels": labels, "lines": lines}, "prime-plane incidence proof")
        require(coordinates == expected, "projective frame coordinates")
    return True


def verify_report(local, report, policy):
    require(set(report) >= {"candidates", "obstructions"}, "factor report fields")
    expected_keys = catalogue_keys(local, policy)
    for candidate in report["candidates"]:
        verify_candidate(local, candidate, policy)
    require(Counter(candidate_key(candidate) for candidate in report["candidates"]) == Counter(expected_keys),
            "factor catalogue is not complete")
    expected_obstructions = []
    if local["n"] > 1:
        if "affine" in policy["families"]:
            for declared in policy["fields"]:
                p = 0 if declared == "Q" else declared
                coordinates, kernel, pivots = universal_coordinates(local["n"], local["operations"], p)
                collision = next(([a, b] for a, b in combinations(range(local["n"]), 2) if coordinates[a] == coordinates[b]), None)
                if collision is not None:
                    domain = {"kind": "Q"} if not p else {"kind": "Fp", "p": p}
                    expected_obstructions.append({"family": "affine", "kind": "universal_affine_collision", "domain": domain,
                                                  "proof": {"kind": "universal_affine", "base_index": 0,
                                                            "kernel_basis": [[encode(x) for x in row] for row in kernel],
                                                            "free_columns": [i for i in range(local["n"]-1) if i not in pivots], "collision": collision}})
        for family in policy["families"]:
            if not any(candidate["family"] == family for candidate in report["candidates"]):
                expected_obstructions.append({"family": family, "kind": "catalogue_empty", "scope": "declared_structural_catalogue"})
    require(report["obstructions"] == expected_obstructions, "incorrect factor obstruction witness")
    return True
