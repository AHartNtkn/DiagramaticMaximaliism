#!/usr/bin/env python3
"""Independent, exact, standard-library verifier for Q82 certificates.

Usage after copying this file alone into an otherwise empty directory::

    python3 -I checker.py certificate.json [certificate.json ...]
    python3 -I checker.py --manifest /path/to/freeze-manifest.json

All mathematical checks execute with or without Python's optimization flag.
The verifier imports no producer code and does not select behavior by world ID.
"""

import argparse
import hashlib
import itertools
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path


class ValidationError(Exception):
    """A malformed input or an unproved certificate claim."""


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def record(value, where, required, optional=()):
    require(type(value) is dict, where + ": expected a JSON object")
    keys = set(value)
    require(set(required) <= keys, where + ": missing keys " + str(sorted(set(required) - keys)))
    require(keys <= set(required) | set(optional), where + ": unexpected keys " + str(sorted(keys - set(required) - set(optional))))
    return value


def array(value, where, length=None):
    require(type(value) is list, where + ": expected an array")
    if length is not None:
        require(len(value) == length, where + ": incorrect array length")
    return value


def integer(value, where, low=None, high=None):
    require(type(value) is int, where + ": expected an integer, not a boolean or floating number")
    if low is not None:
        require(value >= low, where + ": integer below lower bound")
    if high is not None:
        require(value <= high, where + ": integer above upper bound")
    return value


def string(value, where):
    require(type(value) is str and bool(value), where + ": expected a nonempty string")
    return value


def rational_text(value):
    return str(value.numerator) if value.denominator == 1 else str(value.numerator) + "/" + str(value.denominator)


def rational(value, where):
    require(type(value) is str, where + ": rational must be a canonical string")
    require(re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", value) is not None,
            where + ": malformed rational string")
    result = Fraction(value)
    require(value == rational_text(result), where + ": noncanonical rational string")
    return result


def int_vector(value, size, where, binary=False):
    array(value, where, size)
    return [integer(v, where + "[" + str(i) + "]", 0 if binary else None, 1 if binary else None)
            for i, v in enumerate(value)]


def rat_vector(value, size, where):
    array(value, where, size)
    return [rational(v, where + "[" + str(i) + "]") for i, v in enumerate(value)]


def int_matrix(value, rows, cols, where):
    array(value, where, rows)
    return [int_vector(row, cols, where + "[" + str(i) + "]") for i, row in enumerate(value)]


def sorted_indices(value, bound, where, nonempty=False):
    array(value, where)
    out = [integer(v, where, 0, bound - 1) for v in value]
    require(out == sorted(set(out)), where + ": indices must be strictly increasing")
    if nonempty:
        require(bool(out), where + ": expected a nonempty set of indices")
    return out


def identity(size):
    return [[int(i == j) for j in range(size)] for i in range(size)]


def multiply(a, b, result_columns):
    # Callers validate all dimensions, including zero-row matrix dimensions.
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(result_columns)] for i in range(len(a))]


def apply_matrix(a, vector):
    return [sum(x * y for x, y in zip(row, vector)) for row in a]


