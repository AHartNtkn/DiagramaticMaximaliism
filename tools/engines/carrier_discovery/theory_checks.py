#!/usr/bin/env python3
"""Exact companion checks and universal rational matrix-affine synthesis.

This file does not import engine.py or checker.py.  The --linear command
constructs the universal matrix-affine quotient of the operations of an
opaque finite model.  It makes no claim about relation preservation or the
Boolean-coordinate profile suite.  Arbitrary matrix parameters are admitted
here, so linearity alone is not described as an anti-table criterion.
"""

import argparse
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import sys


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


class CheckError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise CheckError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CheckError("duplicate JSON key: " + repr(key))
        result[key] = value
    return result


def reject_numeric(token):
    raise CheckError("noninteger JSON numeric token: " + token)


def read_json(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=no_duplicates,
                         parse_float=reject_numeric, parse_constant=reject_numeric)


def rational(value):
    return value if isinstance(value, Fraction) else Fraction(value)


def zero_vector(dimension):
    return [Fraction(0) for _ in range(dimension)]


def identity(dimension):
    return [[Fraction(int(i == j)) for j in range(dimension)]
            for i in range(dimension)]


def add(left, right):
    require(len(left) == len(right), "vector length mismatch")
    return [a + b for a, b in zip(left, right)]


def subtract(left, right):
    require(len(left) == len(right), "vector length mismatch")
    return [a - b for a, b in zip(left, right)]


def scale(coefficient, vector):
    return [rational(coefficient) * value for value in vector]


def dot(left, right):
    require(len(left) == len(right), "dot-product length mismatch")
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def transpose(matrix):
    if not matrix:
        return []
    return [list(column) for column in zip(*matrix)]


def matvec(matrix, vector):
    require(all(len(row) == len(vector) for row in matrix), "matrix/vector shape mismatch")
    return [dot(row, vector) for row in matrix]


def matmul(left, right):
    if not left:
        return []
    inner = len(left[0])
    require(all(len(row) == inner for row in left), "ragged left matrix")
    require(len(right) == inner, "matrix multiplication shape mismatch")
    if not right:
        return [[] for _ in left]
    width = len(right[0])
    require(all(len(row) == width for row in right), "ragged right matrix")
    columns = transpose(right)
    return [[dot(row, column) for column in columns] for row in left]


def matrix_subtract(left, right):
    require(len(left) == len(right), "matrix subtraction shape mismatch")
    return [subtract(a, b) for a, b in zip(left, right)]


def rref(rows, width):
    """Canonical rational basis of a row span, including zero-dimensional spans."""
    matrix = [[rational(entry) for entry in row] for row in rows]
    require(all(len(row) == width for row in matrix), "RREF width mismatch")
    pivot_columns = []
    pivot_row = 0
    for column in range(width):
        selected = next((index for index in range(pivot_row, len(matrix))
                         if matrix[index][column] != 0), None)
        if selected is None:
            continue
        matrix[pivot_row], matrix[selected] = matrix[selected], matrix[pivot_row]
        coefficient = matrix[pivot_row][column]
        matrix[pivot_row] = [entry / coefficient for entry in matrix[pivot_row]]
        for index in range(len(matrix)):
            if index != pivot_row and matrix[index][column] != 0:
                multiplier = matrix[index][column]
                matrix[index] = subtract(matrix[index], scale(multiplier, matrix[pivot_row]))
        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return matrix[:pivot_row], pivot_columns


def rank(matrix):
    if not matrix:
        return 0
    return len(rref(matrix, len(matrix[0]))[0])


def determinant(matrix):
    size = len(matrix)
    require(all(len(row) == size for row in matrix), "determinant requires a square matrix")
    work = [[rational(value) for value in row] for row in matrix]
    result = Fraction(1)
    for column in range(size):
        pivot = next((i for i in range(column, size) if work[i][column] != 0), None)
        if pivot is None:
            return Fraction(0)
        if pivot != column:
            work[column], work[pivot] = work[pivot], work[column]
            result = -result
        value = work[column][column]
        result *= value
        for row in range(column + 1, size):
            multiplier = work[row][column] / value
            for j in range(column, size):
                work[row][j] -= multiplier * work[column][j]
    return result


