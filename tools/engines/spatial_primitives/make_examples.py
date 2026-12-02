#!/usr/bin/env python3
"""Generate the known benchmarks and independent exact arithmetic vectors."""
import argparse
import json
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def operation_table(elements, operation):
    index = {element: i for i, element in enumerate(elements)}
    require(len(index) == len(elements), "duplicate algebra element")
    result = []
    for x in elements:
        row = []
        for y in elements:
            value = operation(x, y)
            require(value in index, "mathematical operation is not closed")
            row.append(index[value])
        result.append(row)
    return {"type": "algebra", "size": len(elements), "op": result}


def target(primitive, field, **parameters):
    return {"primitive": primitive, "field": field, **parameters}


def case(identifier, description, instance, geometry, expected, coordinates=None):
    request = {"schema": "q92.request/1", "instance": instance, "target": geometry}
    if coordinates is not None:
        request["hint"] = {
            "kind": "realization", "coordinates": coordinates, "parameters": {}
        }
    return {"id": identifier, "description": description,
            "request": request, "expected": expected}


def world(cases):
    require(len({item["id"] for item in cases}) == len(cases), "duplicate case ID")
    return {"schema": "q92.world/1", "cases": cases}


def scalar(field, coefficients=None):
    return target("scalar_affine", field, coefficients=coefficients)


def matrix(field, commuting):
    return target("matrix_affine", field, commuting=commuting)


def transposition_quandle(degree):
    pairs = list(combinations(range(degree), 2))

    def conjugate(left, right):
        def swap(i):
            if i == left[0]:
                return left[1]
            if i == left[1]:
                return left[0]
            return i
        return tuple(sorted(swap(i) for i in right))

    return pairs, operation_table(pairs, conjugate)