def covector_matrix(vector, matrix, columns):
    return [sum(vector[i] * matrix[i][j] for i in range(len(vector))) for j in range(columns)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def rank_rational(matrix, columns):
    a = [[Fraction(v) for v in row] for row in matrix]
    r = 0
    for j in range(columns):
        pivot = next((i for i in range(r, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        divisor = a[r][j]
        a[r] = [v / divisor for v in a[r]]
        for i in range(r + 1, len(a)):
            if a[i][j]:
                coefficient = a[i][j]
                a[i] = [x - coefficient * y for x, y in zip(a[i], a[r])]
        r += 1
        if r == len(a):
            break
    return r


def rank_binary(matrix, columns):
    rows = [sum((v % 2) << j for j, v in enumerate(row)) for row in matrix]
    r = 0
    for j in range(columns):
        pivot = next((i for i in range(r, len(rows)) if (rows[i] >> j) & 1), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(r + 1, len(rows)):
            if (rows[i] >> j) & 1:
                rows[i] ^= rows[r]
        r += 1
        if r == len(rows):
            break
    return r


def simplex(value, where, sizes=(1, 2, 3)):
    array(value, where)
    require(len(value) in sizes, where + ": incorrect simplex dimension")
    vertices = [integer(v, where, 0) for v in value]
    require(len(set(vertices)) == len(vertices), where + ": repeated vertex")
    return tuple(sorted(vertices))


def closure(facets, where):
    array(facets, where)
    given = [simplex(f, where + "[" + str(i) + "]") for i, f in enumerate(facets)]
    require(len(set(given)) == len(given), where + ": repeated facet")
    result = set()
    for facet in given:
        for size in range(1, len(facet) + 1):
            result.update(itertools.combinations(facet, size))
    return result


def canonical(complex_set):
    return sorted(complex_set, key=lambda s: (len(s), s))


def boundary_matrices(simplices):
    vertices = [s[0] for s in simplices if len(s) == 1]
    edges = [s for s in simplices if len(s) == 2]
    faces = [s for s in simplices if len(s) == 3]
    vertex_index = {v: i for i, v in enumerate(vertices)}
    edge_index = {s: i for i, s in enumerate(edges)}
    d1 = [[0] * len(edges) for _ in vertices]
    d2 = [[0] * len(faces) for _ in edges]
    for j, (u, v) in enumerate(edges):
        d1[vertex_index[u]][j] = -1
        d1[vertex_index[v]][j] = 1
    for j, (u, v, w) in enumerate(faces):
        for edge, sign in (((v, w), 1), ((u, w), -1), ((u, v), 1)):
            d2[edge_index[edge]][j] = sign
    return vertices, edges, faces, d1, d2


def betti_rational(simplices):
    vertices, edges, faces, d1, d2 = boundary_matrices(simplices)
    r1, r2 = rank_rational(d1, len(edges)), rank_rational(d2, len(faces))
    return [len(vertices) - r1, len(edges) - r1 - r2, len(faces) - r2]


def verify_positions(value, vertices, where):
    require(type(value) is dict, where + ": expected a coordinate dictionary")
    require(set(value) == {str(v) for v in vertices}, where + ": coordinate vertex set differs from K")
    for v in vertices:
        coordinate = array(value[str(v)], where + "[" + str(v) + "]", 2)
        for x in coordinate:
            require(type(x) in (int, float), where + ": coordinate must be numeric")
            require(type(x) is int or math.isfinite(x), where + ": nonfinite coordinate")


def verify_input(data):
    record(data, "input", ("schema", "id", "title", "facets", "filtrations"),
           ("positions", "queries", "field_queries", "cover", "family"))
    require(data["schema"] == "q82-input-v1", "input: unsupported schema")
    string(data["id"], "input.id")
    string(data["title"], "input.title")
    complex_set = closure(data["facets"], "input.facets")
    simplices = canonical(complex_set)
    vertices, edges, faces, d1, d2 = boundary_matrices(simplices)
    if "positions" in data:
        verify_positions(data["positions"], vertices, "input.positions")
    edge_index = {edge: i for i, edge in enumerate(edges)}
    input_queries = {}
    for index, query in enumerate(array(data.get("queries", []), "input.queries")):
        where = "input.queries[" + str(index) + "]"
        record(query, where, ("name", "chain"))
        name = string(query["name"], where + ".name")
        require(not name.startswith("__"), where + ": reserved query name")
        require(name not in input_queries, where + ": duplicate query name")
        z = [0] * len(edges)
        for term in array(query["chain"], where + ".chain"):
            array(term, where + ".chain term", 2)
            oriented = array(term[0], where + ".edge", 2)
            edge = simplex(oriented, where + ".edge", (2,))
            require(edge in edge_index, where + ": query edge is not a simplex of K")
            coefficient = integer(term[1], where + ".coefficient")
            z[edge_index[edge]] += coefficient if oriented[0] < oriented[1] else -coefficient
        require(not any(apply_matrix(d1, z)), where + ": input query is not an integral cycle")
        input_queries[name] = z
    input_field_queries = parse_field_queries(data.get("field_queries", []), edges, d1)
    fixed_filtrations = parse_fixed_filtrations(data["filtrations"], simplices)
    family = parse_input_family(data.get("family"), simplices)
    all_names = [name for name, _ in fixed_filtrations]
    if family is not None:
        all_names.extend(name for _, name in family["samples"])
    require(len(set(all_names)) == len(all_names), "input: repeated fixed/family persistence name")
    cover = data.get("cover")
    if cover is not None:
        record(cover, "input.cover", ("A", "B", "query"))
        a_set = closure(cover["A"], "input.cover.A")
        b_set = closure(cover["B"], "input.cover.B")
        require(a_set <= complex_set and b_set <= complex_set, "input.cover: cover has a simplex outside K")
        require(a_set | b_set == complex_set, "input.cover: A union B does not equal K")
        require(type(cover["query"]) is str and cover["query"] in input_queries,
                "input.cover: query must name an explicit input cycle")
        cover = {"A": a_set, "B": b_set, "query": cover["query"]}
    return {"simplices": simplices, "vertices": vertices, "edges": edges, "faces": faces,
            "d1": d1, "d2": d2, "input_queries": input_queries,
            "input_field_queries": input_field_queries,
            "fixed": fixed_filtrations, "family": family, "cover": cover}


def parse_field_queries(data, edges, d1):
    array(data, "input.field_queries")
    edge_index = {edge: i for i, edge in enumerate(edges)}
    result = {}
    for index, query in enumerate(data):
        where = "input.field_queries[" + str(index) + "]"
        record(query, where, ("name", "ring", "chain"))
        name = string(query["name"], where + ".name")
        require(not name.startswith("__"), where + ": reserved field-query name")
        require(name not in result, where + ": duplicate field-query name")
        field = query["ring"]
        require(type(field) is str and field in ("F2", "Q"), where + ": field must be F2 or Q")
        z = [0] * len(edges) if field == "F2" else [Fraction(0)] * len(edges)
        for term in array(query["chain"], where + ".chain"):
            array(term, where + ".chain term", 2)
            oriented = array(term[0], where + ".edge", 2)
            edge = simplex(oriented, where + ".edge", (2,))
            require(edge in edge_index, where + ": field-query edge is not a simplex of K")
            coefficient = integer(term[1], where + ".coefficient") if field == "F2" else rational(term[1], where + ".coefficient")
            z[edge_index[edge]] += coefficient if oriented[0] < oriented[1] else -coefficient
        if field == "F2":
            z = [x % 2 for x in z]
            require(not any(x % 2 for x in apply_matrix(d1, z)), where + ": input query is not an F2 cycle")
        else:
            require(not any(apply_matrix(d1, z)), where + ": input query is not a Q cycle")
        result[name] = (field, z)
    return result


def face_monotone(values, simplices, where):
    indices = {s: i for i, s in enumerate(simplices)}
    for i, s in enumerate(simplices):
        if len(s) > 1:
            for face in itertools.combinations(s, len(s) - 1):
                require(values[indices[face]] <= values[i], where + ": non-monotone face/coface values")


def parse_fixed_filtrations(data, simplices):
    array(data, "input.filtrations")
    require(bool(data), "input.filtrations: at least one filtration is required")
    indices = {s: i for i, s in enumerate(simplices)}
    result, names = [], set()
    for index, filtration in enumerate(data):
        where = "input.filtrations[" + str(index) + "]"
        record(filtration, where, ("name", "default_by_dimension", "values"))
        name = string(filtration["name"], where + ".name")
        require(not name.startswith("family:"), where + ": reserved fixed-filtration name")
        require(name not in names, where + ": duplicate filtration name")
        names.add(name)
        defaults = rat_vector(filtration["default_by_dimension"], 3, where + ".default_by_dimension")
        values = [defaults[len(s) - 1] for s in simplices]
        overridden = set()
        for term in array(filtration["values"], where + ".values"):
            array(term, where + ".override", 2)
            s = simplex(term[0], where + ".simplex")
            require(s in indices, where + ": filtration override is not a simplex of K")
            require(s not in overridden, where + ": repeated simplex override")
            overridden.add(s)
            values[indices[s]] = rational(term[1], where + ".value")
        face_monotone(values, simplices, where)
        result.append((name, values))
    return result


def parse_input_family(data, simplices):
    if data is None:
        return None
    record(data, "input.family", ("range", "default_by_dimension", "affine"))
    endpoints = rat_vector(data["range"], 2, "input.family.range")
    require(endpoints[0] < endpoints[1], "input.family: range must be strictly increasing")
    array(data["default_by_dimension"], "input.family.default_by_dimension", 3)
    defaults = [rat_vector(pair, 2, "input.family.default_by_dimension") for pair in data["default_by_dimension"]]
    affine = [tuple(defaults[len(s) - 1]) for s in simplices]
    indices = {s: i for i, s in enumerate(simplices)}
    overridden = set()
    for term in array(data["affine"], "input.family.affine"):
        array(term, "input.family.affine term", 3)
        s = simplex(term[0], "input.family.affine simplex")
        require(s in indices, "input.family: affine override is not a simplex of K")
        require(s not in overridden, "input.family: repeated affine override")
        overridden.add(s)
        affine[indices[s]] = (rational(term[1], "input.family.intercept"), rational(term[2], "input.family.slope"))
    for t in endpoints:
        face_monotone([a + b * t for a, b in affine], simplices, "input.family at " + rational_text(t))
    walls = set()
    for i, (a, b) in enumerate(affine):
        for c, d in affine[i + 1:]:
            if b != d:
                t = (c - a) / (b - d)
                if endpoints[0] <= t <= endpoints[1]:
                    walls.add(t)
    critical = sorted(set(endpoints) | walls)
    samples = set(critical)
    for a, b in zip(critical, critical[1:]):
        samples.add((a + b) / 2)
    return {"range": endpoints, "affine": affine, "walls": sorted(walls),
            "samples": [(t, "family:" + rational_text(t)) for t in sorted(samples)]}


def verify_complex(data, boundaries, context, input_data):
    record(data, "complex", ("vertices", "edges", "faces", "simplices", "positions"))
    expected = {"vertices": context["vertices"], "edges": [list(s) for s in context["edges"]],
                "faces": [list(s) for s in context["faces"]], "simplices": [list(s) for s in context["simplices"]]}
    # Validate types before equality: Python otherwise identifies True with 1.
    int_vector(data["vertices"], len(context["vertices"]), "complex.vertices")
    for key, size in (("edges", 2), ("faces", 3)):
        array(data[key], "complex." + key, len(expected[key]))
        for row in data[key]:
            int_vector(row, size, "complex." + key)
    array(data["simplices"], "complex.simplices", len(expected["simplices"]))
    for row, expected_row in zip(data["simplices"], expected["simplices"]):
        int_vector(row, len(expected_row), "complex.simplices")
    for key, value in expected.items():
        require(data[key] == value, "complex." + key + ": does not equal canonical input closure")
    verify_positions(data["positions"], context["vertices"], "complex.positions")
    if "positions" in input_data:
        require(data["positions"] == input_data["positions"], "complex.positions: drawing coordinates were changed")
    record(boundaries, "boundaries", ("d1", "d2"))
    nv, ne, nf = len(context["vertices"]), len(context["edges"]), len(context["faces"])
    d1 = int_matrix(boundaries["d1"], nv, ne, "boundaries.d1")
    d2 = int_matrix(boundaries["d2"], ne, nf, "boundaries.d2")
    require(d1 == context["d1"] and d2 == context["d2"], "boundaries: incorrect signed simplex incidence")
    require(multiply(d1, d2, nf) == [[0] * nf for _ in range(nv)], "boundaries: boundary squared is nonzero")


def verify_snf(data, context):
    record(data, "snf", ("U", "V", "Uinv", "Vinv", "D", "rank", "torsion"))
    ne, nf = len(context["edges"]), len(context["faces"])
    u = int_matrix(data["U"], ne, ne, "snf.U")
    ui = int_matrix(data["Uinv"], ne, ne, "snf.Uinv")
    v = int_matrix(data["V"], nf, nf, "snf.V")
    vi = int_matrix(data["Vinv"], nf, nf, "snf.Vinv")
    d = int_matrix(data["D"], ne, nf, "snf.D")
    require(multiply(u, ui, ne) == identity(ne) and multiply(ui, u, ne) == identity(ne),
            "snf: U and Uinv are not two-sided integer inverses")
    require(multiply(v, vi, nf) == identity(nf) and multiply(vi, v, nf) == identity(nf),
            "snf: V and Vinv are not two-sided integer inverses")
    require(multiply(multiply(u, context["d2"], nf), v, nf) == d, "snf: U*d2*V differs from D")
    rank = integer(data["rank"], "snf.rank", 0, min(ne, nf))
    diagonal = []
    for i in range(ne):
        for j in range(nf):
            if i == j and i < rank:
                require(d[i][j] > 0, "snf: nonzero diagonal must be positive")
                diagonal.append(d[i][j])
            else:
                require(d[i][j] == 0, "snf: off-diagonal or trailing entry is nonzero")
    require(all(b % a == 0 for a, b in zip(diagonal, diagonal[1:])), "snf: invariant factors do not divide their successors")
    require(rank_rational(context["d2"], nf) == rank, "snf: incorrect rational rank")
    torsion_indices = [i for i, value in enumerate(diagonal) if value > 1]
    array(data["torsion"], "snf.torsion", len(torsion_indices))
    for entry, i in zip(data["torsion"], torsion_indices):
        where = "snf.torsion[" + str(i) + "]"
        record(entry, where, ("index", "order", "cycle", "chain", "detector"))
        require(integer(entry["index"], where + ".index") == i, where + ": incorrect invariant index")
        order = integer(entry["order"], where + ".order", 2)
        require(order == diagonal[i], where + ": incorrect exact torsion order")
        cycle = int_vector(entry["cycle"], ne, where + ".cycle")
        chain = int_vector(entry["chain"], nf, where + ".chain")
        detector = int_vector(entry["detector"], ne, where + ".detector")
        require(cycle == [row[i] for row in ui], where + ": cycle is not the specified Uinv column")
        require(chain == [row[i] for row in v], where + ": chain is not the specified V column")
        require(detector == u[i], where + ": detector is not the specified U row")
        require(not any(apply_matrix(context["d1"], cycle)), where + ": torsion representative is not a cycle")
        require(apply_matrix(context["d2"], chain) == [order * c for c in cycle], where + ": multiple does not bound")
        require(all(x % order == 0 for x in covector_matrix(detector, context["d2"], nf)),
                where + ": detector does not annihilate boundaries modulo order")
        require(dot(detector, cycle) == 1, where + ": modular detector does not prove minimal positive order")
    return {"rank": rank, "diagonal": diagonal, "torsion": [diagonal[i] for i in torsion_indices], "U": u}


def verify_homology(data, context, snf):
    record(data, "homology", ("rank_d1", "rank_d2_Q", "rank_d2_F2", "betti_Q", "betti_F2", "free_rank", "torsion"))
    nv, ne, nf = len(context["vertices"]), len(context["edges"]), len(context["faces"])
    r1 = rank_rational(context["d1"], ne)
    require(rank_binary(context["d1"], ne) == r1, "homology: incidence ranks unexpectedly disagree")
    r2q = rank_rational(context["d2"], nf)
    r2f = rank_binary(context["d2"], nf)
    expected = {"rank_d1": r1, "rank_d2_Q": r2q, "rank_d2_F2": r2f, "free_rank": ne - r1 - r2q}
    for key, value in expected.items():
        require(integer(data[key], "homology." + key, 0) == value, "homology." + key + ": incorrect rank")
    for key, r2 in (("betti_Q", r2q), ("betti_F2", r2f)):
        require(int_vector(data[key], 3, "homology." + key) == [nv - r1, ne - r1 - r2, nf - r2],
                "homology." + key + ": incorrect Betti numbers")
    require(int_vector(data["torsion"], len(snf["torsion"]), "homology.torsion") == snf["torsion"],
            "homology.torsion: invariant factors differ from Smith form")


def verify_field_witness(data, z, context, field, where):
    require(type(data) is dict and "kind" in data, where + ": missing witness kind")
    ne, nf = len(context["edges"]), len(context["faces"])
    binary = field == "F2"
    vector = (lambda value, size, label: int_vector(value, size, label, binary=True)) if binary else rat_vector
    reduce_scalar = (lambda x: x % 2) if binary else (lambda x: x)
    if data["kind"] == "bound":
        record(data, where, ("kind", "chain"))
        chain = vector(data["chain"], nf, where + ".chain")
        require([reduce_scalar(x) for x in apply_matrix(context["d2"], chain)] == [reduce_scalar(x) for x in z],
                where + ": claimed bounding chain has the wrong boundary")
    elif data["kind"] == "separate":
        record(data, where, ("kind", "alpha", "pairing"))
        alpha = vector(data["alpha"], ne, where + ".alpha")
        pairing = integer(data["pairing"], where + ".pairing", 0, 1) if binary else rational(data["pairing"], where + ".pairing")
        require(not any(reduce_scalar(x) for x in covector_matrix(alpha, context["d2"], nf)),
                where + ": separating covector is not a cocycle")
        require(pairing != 0 and pairing == reduce_scalar(dot(alpha, z)), where + ": incorrect or zero cycle/cocycle pairing")
    else:
        raise ValidationError(where + ": unknown field witness kind")


def verify_integer_witness(data, z, context, snf, where):
    require(type(data) is dict and "kind" in data, where + ": missing witness kind")
    ne, nf = len(context["edges"]), len(context["faces"])
    if data["kind"] == "bound":
        record(data, where, ("kind", "chain"))
        chain = int_vector(data["chain"], nf, where + ".chain")
        require(apply_matrix(context["d2"], chain) == z, where + ": claimed integral bounding chain has the wrong boundary")
    elif data["kind"] == "obstruct":
        record(data, where, ("kind", "row", "modulus", "detector", "pairing"))
        row = integer(data["row"], where + ".row", 0, ne - 1)
        modulus = integer(data["modulus"], where + ".modulus", 0)
        require(modulus != 1, where + ": modulus one cannot obstruct a boundary")
        expected_modulus = snf["diagonal"][row] if row < snf["rank"] else 0
        require(modulus == expected_modulus, where + ": modulus does not equal the specified Smith factor")
        detector = int_vector(data["detector"], ne, where + ".detector")
        require(detector == snf["U"][row], where + ": detector is not the specified Smith row")
        pairing = integer(data["pairing"], where + ".pairing")
        require(pairing == dot(detector, z), where + ": incorrect integral pairing")
        boundary_pairings = covector_matrix(detector, context["d2"], nf)
        if modulus:
            require(all(x % modulus == 0 for x in boundary_pairings), where + ": invalid modular boundary annihilator")
            require(pairing % modulus != 0, where + ": modular pairing does not obstruct a boundary")
        else:
            require(not any(boundary_pairings), where + ": exact annihilator is not a cocycle")
            require(pairing != 0, where + ": zero exact pairing does not obstruct a boundary")
    else:
        raise ValidationError(where + ": unknown integral witness kind")


def verify_queries(data, context, snf):
    array(data, "queries")
    verified = {}
    for index, query in enumerate(data):
        where = "queries[" + str(index) + "]"
        record(query, where, ("name", "z", "F2", "Q", "Z"))
        name = string(query["name"], where + ".name")
        require(name not in verified, where + ": duplicate query name")
        z = int_vector(query["z"], len(context["edges"]), where + ".z")
        require(not any(apply_matrix(context["d1"], z)), where + ": claimed representative is not a cycle")
        verify_field_witness(query["F2"], z, context, "F2", where + ".F2")
        verify_field_witness(query["Q"], z, context, "Q", where + ".Q")
        verify_integer_witness(query["Z"], z, context, snf, where + ".Z")
        verified[name] = z
    for name, z in context["input_queries"].items():
        require(name in verified, "queries: missing explicit input query " + name)
        require(verified[name] == z, "queries: explicit input chain changed for " + name)
    return verified


def verify_field_queries(data, context):
    array(data, "field_queries")
    verified = {}
    for index, query in enumerate(data):
        where = "field_queries[" + str(index) + "]"
        record(query, where, ("name", "ring", "z", "witness"))
        name = string(query["name"], where + ".name")
        require(name not in verified, where + ": duplicate field-query name")
        field = query["ring"]
        require(type(field) is str and field in ("F2", "Q"), where + ": field must be F2 or Q")
        if field == "F2":
            z = int_vector(query["z"], len(context["edges"]), where + ".z", binary=True)
            require(not any(x % 2 for x in apply_matrix(context["d1"], z)), where + ": representative is not an F2 cycle")
        else:
            z = rat_vector(query["z"], len(context["edges"]), where + ".z")
            require(not any(apply_matrix(context["d1"], z)), where + ": representative is not a Q cycle")
        verify_field_witness(query["witness"], z, context, field, where + ".witness")
        verified[name] = (field, z)
    for name, expected in context["input_field_queries"].items():
        require(name in verified, "field_queries: missing explicit input field query " + name)
        require(verified[name] == expected, "field_queries: explicit input field or chain changed for " + name)
    return verified


def cover_indices(complex_set, context):
    return {"vertices": [i for i, v in enumerate(context["vertices"]) if (v,) in complex_set],
            "edges": [i for i, s in enumerate(context["edges"]) if s in complex_set],
            "faces": [i for i, s in enumerate(context["faces"]) if s in complex_set]}


def overlap_components(overlap):
    vertices = sorted(s[0] for s in overlap if len(s) == 1)
    neighbors = {v: set() for v in vertices}
    for s in overlap:
        if len(s) == 2:
            u, v = s
            neighbors[u].add(v)
            neighbors[v].add(u)
    unseen, components = set(vertices), []
    for start in vertices:
        if start not in unseen:
            continue
        unseen.remove(start)
        reached, frontier = {start}, [start]
        while frontier:
            v = frontier.pop()
            for w in neighbors[v] & unseen:
                unseen.remove(w)
                reached.add(w)
                frontier.append(w)
        components.append(sorted(reached))
    return components


def verify_mv(data, context, queries):
    cover = context["cover"]
    if cover is None:
        require(data is None, "mv: unsolicited cover certificate")
        return
    record(data, "mv", ("query", "A", "B", "overlap", "a", "b", "p", "components", "component_sums", "betti_A_Q", "betti_B_Q"))
    require(data["query"] == cover["query"], "mv: input cover query changed")
    overlap = cover["A"] & cover["B"]
    for key, complex_set in (("A", cover["A"]), ("B", cover["B"]), ("overlap", overlap)):
        record(data[key], "mv." + key, ("vertices", "edges", "faces"))
        expected = cover_indices(complex_set, context)
        for dimension in ("vertices", "edges", "faces"):
            sorted_indices(data[key][dimension], len(context[dimension]), "mv." + key + "." + dimension)
        require(data[key] == expected, "mv." + key + ": differs from the input subcomplex")
    ne, nv = len(context["edges"]), len(context["vertices"])
    a, b = int_vector(data["a"], ne, "mv.a"), int_vector(data["b"], ne, "mv.b")
    p = int_vector(data["p"], nv, "mv.p")
    require([x - y for x, y in zip(a, b)] == queries[cover["query"]], "mv: a-b differs from the input cycle")
    require(all(coefficient == 0 or edge in cover["A"] for edge, coefficient in zip(context["edges"], a)), "mv: a has support outside A")
    require(all(coefficient == 0 or edge in cover["B"] for edge, coefficient in zip(context["edges"], b)), "mv: b has support outside B")
    require(apply_matrix(context["d1"], a) == p and apply_matrix(context["d1"], b) == p, "mv: split chains have incorrect common boundary")
    require(all(coefficient == 0 or (v,) in overlap for v, coefficient in zip(context["vertices"], p)), "mv: common boundary has support outside the overlap")
    components = overlap_components(overlap)
    array(data["components"], "mv.components", len(components))
    for component, expected in zip(data["components"], components):
        require(int_vector(component, len(expected), "mv.components") == expected, "mv: incorrect overlap component partition")
    vertex_indices = {v: i for i, v in enumerate(context["vertices"])}
    sums = [sum(p[vertex_indices[v]] for v in component) for component in components]
    require(int_vector(data["component_sums"], len(sums), "mv.component_sums") == sums, "mv: incorrect connecting-class coordinates")
    for key in ("A", "B"):
        require(int_vector(data["betti_" + key + "_Q"], 3, "mv.betti_" + key + "_Q") == betti_rational(canonical(cover[key])),
                "mv: incorrect rational homology for " + key)


def verify_family(data, expected):
    if expected is None:
        require(data is None, "family: unsolicited family certificate")
        return []
    record(data, "family", ("range", "affine", "walls", "samples"))
    require(rat_vector(data["range"], 2, "family.range") == expected["range"], "family: parameter range changed")
    array(data["affine"], "family.affine", len(expected["affine"]))
    affine = [tuple(rat_vector(pair, 2, "family.affine")) for pair in data["affine"]]
    require(affine == expected["affine"], "family: affine data differs from input")
    require(rat_vector(data["walls"], len(expected["walls"]), "family.walls") == expected["walls"], "family: exact swap walls missing, altered, or unordered")
    array(data["samples"], "family.samples", len(expected["samples"]))
    result = []
    for entry, (t, name) in zip(data["samples"], expected["samples"]):
        record(entry, "family.samples", ("t", "name"))
        require(rational(entry["t"], "family.samples.t") == t and entry["name"] == name, "family: required event/chamber sample missing or changed")
        result.append((name, [a + b * t for a, b in affine]))
    return result


def sparse_columns(value, size, where):
    array(value, where, size)
    return [set(sorted_indices(column, size, where + "[" + str(i) + "]")) for i, column in enumerate(value)]


def xor_columns(columns, selected):
    result = set()
    for i in selected:
        result.symmetric_difference_update(columns[i])
    return result


def verify_persistence(data, name, values, context):
    where = "persistence[" + name + "]"
    record(data, where, ("name", "values", "order", "R", "V", "intervals"))
    require(data["name"] == name, where + ": expected filtration entry missing or out of order")
    simplices = context["simplices"]
    size = len(simplices)
    require(rat_vector(data["values"], size, where + ".values") == values, where + ": filtration values differ from the input")
    face_monotone(values, simplices, where)
    order = sorted(range(size), key=lambda i: (values[i], len(simplices[i]), simplices[i]))
    require(int_vector(data["order"], size, where + ".order") == order, where + ": incorrect fixed filtration order")
    positions = {simplices[canonical_index]: filtration_index for filtration_index, canonical_index in enumerate(order)}
    boundary = []
    for canonical_index in order:
        s = simplices[canonical_index]
        boundary.append({positions[face] for face in itertools.combinations(s, len(s) - 1)} if len(s) > 1 else set())
    r, v = sparse_columns(data["R"], size, where + ".R"), sparse_columns(data["V"], size, where + ".V")
    pivots = set()
    for j in range(size):
        require(j in v[j] and all(i <= j for i in v[j]), where + ": V is not upper unitriangular")
        require(all(len(simplices[order[i]]) == len(simplices[order[j]]) for i in v[j]), where + ": V is not homogeneous in simplex dimension")
        require(xor_columns(boundary, v[j]) == r[j], where + ": R differs from boundary*V")
        if r[j]:
            low = max(r[j])
            require(low < j and low not in pivots, where + ": R has a repeated or nonpreceding pivot")
            pivots.add(low)
    # Independent deterministic elimination, separate from supplied R and V.
    replay_r, replay_v, pivot_columns = [], [], {}
    for j, boundary_column in enumerate(boundary):
        column, change = set(boundary_column), {j}
        while column and max(column) in pivot_columns:
            previous = pivot_columns[max(column)]
            column.symmetric_difference_update(replay_r[previous])
            change.symmetric_difference_update(replay_v[previous])
        if column:
            pivot_columns[max(column)] = j
        replay_r.append(column)
        replay_v.append(change)
    require(r == replay_r and v == replay_v, where + ": matrices differ from the fixed left-to-right reduction")
    births = [i for i, column in enumerate(r) if not column]
    deaths = {max(column): j for j, column in enumerate(r) if column}
    require(set(deaths) <= set(births), where + ": a persistence pivot is not a cycle birth")
    array(data["intervals"], where + ".intervals", len(births))
    result = []
    canonical_boundary = []
    canonical_positions = {s: i for i, s in enumerate(simplices)}
    for s in simplices:
        canonical_boundary.append({canonical_positions[face] for face in itertools.combinations(s, len(s) - 1)} if len(s) > 1 else set())
    for entry, birth_index in zip(data["intervals"], births):
        label = where + ".intervals[" + str(birth_index) + "]"
        record(entry, label, ("dim", "birth", "death", "birth_index", "death_index", "cycle", "killer", "zero"))
        dim = len(simplices[order[birth_index]]) - 1
        require(integer(entry["dim"], label + ".dim", 0, 2) == dim, label + ": incorrect homological dimension")
        require(integer(entry["birth_index"], label + ".birth_index", 0, size - 1) == birth_index, label + ": incorrect or unordered birth index")
        birth = rational(entry["birth"], label + ".birth")
        require(birth == values[order[birth_index]], label + ": incorrect birth value")
        death_index = deaths.get(birth_index)
        if death_index is None:
            require(entry["death"] is None and entry["death_index"] is None and entry["killer"] is None,
                    label + ": an essential interval has a finite death or killer")
            death = None
            expected_cycle = sorted(order[i] for i in v[birth_index])
            zero = False
        else:
            require(integer(entry["death_index"], label + ".death_index", 0, size - 1) == death_index,
                    label + ": incorrect death index")
            death = rational(entry["death"], label + ".death")
            require(death == values[order[death_index]] and birth <= death, label + ": incorrect death value")
            expected_cycle = sorted(order[i] for i in r[death_index])
            killer = sorted_indices(entry["killer"], size, label + ".killer", nonempty=True)
            require(killer == sorted(order[i] for i in v[death_index]), label + ": killer differs from its reduction chain")
            require(all(len(simplices[i]) == dim + 2 for i in killer), label + ": killer has incorrect dimension")
            require(xor_columns(canonical_boundary, killer) == set(expected_cycle), label + ": killer boundary differs from the generating cycle")
            zero = birth == death
        cycle = sorted_indices(entry["cycle"], size, label + ".cycle", nonempty=True)
        require(cycle == expected_cycle, label + ": fabricated or changed cycle representative")
        require(all(len(simplices[i]) == dim + 1 and values[i] <= birth for i in cycle), label + ": cycle has incorrect dimension or filtration support")
        require(not xor_columns(canonical_boundary, cycle), label + ": generating chain is not a cycle")
        require(type(entry["zero"]) is bool and entry["zero"] == zero, label + ": incorrect zero-length indicator")
        if not zero:
            result.append((dim, birth, death))
    return result


def interval_cost(left, right):
    dim_a, birth_a, death_a = left
    dim_b, birth_b, death_b = right
    if dim_a != dim_b or (death_a is None) != (death_b is None):
        return None
    if death_a is None:
        return abs(birth_a - birth_b)
    return max(abs(birth_a - birth_b), abs(death_a - death_b))


def diagonal_cost(interval):
    return None if interval[2] is None else (interval[2] - interval[1]) / 2


def verify_matching(data, left_name, right_name, left_values, right_values, diagrams):
    record(data, "matching", ("left", "right", "epsilon", "distance", "permutation", "strict_hall"))
    require(data["left"] == left_name and data["right"] == right_name, "matching: requested filtration pair changed")
    epsilon = rational(data["epsilon"], "matching.epsilon")
    require(epsilon == max((abs(a - b) for a, b in zip(left_values, right_values)), default=Fraction(0)),
            "matching: incorrect sup-norm perturbation bound")
    distance = rational(data["distance"], "matching.distance")
    require(Fraction(0) <= distance <= epsilon, "matching: distance is negative or exceeds the stability bound")
    left, right = diagrams[left_name], diagrams[right_name]
    n, m = len(left), len(right)
    size = n + m
    costs = []
    for i in range(size):
        row = []
        for j in range(size):
            if i < n and j < m:
                cost = interval_cost(left[i], right[j])
            elif i < n:
                cost = diagonal_cost(left[i])
            elif j < m:
                cost = diagonal_cost(right[j])
            else:
                cost = Fraction(0)
            row.append(cost)
        costs.append(row)
    permutation = int_vector(data["permutation"], size, "matching.permutation")
    require(sorted(permutation) == list(range(size)), "matching: not a perfect augmented matching")
    used_costs = [costs[i][j] for i, j in enumerate(permutation)]
    require(all(cost is not None for cost in used_costs), "matching: matched incompatible or essential-to-diagonal intervals")
    require(max(used_costs, default=Fraction(0)) == distance, "matching: claimed distance differs from actual matching cost")
    if distance == 0:
        require(data["strict_hall"] is None, "matching: zero distance must have a null strict Hall witness")
    else:
        hall = record(data["strict_hall"], "matching.strict_hall", ("left", "neighbors"))
        subset = sorted_indices(hall["left"], size, "matching.strict_hall.left", nonempty=True)
        neighbors = sorted_indices(hall["neighbors"], size, "matching.strict_hall.neighbors")
        actual = [j for j in range(size) if any(costs[i][j] is not None and costs[i][j] < distance for i in subset)]
        require(neighbors == actual, "matching: Hall neighborhood is not exact at the strict distance threshold")
        require(len(neighbors) < len(subset), "matching: no strict Hall deficiency; optimality is unproved")


def verify_certificate(data, source="<memory>"):
    record(data, "certificate", ("schema", "input", "complex", "boundaries", "snf", "homology", "queries", "mv", "persistence", "family", "matchings"), ("field_queries",))
    require(data["schema"] == "q82-certificate-v1", "certificate: unsupported schema")
    context = verify_input(data["input"])
    verify_complex(data["complex"], data["boundaries"], context, data["input"])
    snf = verify_snf(data["snf"], context)
    verify_homology(data["homology"], context, snf)
    queries = verify_queries(data["queries"], context, snf)
    field_queries = verify_field_queries(data.get("field_queries", []), context)
    verify_mv(data["mv"], context, queries)
    expected_persistence = context["fixed"] + verify_family(data["family"], context["family"])
    array(data["persistence"], "persistence", len(expected_persistence))
    diagrams = {}
    for entry, (name, values) in zip(data["persistence"], expected_persistence):
        diagrams[name] = verify_persistence(entry, name, values, context)
    expected_matchings = int(len(context["fixed"]) >= 2)
    array(data["matchings"], "matchings", expected_matchings)
    if expected_matchings:
        (left_name, left_values), (right_name, right_values) = context["fixed"][:2]
        verify_matching(data["matchings"][0], left_name, right_name, left_values, right_values, diagrams)
    return {"source": str(source), "id": data["input"]["id"],
            "simplex_counts": [len(context[key]) for key in ("vertices", "edges", "faces")],
            "betti_Q": data["homology"]["betti_Q"], "betti_F2": data["homology"]["betti_F2"],
            "torsion": snf["torsion"], "queries": len(queries),
            "field_queries": len(field_queries),
            "filtrations": len(expected_persistence), "matchings": expected_matchings}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "JSON: duplicate dictionary key " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValidationError("JSON: nonfinite number " + value)


def load_json(path):
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=unique_object, parse_constant=reject_constant)


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_manifest(path):
    manifest_path = Path(path).resolve()
    data = load_json(manifest_path)
    # Additional chronology/context metadata is permitted; all listed files are checked.
    require(type(data) is dict and data.get("schema") == "q82-freeze-v1", "manifest: unsupported schema")
    files = data.get("files")
    require(type(files) is dict and bool(files), "manifest: files must be a nonempty path/hash dictionary")
    root = manifest_path.parent
    for relative, expected_hash in sorted(files.items()):
        string(relative, "manifest file path")
        require("\\" not in relative, "manifest: paths must use forward slashes")
        relative_path = Path(relative)
        require(not relative_path.is_absolute() and all(part not in ("", ".", "..") for part in relative.split("/")),
                "manifest: expected a normalized relative path")
        require(type(expected_hash) is str and re.fullmatch(r"[0-9a-f]{64}", expected_hash) is not None,
                "manifest: malformed SHA-256 digest")
        target = (root / relative_path).resolve()
        require(target != root and root in target.parents, "manifest: file escapes the manifest directory")
        require(target.is_file(), "manifest: missing regular file " + relative)
        require(sha256_file(target) == expected_hash, "manifest: SHA-256 mismatch for " + relative)
    return {"source": str(manifest_path), "files_verified": len(files), "sha256": sha256_file(manifest_path)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificates", nargs="*", metavar="CERT")
    parser.add_argument("--manifest", metavar="PATH", help="verify SHA-256 files relative to the manifest directory")
    arguments = parser.parse_args(argv)
    if not arguments.certificates and arguments.manifest is None:
        parser.error("provide at least one certificate or --manifest PATH")
    try:
        manifest_report = verify_manifest(arguments.manifest) if arguments.manifest else None
        reports = [verify_certificate(load_json(path), path) for path in arguments.certificates]
        output = {"status": "VERIFIED", "isolated": bool(sys.flags.isolated),
                  "optimized": bool(sys.flags.optimize), "no_sibling_imports": True,
                  "checker_sha256": sha256_file(__file__), "certificates": reports, "manifest": manifest_report}
        print(json.dumps(output, sort_keys=True, separators=(",", ":"), allow_nan=False))
        return 0
    except (ValidationError, OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        print(json.dumps({"status": "REJECTED", "error": str(error)}, sort_keys=True, allow_nan=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