def encode_fraction(value):
    value = rational(value)
    return [value.numerator, value.denominator]


def encode_vector(vector):
    return [encode_fraction(value) for value in vector]


def encode_matrix(matrix):
    return [encode_vector(row) for row in matrix]


def validate_operations(spec):
    require(type(spec) is dict, "source must be a JSON object")
    require(type(spec.get("elements")) is list and spec["elements"],
            "source.elements must be a nonempty array")
    require(all(type(label) is str for label in spec["elements"]),
            "element labels must be strings")
    require(len(set(spec["elements"])) == len(spec["elements"]),
            "element labels must be distinct")
    require(type(spec.get("operations")) is list, "source.operations must be an array")
    size = len(spec["elements"])
    names = set()
    for operation in spec["operations"]:
        require(type(operation) is dict and set(operation) == {"symbol", "arity", "table"},
                "operation must have exactly symbol, arity and table")
        require(type(operation["symbol"]) is str and operation["symbol"] not in names,
                "operation symbols must be distinct strings")
        names.add(operation["symbol"])
        arity = operation["arity"]
        require(type(arity) is int and arity >= 0, "arity must be a nonnegative integer")
        table = operation["table"]
        require(type(table) is list, "operation table must be an array")
        expected = 1
        for unused in range(arity):
            expected *= size
            if expected > len(table):
                break
        require(expected == len(table), "operation table has the wrong length")
        require(all(type(value) is int and 0 <= value < size for value in table),
                "operation output is not a valid element index")
    return size


def table_apply(operation, arguments, size):
    address = 0
    for value in arguments:
        address = address * size + value
    return operation["table"][address]


def universal_matrix_affine(spec):
    """Derive the initial rational affine algebra generated by the finite source.

    The origin is source index zero.  First impose all mixed-difference
    relations, then close their span under every input-slice linear map.
    Distinct source states have the same quotient coordinate exactly when
    every matrix-affine realization identifies them.
    """
    size = validate_operations(spec)
    width = size - 1
    points = [zero_vector(width)] + identity(width)
    operations = []
    initial_relations = []
    for source in spec["operations"]:
        arity = source["arity"]
        origin_tuple = (0,) * arity
        constant = points[table_apply(source, origin_tuple, size)]
        matrices = []
        for position in range(arity):
            columns = []
            for element in range(1, size):
                arguments = [0] * arity
                arguments[position] = element
                columns.append(subtract(points[table_apply(source, arguments, size)], constant))
            matrices.append(transpose(columns) if width else [])
        for arguments in itertools.product(range(size), repeat=arity):
            predicted = list(constant)
            for matrix, element in zip(matrices, arguments):
                predicted = add(predicted, matvec(matrix, points[element]))
            actual = points[table_apply(source, arguments, size)]
            initial_relations.append(subtract(actual, predicted))
        operations.append({"symbol": source["symbol"], "arity": arity,
                           "constant": list(constant), "matrices": matrices})

    kernel, pivots = rref(initial_relations, width)
    initial_rank = len(kernel)
    closure_rounds = 0
    linear_maps = [matrix for operation in operations for matrix in operation["matrices"]]
    while True:
        images = [matvec(matrix, relation) for matrix in linear_maps for relation in kernel]
        enlarged, new_pivots = rref(kernel + images, width)
        if len(enlarged) == len(kernel):
            kernel, pivots = enlarged, new_pivots
            break
        kernel, pivots = enlarged, new_pivots
        closure_rounds += 1
    free = [column for column in range(width) if column not in set(pivots)]
    dimension = len(free)

    def project(vector):
        reduced = list(vector)
        for row, pivot in zip(kernel, pivots):
            reduced = subtract(reduced, scale(reduced[pivot], row))
        return [reduced[column] for column in free]

    for relation in initial_relations:
        require(project(relation) == zero_vector(dimension), "a mixed relation survived quotienting")
    for matrix in linear_maps:
        for relation in kernel:
            require(project(matvec(matrix, relation)) == zero_vector(dimension),
                    "computed kernel is not stable under an input-slice map")

    quotient_points = [project(point) for point in points]
    native_operations = []
    checked = 0
    for source, operation in zip(spec["operations"], operations):
        matrices = []
        for matrix in operation["matrices"]:
            columns = []
            for column in free:
                basis_vector = zero_vector(width)
                basis_vector[column] = Fraction(1)
                columns.append(project(matvec(matrix, basis_vector)))
            matrices.append(transpose(columns) if dimension else [])
        constant = project(operation["constant"])
        for arguments in itertools.product(range(size), repeat=source["arity"]):
            result = list(constant)
            for matrix, element in zip(matrices, arguments):
                result = add(result, matvec(matrix, quotient_points[element]))
            expected = quotient_points[table_apply(source, arguments, size)]
            require(result == expected, "derived affine operation does not preserve the source table")
            checked += 1
        native_operations.append({"symbol": source["symbol"], "arity": source["arity"],
                                  "constant": constant, "matrices": matrices})
    collapse_pairs = [[a, b] for a in range(size) for b in range(a + 1, size)
                      if quotient_points[a] == quotient_points[b]]
    quotient_matrix = [zero_vector(width) for _ in free]
    for index, column in enumerate(free):
        quotient_matrix[index][column] = Fraction(1)
        for row, pivot in zip(kernel, pivots):
            quotient_matrix[index][pivot] = -row[column]
    return {"source_size": size, "dimension": dimension, "faithful": not collapse_pairs,
            "coordinates": quotient_points, "operations": native_operations,
            "kernel_rref": kernel, "kernel_pivots": pivots, "quotient_matrix": quotient_matrix,
            "initial_relation_rank": initial_rank, "closure_rounds": closure_rounds,
            "collapse_pairs": collapse_pairs, "verified_operation_tuples": checked}