def gf4_multiply(a, b):
    """Multiply binary polynomials modulo t^2+t+1."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 4:
            a ^= 7
    return result


def make_world1():
    cases = []
    midpoint = operation_table(list(range(3)), lambda x, y: (2 * x + 2 * y) % 3)
    cases.extend([
        case("midpoint_f3_fixed", "Three-element midpoint over F3 with fixed coefficients.",
             midpoint, scalar(3, [2, 2]), "realizable"),
        case("midpoint_f3_unrestricted", "The same algebra with synthesized F3 scalar coefficients.",
             midpoint, scalar(3), "realizable"),
        case("midpoint_q_fixed", "Finite nontrivial midpoint closure over Q is impossible.",
             midpoint, scalar("Q", ["1/2", "1/2"]), "impossible"),
        case("midpoint_q_unrestricted", "The F3 midpoint algebra has no rational scalar-affine realization.",
             midpoint, scalar("Q"), "impossible"),
    ])
    group = list(permutations(range(3)))
    s3 = operation_table(group, lambda p, q: tuple(p[q[i]] for i in range(3)))
    cases.extend([
        case("s3_scalar_q", "Permutation composition in S3 violates mediality.",
             s3, scalar("Q"), "impossible"),
        case("s3_scalar_f3", "The same mediality obstruction is independent of characteristic.",
             s3, scalar(3), "impossible"),
        case("s3_general_matrix_q", "A nonabelian group is impossible even for unrestricted rational matrix-affine maps.",
             s3, matrix("Q", False), "impossible"),
        case("s3_general_matrix_f3", "The nonabelian group obstruction also applies over F3.",
             s3, matrix(3, False), "impossible"),
    ])
    pairs = list(product(range(2), repeat=2))
    rectangular = operation_table(pairs, lambda x, y: (x[0], y[1]))
    cases.extend([
        case("rectangular_scalar_q", "The four-element rectangular band needs different coordinate projections.",
             rectangular, scalar("Q"), "impossible"),
        case("rectangular_scalar_f3", "Scalar coefficients over F3 still cannot separate both rectangular factors.",
             rectangular, scalar(3), "impossible"),
        case("rectangular_commuting_q", "Complementary rational coordinate projections commute.",
             rectangular, matrix("Q", True), "realizable"),
        case("rectangular_commuting_f3", "The same complementary projections work over F3.",
             rectangular, matrix(3, True), "realizable"),
    ])
    invertible_mix = operation_table(
        pairs, lambda x, y: ((x[0] + x[1] + y[0]) % 2,
                            (x[1] + y[0] + y[1]) % 2))
    cases.extend([
        case("invertible_mix_general_f2", "A=[[1,1],[0,1]], B=[[1,0],[1,1]] are invertible and do not commute over F2.",
             invertible_mix, matrix(2, False), "realizable"),
        case("invertible_mix_commuting_f2", "The same four-element table violates mediality.",
             invertible_mix, matrix(2, True), "impossible"),
        case("invertible_mix_scalar_f2", "Its mediality failure also excludes every scalar-affine realization.",
             invertible_mix, scalar(2), "impossible"),
    ])
    coordinate_mix = operation_table(pairs, lambda x, y: (x[1], y[0]))
    cases.extend([
        case("coordinate_mix_general_q", "The map ((a,b),(c,d)) to (b,c) uses noncommuting rational matrices.",
             coordinate_mix, matrix("Q", False), "realizable"),
        case("coordinate_mix_commuting_q", "The coordinate-mixing table violates mediality over every characteristic.",
             coordinate_mix, matrix("Q", True), "impossible"),
    ])
    cycle = operation_table(list(range(3)), lambda x, y: (x + 1) % 3)
    cases.extend([
        case("cycle3_commuting_matrix_q", "A rational matrix acts as a three-cycle and the second input is ignored.",
             cycle, matrix("Q", True), "realizable"),
        case("cycle3_scalar_q", "A nontrivial rational scalar map cannot permute a finite set in a three-cycle.",
             cycle, scalar("Q"), "impossible"),
        case("cycle3_scalar_f3", "Translation by one realizes the same cycle over F3.",
             cycle, scalar(3, [1, 0]), "realizable"),
        case("cycle3_scalar_f2", "This medial table fails every one of the four F2 scalar coefficient pairs.",
             cycle, scalar(2), "impossible"),
    ])
    r5 = operation_table(list(range(5)), lambda x, y: (2 * x - y) % 5)
    cases.extend([
        case("r5_point_f5", "The five-element dihedral quandle is modular point reflection over F5.",
             r5, target("point_reflection", 5), "realizable"),
        case("r5_point_q", "A nontrivial finite rational set cannot be closed under point reflection.",
             r5, target("point_reflection", "Q"), "impossible"),
        case("r5_point_f3", "The implicit point-reflection coefficients force a collision over the wrong prime field.",
             r5, target("point_reflection", 3), "impossible"),
    ])
    b2 = operation_table(list(range(4)), lambda x, y: (2 * x - y) % 4)
    cases.append(case(
        "b2_hyperplanes_q2", "Four B2 normal lines in Q2 realize the dihedral reflection table.",
        b2, target("hyperplane_reflection", "Q"), "realizable",
        [[1, 0], [1, 1], [0, 1], [1, -1]]))
    a2_pairs, a2 = transposition_quandle(3)
    a2_normals = [[(1 if k == i else -1 if k == j else 0) for k in range(3)]
                  for i, j in a2_pairs]
    cases.append(case(
        "a2_hyperplanes_q3", "Conjugation of the three S3 transpositions on rational A2 roots in Q3.",
        a2, target("hyperplane_reflection", "Q"), "realizable", a2_normals))
    a3_pairs, a3 = transposition_quandle(4)
    tetrahedron = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    a3_normals = [[(tetrahedron[i][k] - tetrahedron[j][k]) // 2 for k in range(3)]
                  for i, j in a3_pairs]
    cases.append(case(
        "a3_hyperplanes_q3", "Six S4 transpositions act on rational tetrahedral edge-normal lines in Q3.",
        a3, target("hyperplane_reflection", "Q"), "realizable", a3_normals))
    tetrahedral = operation_table(
        list(range(4)), lambda x, y: gf4_multiply(3, x) ^ gf4_multiply(2, y))
    cases.extend([
        case("tetrahedral_hyperplanes_q", "The F4 Alexander quandle has left translations of order three, violating involutivity.",
             tetrahedral, target("hyperplane_reflection", "Q"), "impossible"),
        case("tetrahedral_commuting_matrix_f2", "Multiplication by t and 1-t in F4 becomes commuting F2 matrices.",
             tetrahedral, matrix(2, True), "realizable"),
    ])
    return world(cases)


def lattice_from_order(elements, leq):
    n = len(elements)
    meet, join = [], []
    for a in elements:
        lower_row, upper_row = [], []
        for b in elements:
            lower = [i for i, c in enumerate(elements) if leq(c, a) and leq(c, b)]
            upper = [i for i, c in enumerate(elements) if leq(a, c) and leq(b, c)]
            greatest = [i for i in lower if all(leq(elements[j], elements[i]) for j in lower)]
            least = [i for i in upper if all(leq(elements[i], elements[j]) for j in upper)]
            require(len(greatest) == len(least) == 1, "order is not a lattice")
            lower_row.append(greatest[0])
            upper_row.append(least[0])
        meet.append(lower_row)
        join.append(upper_row)
    return {"type": "lattice", "size": n, "meet": meet, "join": join}


def order_from_covers(n, covers):
    relation = {(i, i) for i in range(n)} | set(covers)
    for middle in range(n):
        for a in range(n):
            for b in range(n):
                if (a, middle) in relation and (middle, b) in relation:
                    relation.add((a, b))
    return relation


def make_world2():
    product_leq = lambda a, b: all(x <= y for x, y in zip(a, b))
    b3 = lattice_from_order(list(product(range(2), repeat=3)), product_leq)
    c3c2 = lattice_from_order(list(product(range(3), range(2))), product_leq)
    singleton = lattice_from_order([0], lambda a, b: a <= b)
    m3_order = order_from_covers(5, [(0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (3, 4)])
    n5_order = order_from_covers(5, [(0, 1), (1, 2), (2, 4), (0, 3), (3, 4)])
    m3 = lattice_from_order(list(range(5)), lambda a, b: (a, b) in m3_order)
    n5 = lattice_from_order(list(range(5)), lambda a, b: (a, b) in n5_order)
    m3c2 = lattice_from_order(
        list(product(range(5), range(2))),
        lambda a, b: (a[0], b[0]) in m3_order and a[1] <= b[1])
    geometry = target("minmax", "Q")
    return world([
        case("boolean_b3", "The Boolean lattice on three generators has minimum positive min/max dimension three.",
             b3, geometry, "realizable"),
        case("chain3_times_chain2", "The six-element chain product has minimum positive min/max dimension two.",
             c3c2, geometry, "realizable"),
        case("singleton", "The singleton uses dimension one under the positive-dimension convention.",
             singleton, geometry, "realizable"),
        case("diamond_m3", "The five-element diamond is nondistributive.",
             m3, geometry, "impossible"),
        case("pentagon_n5", "The five-element pentagon is nondistributive and nonmodular.",
             n5, geometry, "impossible"),
        case("diamond_times_chain2", "A larger lattice has an M3 sublattice and is impossible in every min/max dimension.",
             m3c2, geometry, "impossible"),
    ])


def determinant_value(x, y, z):
    return (x[0] * (y[1] * z[2] - y[2] * z[1])
            - x[1] * (y[0] * z[2] - y[2] * z[0])
            + x[2] * (y[0] * z[1] - y[1] * z[0]))


def incidence_from_coordinates(points, prime=None):
    def zero(triple):
        value = determinant_value(*(points[i] for i in triple))
        return value % prime == 0 if prime else value == 0
    return {"type": "incidence", "size": len(points),
            "collinear": [list(t) for t in combinations(range(len(points)), 3) if zero(t)]}


def make_world3():
    pappus_points = [[0, 1, 0], [1, 1, 0], [3, 1, 0], [0, 0, 1],
                    [2, 0, 1], [5, 0, 1], [2, 2, 1], [15, 5, 3], [13, 3, 2]]
    desargues_points = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [2, 1, 1],
                       [1, 3, 1], [1, 1, 4], [1, 1, 1],
                       [1, -2, 0], [1, 0, -3], [0, 2, -3]]
    pappus_zero = [[0, 1, 2], [0, 4, 6], [0, 5, 7], [1, 3, 6], [1, 5, 8],
                  [2, 3, 7], [2, 4, 8], [3, 4, 5], [6, 7, 8]]
    desargues_zero = [[0, 1, 7], [0, 2, 8], [0, 3, 6], [1, 2, 9], [1, 4, 6],
                     [2, 5, 6], [3, 4, 7], [3, 5, 8], [4, 5, 9], [7, 8, 9]]
    pappus = {"type": "incidence", "size": 9, "collinear": pappus_zero}
    desargues = {"type": "incidence", "size": 10, "collinear": desargues_zero}
    require(incidence_from_coordinates(pappus_points) == pappus, "Pappus coordinate audit")
    require(incidence_from_coordinates(desargues_points) == desargues, "Desargues coordinate audit")
    binary_points = [(1, 0, 0), (0, 1, 0), (0, 0, 1),
                     (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    fano = {"type": "incidence", "size": 7,
            "collinear": [list(t) for t in combinations(range(7), 3)
                          if all((binary_points[t[0]][j] ^ binary_points[t[1]][j]
                                  ^ binary_points[t[2]][j]) == 0 for j in range(3))]}
    non_pappus = {"type": "incidence", "size": 9,
                  "collinear": [t for t in pappus_zero if t != [6, 7, 8]]}
    generic_points = [[1, t, t * t] for t in range(5)]
    generic = {"type": "incidence", "size": 5, "collinear": []}
    require(incidence_from_coordinates(generic_points) == generic, "Vandermonde coordinate audit")
    return world([
        case("pappus_q", "Nine rational projective points with all 84 triple truth values exact.",
             pappus, target("incidence", "Q"), "realizable", pappus_points),
        case("desargues_q", "Ten rational projective points with all 120 triple truth values exact.",
             desargues, target("incidence", "Q"), "realizable", desargues_points),
        case("fano_f2", "The Fano relation table is synthesized over F2 without a coordinate hint.",
             fano, target("incidence", 2), "realizable"),
        case("fano_q", "The complete Fano pattern forces characteristic two and excludes Q.",
             fano, target("incidence", "Q"), "impossible"),
        case("fano_f3", "The same Fano characteristic certificate excludes F3.",
             fano, target("incidence", 3), "impossible"),
        case("non_pappus_q", "Eight Pappus premise triples and a noncollinear conclusion contradict Pappus over Q.",
             non_pappus, target("incidence", "Q"), "impossible"),
        case("non_pappus_f2", "The Non-Pappus implication is impossible over every commutative field, including F2.",
             non_pappus, target("incidence", 2), "impossible"),
        case("generic5_q_without_hint", "A rational five-point general-position table returns unknown without an applicable synthesis method.",
             generic, target("incidence", "Q"), "unknown"),
        case("generic5_q_with_hint", "The same table has a verified rational Vandermonde coordinate witness.",
             generic, target("incidence", "Q"), "realizable", generic_points),
        case("generic5_f2", "Five points with no collinear triple do not exist in the seven-point F2 projective plane.",
             generic, target("incidence", 2), "impossible"),
    ])


def arithmetic_vector(name, field, operation, x, y, parameters=None, z=None):
    parameters = {} if parameters is None else parameters

    def read(a):
        if field == "Q":
            return Fraction(a)
        require(type(a) is int, "prime-field vector inputs must be integers")
        return a % field

    def reduce_value(a):
        return a if field == "Q" else a % field

    def divide(a, b):
        require(b != 0, "zero arithmetic-vector denominator")
        return a / b if field == "Q" else a * pow(b, -1, field) % field

    def vector(values):
        return [read(a) for a in values]

    def canonical(a):
        return str(reduce_value(a))

    u, v = vector(x), vector(y)
    require(len(u) == len(v), "vector length mismatch")
    if operation == "scalar_affine":
        alpha, beta, c = read(parameters["alpha"]), read(parameters["beta"]), vector(parameters["c"])
        value = [reduce_value(alpha * a + beta * b + d) for a, b, d in zip(u, v, c)]
    elif operation == "matrix_affine":
        aa = [vector(row) for row in parameters["A"]]
        bb = [vector(row) for row in parameters["B"]]
        c = vector(parameters["c"])
        value = [reduce_value(sum(a * b for a, b in zip(row_a, u))
                              + sum(a * b for a, b in zip(row_b, v)) + d)
                 for row_a, row_b, d in zip(aa, bb, c)]
    elif operation == "point_reflection":
        value = [reduce_value(2 * a - b) for a, b in zip(u, v)]
    elif operation == "hyperplane_reflection":
        require(field != 2, "reflection vector requires odd characteristic")
        norm = reduce_value(sum(a * a for a in u))
        factor = divide(reduce_value(2 * sum(a * b for a, b in zip(u, v))), norm)
        reflected = [reduce_value(b - factor * a) for a, b in zip(u, v)]
        pivot = next((a for a in reflected if a != 0), None)
        require(pivot is not None, "zero reflected line")
        value = [divide(a, pivot) for a in reflected]
    elif operation in ("min", "max"):
        require(field == "Q", "coordinate order is only defined over Q")
        choose = min if operation == "min" else max
        value = [choose(a, b) for a, b in zip(u, v)]
    elif operation == "determinant":
        require(z is not None and len(u) == 3, "determinant needs three length-three vectors")
        value = reduce_value(determinant_value(u, v, vector(z)))
    else:
        raise ValueError("unknown arithmetic-vector operation")
    record = {"name": name, "field": field, "operation": operation,
              "x": x, "y": y, "parameters": parameters,
              "expected": [canonical(a) for a in value] if type(value) is list else canonical(value)}
    if z is not None:
        record["z"] = z
    return record


def make_node_vectors():
    vectors = []

    def emit(name, field, operation, x, y, parameters=None, z=None):
        vectors.append(arithmetic_vector(name, field, operation, x, y, parameters, z))

    scalar_q = [
        (["1/2", "-2/3"], ["5/7", "3/4"], {"alpha": "2/5", "beta": "-3/7", "c": ["1/11", "-2/13"]}),
        ([-3, 0, 7], [2, -5, -11], {"alpha": -2, "beta": 3, "c": [1, -4, 9]}),
        (["9007199254740993"], ["9007199254740991"], {"alpha": 1, "beta": -1, "c": ["1/3"]}),
        (["-11/6", "5/9"], ["7/15", "-13/10"], {"alpha": 0, "beta": "-5/2", "c": ["2/7", "9/14"]}),
        ([0, "4/3"], ["-5/6", 0], {"alpha": "3/4", "beta": "1/2", "c": ["5/12", -1]}),
    ]
    for i, (x, y, parameters) in enumerate(scalar_q):
        emit("scalar_q_" + str(i), "Q", "scalar_affine", x, y, parameters)
    for prime in (2, 3, 5, 7):
        for j in range(4):
            emit("scalar_f" + str(prime) + "_" + str(j), prime, "scalar_affine",
                 [-2 * prime + j, prime + 1 - j], [3 * prime - 2 * j, -prime - 3 + j],
                 {"alpha": prime + j, "beta": -prime - j - 1, "c": [j - prime, prime + 2]})
    matrix_q = [
        (["1/2", "-2/3"], ["3/5", "7/11"],
         {"A": [["1/3", "-2/5"], [3, "4/7"]],
          "B": [[-1, "5/2"], ["-3/8", 2]], "c": ["1/13", "-2/17"]}),
        ([2, -3], [5, 7], {"A": [[0, 1], [0, 0]], "B": [[0, 0], [1, 0]], "c": [0, 0]}),
        ([1, 2, 3], [-4, 5, -6],
         {"A": [[1, 2, 0], [0, -1, 3], [4, 0, 1]],
          "B": [[0, 1, -2], [3, 0, 1], [0, -4, 2]], "c": ["1/2", "-1/3", "1/5"]}),
        (["9007199254740993", 1], [2, "-9007199254740993"],
         {"A": [[1, 0], [1, -1]], "B": [[0, 1], [-1, 0]], "c": [0, 1]}),
        (["-7/9"], ["11/13"], {"A": [["5/6"]], "B": [["-3/4"]], "c": ["2/15"]}),
    ]
    for i, (x, y, parameters) in enumerate(matrix_q):
        emit("matrix_q_" + str(i), "Q", "matrix_affine", x, y, parameters)
    for prime in (2, 3, 5, 7):
        for j in range(2):
            emit("matrix_f" + str(prime) + "_" + str(j), prime, "matrix_affine",
                 [-prime - j, 2 * prime + 1], [prime + 2, -3 * prime + j],
                 {"A": [[prime + 1, -1 - j], [2 + j, prime]],
                  "B": [[-2, prime + j], [1, 3 - prime]], "c": [-prime + 1, prime + j]})
    point_inputs = [
        (["1/2", "-2/3"], ["5/7", "3/4"]),
        ([-3, 0, 7], [2, -5, -11]),
        (["9007199254740993"], ["9007199254740991"]),
        (["-7/9", "11/13", "-17/19"], ["2/5", "-3/7", "5/11"]),
    ]
    for i, (x, y) in enumerate(point_inputs):
        emit("point_q_" + str(i), "Q", "point_reflection", x, y)
    for prime in (2, 3, 5, 7):
        emit("point_f" + str(prime), prime, "point_reflection",
             [-prime - 1, 2 * prime + 2], [3 * prime - 2, -2 * prime - 3])
    normal_inputs = [
        ([1, 0], [2, 3]),
        ([1, 1], [1, 0]),
        ([0, 1, 0], [0, 3, 0]),
        (["1/2", "-2/3", "3/4"], ["2/7", "5/6", "-4/9"]),
        ([1, -1, 0], [1, 0, -1]),
        ([0, 0, -3], ["4/9", "1/3", "2/7"]),
    ]
    for i, (x, y) in enumerate(normal_inputs):
        emit("hyperplane_q_" + str(i), "Q", "hyperplane_reflection", x, y)
    for prime in (3, 5, 7):
        emit("hyperplane_f" + str(prime) + "_0", prime, "hyperplane_reflection",
             [prime + 1, 1], [-prime + 1, 2 * prime + 2])
        emit("hyperplane_f" + str(prime) + "_1", prime, "hyperplane_reflection",
             [0, -prime - 1, 0], [prime + 1, -2 * prime - 2, prime + 3])
    order_inputs = [
        (["-2/3", "5/7", 0], ["-3/4", "2/3", 1]),
        ([-5, -2, 7], [-5, 3, 6]),
        (["9007199254740993", "-9007199254740993"],
         ["9007199254740992", "-9007199254740992"]),
        (["-11/13", "17/19"], ["-22/26", "34/38"]),
    ]
    for operation in ("min", "max"):
        for i, (x, y) in enumerate(order_inputs):
            emit(operation + "_q_" + str(i), "Q", operation, x, y)
    determinant_inputs = [
        ([1, 0, 0], [0, 1, 0], [0, 0, 1]),
        ([1, 1, 0], [1, 0, 1], [0, 1, 1]),
        ([2, 2, 1], [15, 5, 3], [13, 3, 2]),
        (["1/2", "-2/3", "3/5"], ["-7/11", "13/17", "-19/23"],
         ["29/31", "-37/41", "43/47"]),
        ([-2, 3, 5], [7, -11, 13], [17, 19, -23]),
        ([0, 0, 0], [1, 2, 3], [4, 5, 6]),
        (["9007199254740993", 0, 1], [0, "9007199254740991", 1], [1, 1, 0]),
        ([1, 1, 1], [1, 2, 4], [1, 3, 9]),
    ]
    for i, (x, y, z) in enumerate(determinant_inputs):
        emit("determinant_q_" + str(i), "Q", "determinant", x, y, z=z)
    modular_determinants = [
        ([1, 0, 0], [0, 1, 0], [0, 0, 1]),
        ([1, 1, 0], [1, 0, 1], [0, 1, 1]),
        ([-2, 3, 5], [7, -11, 13], [17, 19, -23]),
        ([2, 2, 1], [15, 5, 3], [13, 3, 2]),
    ]
    for prime in (2, 3, 5, 7):
        for i, (x, y, z) in enumerate(modular_determinants):
            emit("determinant_f" + str(prime) + "_" + str(i),
                 prime, "determinant", x, y, z=z)
    require(len({v["name"] for v in vectors}) == len(vectors), "duplicate arithmetic vector name")
    return vectors


def encode(value):
    return json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare deterministic generated bytes with existing files")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "data")
    args = parser.parse_args()
    artifacts = {"world1.json": make_world1(), "world2.json": make_world2(),
                 "world3.json": make_world3(), "node_vectors.json": make_node_vectors()}
    if not args.check:
        args.out.mkdir(parents=True, exist_ok=True)
    for name, value in artifacts.items():
        path = args.out / name
        expected = encode(value)
        if args.check:
            require(path.read_text(encoding="utf-8") == expected, "generated bytes differ: " + name)
        else:
            path.write_text(expected, encoding="utf-8")
    counts = {name: len(value["cases"]) if type(value) is dict else len(value)
              for name, value in artifacts.items()}
    print(json.dumps({"checked" if args.check else "generated": counts}, sort_keys=True))


if __name__ == "__main__":
    main()