def linear_certificate(spec, result):
    return {
        "schema": "q97.matrix_affine/1",
        "scope": "operation-only universal rational matrix-affine quotient; arbitrary matrices admitted",
        "source": spec,
        "source_sha256": hashlib.sha256(canonical(spec).encode("utf-8")).hexdigest(),
        "source_size": result["source_size"],
        "dimension": result["dimension"],
        "faithful": result["faithful"],
        "coordinates": [encode_vector(vector) for vector in result["coordinates"]],
        "native_operations": [
            {"symbol": operation["symbol"], "arity": operation["arity"],
             "constant": encode_vector(operation["constant"]),
             "matrices": [encode_matrix(matrix) for matrix in operation["matrices"]]}
            for operation in result["operations"]],
        "kernel_rref": encode_matrix(result["kernel_rref"]),
        "kernel_pivots": result["kernel_pivots"],
        "quotient_matrix": encode_matrix(result["quotient_matrix"]),
        "initial_relation_rank": result["initial_relation_rank"],
        "closure_rounds": result["closure_rounds"],
        "collapse_pairs": result["collapse_pairs"],
        "verified_operation_tuples": result["verified_operation_tuples"],
    }


def make_source(size, functions):
    return {"schema": "q97.spec/1", "elements": ["v" + str(i) for i in range(size)],
            "operations": [{"symbol": symbol, "arity": arity,
                            "table": [function(*arguments)
                                      for arguments in itertools.product(range(size), repeat=arity)]}
                           for symbol, arity, function in functions],
            "relations": [], "equations": []}


def householder(normal):
    normal = [rational(value) for value in normal]
    length = dot(normal, normal)
    require(length != 0, "a reflection normal must be nonzero")
    unit = identity(len(normal))
    return [[unit[i][j] - Fraction(2) * normal[i] * normal[j] / length
             for j in range(len(normal))] for i in range(len(normal))]


def gram_from_squared_distances(distances):
    size = len(distances)
    require(size > 0 and all(len(row) == size for row in distances), "invalid distance matrix")
    center = [[Fraction(int(i == j)) - Fraction(1, size) for j in range(size)]
              for i in range(size)]
    product = matmul(matmul(center, distances), center)
    return [scale(Fraction(-1, 2), row) for row in product]


def lattice_tables(size, less_equal):
    meet = []
    join = []
    for a, b in itertools.product(range(size), repeat=2):
        lower = [x for x in range(size) if less_equal(x, a) and less_equal(x, b)]
        upper = [x for x in range(size) if less_equal(a, x) and less_equal(b, x)]
        greatest = [x for x in lower if all(less_equal(y, x) for y in lower)]
        least = [x for x in upper if all(less_equal(x, y) for y in upper)]
        require(len(greatest) == 1 and len(least) == 1, "specified order is not a lattice")
        meet.append(greatest[0])
        join.append(least[0])
    return meet, join


def distributivity_witness(size, meet, join):
    for x, y, z in itertools.product(range(size), repeat=3):
        left = meet[x * size + join[y * size + z]]
        right = join[meet[x * size + y] * size + meet[x * size + z]]
        if left != right:
            return {"tuple": [x, y, z], "left": left, "right": right}
    return None


def gf4_multiply(first, second):
    result = 0
    for unused in range(2):
        if second & 1:
            result ^= first
        second >>= 1
        first <<= 1
        if first & 4:
            first ^= 7
    return result


def run_checks():
    records = []
    matrix_cases = [
        ("rectangular", make_source(4, [("qA", 2, lambda a, b: 2 * (a // 2) + b % 2)]), True, 2),
        ("matrix_nonmedial", make_source(4, [("qB", 2, lambda a, b: 2 * (a % 2) + b // 2)]), True, 2),
        ("NAND", make_source(2, [("qC", 2, lambda a, b: 1 - a * b)]), False, 0),
        ("F3_midpoint", make_source(3, [("qD", 2, lambda a, b: 2 * (a + b) % 3)]), False, 0),
        ("three_state_reflection", make_source(3, [("qE", 1, lambda a: 2 - a)]), True, 2),
        ("singleton_nullary", make_source(1, [("qF", 0, lambda: 0)]), True, 0),
        ("operator_stable_closure", make_source(4, [
            ("qG", 2, lambda a, b: 2 * (a // 2) + b % 2),
            ("qH", 1, lambda a: 0 if a == 3 else a)]), False, 0),
    ]
    linear_results = {}
    for name, spec, expected_faithful, expected_dimension in matrix_cases:
        result = universal_matrix_affine(spec)
        require(result["faithful"] == expected_faithful, name + " has wrong affine faithfulness")
        require(result["dimension"] == expected_dimension, name + " has wrong quotient dimension")
        linear_results[name] = result
        records.append({"check": "matrix_affine_" + name, "dimension": result["dimension"],
                        "faithful": result["faithful"], "collapse_pairs": result["collapse_pairs"],
                        "initial_relation_rank": result["initial_relation_rank"],
                        "closure_rounds": result["closure_rounds"],
                        "verified_operation_tuples": result["verified_operation_tuples"]})

    closure_case = linear_results["operator_stable_closure"]
    require(closure_case["initial_relation_rank"] == 1 and closure_case["closure_rounds"] > 0,
            "the closure regression must require a strict enlargement beyond mixed differences")

    # Natural reindexing must preserve faithfulness and universal dimension.
    base_spec = matrix_cases[1][1]
    for permutation in itertools.permutations(range(4)):
        inverse = [permutation.index(i) for i in range(4)]
        old_operation = base_spec["operations"][0]
        renamed = make_source(4, [("opaque", 2, lambda a, b, p=permutation, inv=inverse:
                                   p[table_apply(old_operation, (inv[a], inv[b]), 4)])])
        result = universal_matrix_affine(renamed)
        require(result["faithful"] and result["dimension"] == 2,
                "universal matrix-affine quotient changed under source reindexing")
    records.append({"check": "matrix_affine_reindexing", "permutations": 24})

    matrices = linear_results["matrix_nonmedial"]["operations"][0]["matrices"]
    require(matmul(matrices[0], matrices[1]) != matmul(matrices[1], matrices[0]),
            "nonmedial affine example unexpectedly has commuting input maps")
    splice = lambda a, b: 2 * (a % 2) + b // 2
    a, b, c, d = 0, 2, 0, 0
    left = splice(splice(a, b), splice(c, d))
    right = splice(splice(a, c), splice(b, d))
    require((left, right) == (2, 0), "incorrect finite medial counterexample")
    records.append({"check": "matrix_affine_not_scalar_medial", "witness": [a, b, c, d],
                    "left": left, "right": right})

    # Three distinct normal LINES, not three oriented normal vectors.
    normals = [[Fraction(x) for x in row] for row in ((1, -1, 0), (0, 1, -1), (1, 0, -1))]
    reflections = [householder(normal) for normal in normals]
    line_table = []
    for first, matrix in enumerate(reflections):
        require(matmul(transpose(matrix), matrix) == identity(3), "Householder map is not orthogonal")
        require(matmul(matrix, matrix) == identity(3), "Householder map is not involutive")
        require(rank(matrix_subtract(identity(3), matrix)) == 1, "Householder map is not a hyperplane reflection")
        require(determinant(matrix) == -1, "Householder determinant is wrong")
        for second, normal in enumerate(normals):
            transformed = matvec(matrix, normal)
            matches = [index for index, candidate in enumerate(normals)
                       if transformed == candidate or transformed == scale(-1, candidate)]
            require(matches == [(2 * first - second) % 3], "normal-line R3 table mismatch")
            line_table.append(matches[0])
    for x, y, z in itertools.product(range(3), repeat=3):
        operation = lambda a, b: line_table[3 * a + b]
        require(operation(x, operation(y, z)) == operation(operation(x, y), operation(x, z)),
                "normal-line R3 is not left self-distributive")
    records.append({"check": "rational_Householder_normal_lines_R3", "dimension": 3,
                    "table": line_table, "reflection_matrices": [encode_matrix(m) for m in reflections]})

    tetrahedral = lambda x, y: gf4_multiply(3, x) ^ gf4_multiply(2, y)
    require(all(tetrahedral(x, x) == x for x in range(4)), "F4 operation is not idempotent")
    for x, y, z in itertools.product(range(4), repeat=3):
        require(tetrahedral(x, tetrahedral(y, z)) == tetrahedral(tetrahedral(x, y), tetrahedral(x, z)),
                "F4 operation is not left self-distributive")
    failure = tetrahedral(0, tetrahedral(0, 1))
    require(failure == 3 and failure != 1, "F4 non-involutivity witness is incorrect")
    records.append({"check": "F4_tetrahedral_left_noninvolutivity", "witness": [0, 1],
                    "left": failure, "right": 1})

    fano_points = [[Fraction((value >> shift) & 1) for shift in (2, 1, 0)]
                   for value in range(1, 8)]
    fano_lines = [list(indices) for indices in itertools.combinations(range(7), 3)
                  if determinant([fano_points[i] for i in indices]).numerator % 2 == 0]
    require(len(fano_lines) == 7, "F2 projective plane must have seven three-point lines")
    minor = determinant([[1, 1, 0], [1, 0, 1], [0, 1, 1]])
    require(minor == -2 and minor.numerator % 2 == 0, "Fano forcing-frame minor is wrong")
    records.append({"check": "Fano_forcing_frame_minor", "determinant_Q": encode_fraction(minor),
                    "determinant_mod_2": 0, "F2_line_count": len(fano_lines),
                    "scope": "normalized-frame determinant; the projective forcing proof is in PROOFS.md"})

    triangle_distances = [[Fraction((i - j) ** 2) for j in range(3)] for i in range(3)]
    triangle_gram = gram_from_squared_distances(triangle_distances)
    centered_points = [Fraction(-1), Fraction(0), Fraction(1)]
    require(triangle_gram == [[x * y for y in centered_points] for x in centered_points],
            "collinear triangle Gram factor is wrong")
    require(rank(triangle_gram) == 1, "collinear triangle Gram rank is wrong")
    records.append({"check": "squared_distance_Gram_collinear_triangle", "rank": 1,
                    "factor": encode_vector(centered_points)})
    cycle_distances = [[Fraction(min((i - j) % 4, (j - i) % 4) ** 2) for j in range(4)]
                       for i in range(4)]
    cycle_gram = gram_from_squared_distances(cycle_distances)
    negative_vector = [Fraction(value) for value in (1, -1, 1, -1)]
    negative_value = dot(negative_vector, matvec(cycle_gram, negative_vector))
    require(sum(negative_vector) == 0 and negative_value == -4, "four-cycle Gram obstruction is wrong")
    records.append({"check": "four_cycle_nonEuclidean_metric", "negative_vector": encode_vector(negative_vector),
                    "quadratic_value": encode_fraction(negative_value)})

    kernels = []
    hom_counts = []
    for modulus in (2, 3):
        homomorphisms = []
        for mapping in itertools.product(range(modulus), repeat=6):
            if mapping[0] == 0 and all(mapping[(a + b) % 6] == (mapping[a] + mapping[b]) % modulus
                                       for a, b in itertools.product(range(6), repeat=2)):
                homomorphisms.append(mapping)
        require(len(homomorphisms) == modulus, "wrong number of C6 characters")
        kernel = {(a, b) for a, b in itertools.product(range(6), repeat=2)
                  if all(mapping[a] == mapping[b] for mapping in homomorphisms)}
        require(any(a != b for a, b in kernel), "pure-family C6 kernel should be nontrivial")
        kernels.append(kernel)
        hom_counts.append(len(homomorphisms))
    intersection = kernels[0] & kernels[1]
    require(intersection == {(a, a) for a in range(6)}, "combined C6 kernels must separate every pair")
    coordinates = [(a % 2, a % 3) for a in range(6)]
    require(len(set(coordinates)) == 6, "C6 product map is not injective")
    for a, b in itertools.product(range(6), repeat=2):
        require(coordinates[(a + b) % 6] == ((coordinates[a][0] + coordinates[b][0]) % 2,
                                            (coordinates[a][1] + coordinates[b][1]) % 3),
                "C6 product map fails to preserve composition")
    records.append({"check": "C6_product_separation", "homomorphism_counts": hom_counts,
                    "pure_kernel_sizes": [len(kernel) for kernel in kernels],
                    "combined_kernel_size": len(intersection)})

    for truth in ((1, 1, 1, 0), (1, 0, 0, 0)):
        literal_tables = {(0, 0, 0, 0), (1, 1, 1, 1), (0, 0, 1, 1),
                          (1, 1, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0)}
        require(truth not in literal_tables, "NAND/NOR unexpectedly literal")
        require(truth[0] > truth[3], "NAND/NOR monotonicity witness is wrong")
        require((truth[0] ^ truth[1] ^ truth[2] ^ truth[3]) == 1, "NAND/NOR parity obstruction is wrong")
    for x, y in itertools.product(range(2), repeat=2):
        require(1 - min(x, y) == 1 - x * y, "mixed affine/order NAND formula is wrong")
    records.append({"check": "relative_NAND_obstruction_and_mixed_realization",
                    "onto_induced_tables": [[1, 1, 1, 0], [1, 0, 0, 0]],
                    "mixed_formula": "1-min(x,y)", "Boolean_tuples": 4})

    lattice_orders = [
        ("M3", lambda a, b: a == b or a == 0 or b == 4),
        ("N5", lambda a, b: a == b or a == 0 or b == 4 or (a, b) == (1, 2)),
    ]
    for name, order in lattice_orders:
        meet, join = lattice_tables(5, order)
        witness = distributivity_witness(5, meet, join)
        require(witness is not None, name + " should fail distributivity")
        records.append({"check": name + "_distributivity_obstruction", "witness": witness})

    real_coordinates = [Fraction(-1), Fraction(0), Fraction(1)]
    require(all(real_coordinates[2 - a] == -real_coordinates[a] for a in range(3)),
            "three-state scalar reflection is wrong")
    Boolean_homomorphisms = []
    for mapping in itertools.product(range(2), repeat=3):
        if len(set(mapping)) != 2:
            continue
        induced = [None, None]
        for a in range(3):
            output = mapping[2 - a]
            if induced[mapping[a]] not in (None, output):
                break
            induced[mapping[a]] = output
        else:
            Boolean_homomorphisms.append(mapping)
    require(Boolean_homomorphisms and all(h[0] == h[2] for h in Boolean_homomorphisms),
            "fixed-midpoint reflection must collapse its exchanged pair in every Boolean quotient")
    records.append({"check": "three_state_reflection_exceeds_Boolean_profiles",
                    "rational_coordinates": encode_vector(real_coordinates),
                    "Boolean_homomorphisms": [list(h) for h in Boolean_homomorphisms],
                    "unseparated_pair": [0, 2]})

    points = [[Fraction(a // 2), Fraction(a % 2)] for a in range(4)]
    first_projection = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)]]
    second_projection = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(1)]]
    require(matmul(first_projection, second_projection) == matmul(second_projection, first_projection),
            "coordinate orthogonal projections must commute")
    for a in range(4):
        require(matvec(first_projection, points[a]) == points[2 * (a // 2)], "first projection map is wrong")
        require(matvec(second_projection, points[a]) == points[a % 2], "second projection map is wrong")
    p, q = [0, 1, 1], [0, 0, 2]
    require(all(p[p[a]] == p[a] and q[q[a]] == q[a] for a in range(3)), "negative maps must be idempotent")
    require(p[q[2]] == 1 and q[p[2]] == 0, "idempotent noncommutation witness is wrong")
    diagonal_projection = [[Fraction(1, 2), Fraction(1, 2)], [Fraction(1, 2), Fraction(1, 2)]]
    contraction = matmul(matmul(first_projection, diagonal_projection), first_projection)
    require(contraction == [[Fraction(1, 2), Fraction(0)], [Fraction(0), Fraction(0)]],
            "projection contraction is wrong")
    records.append({"check": "commuting_vs_noncommuting_linear_orthogonal_projections",
                    "negative_unary_maps": [p, q], "noncommutation_witness": [2, 1, 0],
                    "PQP": encode_matrix(contraction)})

    swap01 = [[Fraction(0), Fraction(1), Fraction(0)],
              [Fraction(1), Fraction(0), Fraction(0)],
              [Fraction(0), Fraction(0), Fraction(1)]]
    swap12 = [[Fraction(1), Fraction(0), Fraction(0)],
              [Fraction(0), Fraction(0), Fraction(1)],
              [Fraction(0), Fraction(1), Fraction(0)]]
    for reflection in (swap01, swap12):
        require(matmul(reflection, reflection) == identity(3) and determinant(reflection) == -1,
                "coordinate swap must be a hyperplane reflection")
    rotation = matmul(swap12, swap01)
    require(rotation != identity(3) and matmul(rotation, rotation) != identity(3)
            and matmul(matmul(rotation, rotation), rotation) == identity(3),
            "product of two reflections must have order three in this example")
    records.append({"check": "reflection_clone_has_odd_torsion", "order": 3,
                    "rotation": encode_matrix(rotation)})

    return {"ok": True, "scope": "companion theorem checks, not the main certificate verifier",
            "check_groups": len(records), "records": records}


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--linear", metavar="SPEC.json",
                        help="derive the operation-only universal rational matrix-affine quotient")
    options = parser.parse_args(arguments)
    try:
        if options.linear:
            source = read_json(options.linear)
            result = linear_certificate(source, universal_matrix_affine(source))
        else:
            result = run_checks()
        print(canonical(result))
        return 0
    except (CheckError, OSError, UnicodeError, RecursionError, ValueError) as error:
        print(canonical({"ok": False, "error": str(error)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
