#!/usr/bin/env python3
"""Q77 independent certificate verifier. Python standard library only.

No synthesis or browser module is imported. All trust decisions use explicit
checks, including under Python's -I and -O flags. Mathematical arithmetic uses
integers and fractions; floating point JSON values are rejected.
"""

import argparse
import hashlib
import itertools
import json
import math
import re
import sys
from fractions import Fraction


def fail(message):
    raise ValueError(message)


def require(condition, message):
    if not condition:
        fail(message)


def record(value, required, optional=(), where="record"):
    require(type(value) is dict, where + " must be an object")
    required, optional = set(required), set(optional)
    require(required <= set(value), where + " is missing keys: " + str(sorted(required - set(value))))
    require(set(value) <= required | optional, where + " has unknown keys: " + str(sorted(set(value) - required - optional)))
    return value


def array(value, where="array"):
    require(type(value) is list, where + " must be an array")
    return value


def text(value, where="string"):
    require(type(value) is str, where + " must be a string")
    return value


def integer(value, lower=None, upper=None, where="integer"):
    require(type(value) is int, where + " must be an integer, not a Boolean")
    require(lower is None or value >= lower, where + " is too small")
    require(upper is None or value <= upper, where + " is too large")
    return value


def rational(value):
    if type(value) is int:
        return Fraction(value)
    require(type(value) is str and re.fullmatch(r"-?[0-9]+(?:/[1-9][0-9]*)?", value) is not None,
            "rational must be an integer or a reduced rational string")
    if "/" in value:
        numerator, denominator = (int(part) for part in value.split("/"))
        require(math.gcd(numerator, denominator) == 1, "rational string is not reduced")
    return Fraction(value)


def emit(value):
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else str(value.numerator) + "/" + str(value.denominator)
    if type(value) is list:
        return [emit(v) for v in value]
    if type(value) is tuple:
        return [emit(v) for v in value]
    if type(value) is dict:
        return {k: emit(v) for k, v in value.items()}
    return value


def exact_equal(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(exact_equal(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(exact_equal(a, b) for a, b in zip(left, right))
    return left == right


def matches(actual, expected, where):
    require(exact_equal(actual, emit(expected)), where + " does not equal the independently recomputed record")


def json_types(value):
    if type(value) is dict:
        for k, v in value.items():
            text(k, "JSON object key")
            json_types(v)
    elif type(value) is list:
        for v in value:
            json_types(v)
    else:
        require(value is None or type(value) in (str, int, bool), "non-JSON or floating point value is forbidden")


def vector(value, width, parse=rational, where="vector"):
    array(value, where)
    require(len(value) == width, where + " has the wrong dimension")
    return [parse(v) for v in value]


def matrix(value, height, width, parse=rational, where="matrix"):
    array(value, where)
    require(len(value) == height, where + " has the wrong row count")
    return [vector(row, width, parse, where + " row") for row in value]


def rank(rows):
    if not rows:
        return 0
    a = [[Fraction(v) for v in row] for row in rows]
    width, pivot = len(a[0]), 0
    for col in range(width):
        candidate = next((r for r in range(pivot, len(a)) if a[r][col]), None)
        if candidate is None:
            continue
        a[pivot], a[candidate] = a[candidate], a[pivot]
        scale = a[pivot][col]
        a[pivot] = [v / scale for v in a[pivot]]
        for row in range(pivot + 1, len(a)):
            scale = a[row][col]
            if scale:
                a[row] = [v - scale * w for v, w in zip(a[row], a[pivot])]
        pivot += 1
        if pivot == len(a):
            break
    return pivot


def unique_solution(a, b):
    """Solve A x=b if its columns are independent and b is in their span."""
    require(len(a) == len(b), "internal linear-system mismatch")
    width = len(a[0]) if a else 0
    work = [[Fraction(v) for v in row] + [Fraction(y)] for row, y in zip(a, b)]
    pivot_rows = []
    pivot = 0
    for col in range(width):
        candidate = next((r for r in range(pivot, len(work)) if work[r][col]), None)
        if candidate is None:
            return None
        work[pivot], work[candidate] = work[candidate], work[pivot]
        scale = work[pivot][col]
        work[pivot] = [v / scale for v in work[pivot]]
        for row in range(len(work)):
            if row != pivot:
                scale = work[row][col]
                if scale:
                    work[row] = [v - scale * w for v, w in zip(work[row], work[pivot])]
        pivot_rows.append(pivot)
        pivot += 1
    if any(not any(row[:width]) and row[width] for row in work):
        return None
    return [work[r][width] for r in pivot_rows]


def affine_rank(points):
    return rank([[1] + list(p) for p in points]) - 1


def hull_member(point, generators):
    if not generators:
        return False
    if list(point) in generators:
        return True
    columns = [[Fraction(1)] + list(p) for p in generators]
    a = [list(row) for row in zip(*columns)]
    b = [Fraction(1)] + list(point)
    support_size = rank(a)
    for support in itertools.combinations(range(len(generators)), support_size):
        solution = unique_solution([[row[j] for j in support] for row in a], b)
        if solution is not None and all(v >= 0 for v in solution):
            return True
    return False


def affine_coefficients(source_points, target_points):
    """Recover the unique affine map from full-span source coordinates."""
    rows = [[Fraction(1)] + list(p) for p in source_points]
    output_dimension = len(target_points[0])
    coefficients = []
    offsets = []
    for col in range(output_dimension):
        solution = unique_solution(rows, [p[col] for p in target_points])
        require(solution is not None, "affine prescription does not respect dependencies")
        offsets.append(solution[0])
        coefficients.append(solution[1:])
    return coefficients, offsets


def apply_native(arrow, point, target):
    result = [sum((v * x for v, x in zip(row, point)), Fraction(0)) + offset
              for row, offset in zip(arrow["matrix"], arrow["offset"])]
    if target["kind"] == "abelian":
        result = [v % modulus for v, modulus in zip(result, target["moduli"])]
    return result


def validate_group(obj, where):
    record(obj, ("kind", "labels", "zero", "add", "moduli"), ("multiply", "one"), where)
    labels = array(obj["labels"], where + ".labels")
    for label in labels:
        text(label, where + " label")
    n = len(labels)
    require(n > 0, "a group must have a zero element")
    require(len(set(labels)) == n, "group labels must be distinct")
    z = integer(obj["zero"], 0, n - 1, where + ".zero")
    moduli = [integer(m, 2, where=where + " modulus") for m in array(obj["moduli"])]
    require(math.prod(moduli) == n, "declared modulus product differs from group cardinality")
    add = matrix(obj["add"], n, n, lambda x: integer(x, 0, n - 1), where + ".add")
    inverses = []
    for x in range(n):
        require(add[x][z] == x and add[z][x] == x, "additive identity law fails")
        candidates = [y for y in range(n) if add[x][y] == z and add[y][x] == z]
        require(len(candidates) == 1, "additive inverse law fails")
        inverses.append(candidates[0])
        for y in range(n):
            require(add[x][y] == add[y][x], "additive commutativity fails")
            for w in range(n):
                require(add[add[x][y]][w] == add[x][add[y][w]], "additive associativity fails")
    require(("multiply" in obj) == ("one" in obj), "ring multiplication and unit must be supplied jointly")
    if "multiply" in obj:
        mul = matrix(obj["multiply"], n, n, lambda x: integer(x, 0, n - 1), where + ".multiply")
        one = integer(obj["one"], 0, n - 1, where + ".one")
        for x in range(n):
            require(mul[x][one] == x and mul[one][x] == x, "multiplicative identity law fails")
            for y in range(n):
                require(mul[x][y] == mul[y][x], "multiplicative commutativity fails")
                for w in range(n):
                    require(mul[mul[x][y]][w] == mul[x][mul[y][w]], "multiplicative associativity fails")
                    require(mul[x][add[y][w]] == add[mul[x][y]][mul[x][w]], "distributivity fails")
    return {"kind": "abelian", "n": n, "moduli": moduli, "inverse": inverses}


def validate_poset(obj, where):
    record(obj, ("kind", "labels", "leq"), where=where)
    labels = array(obj["labels"], where + ".labels")
    for label in labels:
        text(label, where + " label")
    n = len(labels)
    require(n > 0, "the inclusion-order envelope requires a nonempty poset")
    require(len(set(labels)) == n, "poset labels must be distinct")
    def boolean(v):
        require(type(v) is bool, "order entries must be Boolean")
        return v
    leq = matrix(obj["leq"], n, n, boolean, where + ".leq")
    for x in range(n):
        require(leq[x][x], "order reflexivity fails")
        for y in range(n):
            require(x == y or not (leq[x][y] and leq[y][x]), "order antisymmetry fails")
            if leq[x][y]:
                for z in range(n):
                    require(not leq[y][z] or leq[x][z], "order transitivity fails")
    upsets = []
    for mask in range(1, (1 << n) - 1):
        indices = [i for i in range(n) if mask & (1 << i)]
        if all(not leq[i][j] or (mask & (1 << j)) for i in indices for j in range(n)):
            upsets.append(indices)
    return {"kind": "poset", "n": n, "upsets": upsets}


def validate_polytope(obj, where):
    record(obj, ("kind", "vertices"), where=where)
    vertices = array(obj["vertices"], where + ".vertices")
    require(len(vertices) > 0, "a polytope presentation must have a generating point")
    width = len(array(vertices[0], where + " first generating point"))
    points = matrix(vertices, len(vertices), width, rational, where + ".vertices")
    return {"kind": "polytope", "n": len(points), "original": points, "original_dimension": width,
            "rank": affine_rank(points)}


def validate_objects(spec, cert):
    require(type(spec["objects"]) is dict and type(cert["objects"]) is dict, "objects must be identifier maps")
    require(set(spec["objects"]) == set(cert["objects"]), "certificate object identifiers differ")
    objects = {}
    for name, raw in spec["objects"].items():
        text(name, "object identifier")
        require(type(raw) is dict, "input object must be a record")
        kind = raw.get("kind")
        if kind == "abelian":
            obj = validate_group(raw, name)
            extra = ("moduli",)
        elif kind == "poset":
            obj = validate_poset(raw, name)
            extra = ("upsets",)
        elif kind == "polytope":
            obj = validate_polytope(raw, name)
            extra = ()
        else:
            fail("unsupported object kind")
        claimed = record(cert["objects"][name], ("kind", "dimension", "points") + extra, where="certificate " + name)
        require(claimed["kind"] == kind, "certificate object kind differs")
        d = integer(claimed["dimension"], 0, where="native dimension")
        parse = rational if kind == "polytope" else integer
        points = matrix(claimed["points"], obj["n"], d, parse, "native points")
        if kind == "abelian":
            matches(claimed["moduli"], obj["moduli"], "native moduli")
            require(d == len(obj["moduli"]), "modular dimension is wrong")
            for p in points:
                require(all(0 <= x < m for x, m in zip(p, obj["moduli"])), "modular coordinates are not canonical residues")
            require(len(set(tuple(p) for p in points)) == obj["n"], "modular points are not bijective")
            require(points[raw["zero"]] == [0] * d, "native zero binding fails")
            for x in range(obj["n"]):
                for y in range(obj["n"]):
                    require(points[raw["add"][x][y]] == [(a+b) % m for a, b, m in zip(points[x], points[y], obj["moduli"])], "native addition binding fails")
                    if "multiply" in raw:
                        require(points[raw["multiply"][x][y]] == [(a*b) % m for a, b, m in zip(points[x], points[y], obj["moduli"])], "native multiplication binding fails")
            if "one" in raw:
                require(points[raw["one"]] == [1 % m for m in obj["moduli"]], "native ring unit binding fails")
        elif kind == "poset":
            matches(claimed["upsets"], obj["upsets"], "complete upset list")
            require(d == len(obj["upsets"]), "order dimension is wrong")
            expected = [[int(i in upset) for upset in obj["upsets"]] for i in range(obj["n"])]
            require(points == expected, "order evaluation points are wrong")
            for x in range(obj["n"]):
                for y in range(obj["n"]):
                    require(raw["leq"][x][y] == all(a <= b for a, b in zip(points[x], points[y])), "order reflection fails")
        else:
            require(d == obj["rank"] and affine_rank(points) == d, "native affine span has the wrong rank")
            require(rank([[1] + original + native for original, native in zip(obj["original"], points)]) == d + 1,
                    "native affine points do not give an affine isomorphism")
        obj.update({"dimension": d, "points": points})
        objects[name] = obj
    return objects


def validate_arrows(spec, cert, objects):
    require(type(spec["arrows"]) is dict and type(cert["arrows"]) is dict, "arrows must be identifier maps")
    require(set(spec["arrows"]) == set(cert["arrows"]), "certificate arrow identifiers differ")
    arrows = {}
    for name, raw in spec["arrows"].items():
        text(name, "arrow identifier")
        require(type(raw) is dict, "input arrow must be a record")
        source, target = raw.get("source"), raw.get("target")
        require(type(source) is str and type(target) is str and source in objects and target in objects, "arrow endpoint does not exist")
        src, dst = objects[source], objects[target]
        require(src["kind"] == dst["kind"], "arrow endpoints have different kinds")
        kind = src["kind"]
        record(raw, ("source", "target", "images" if kind == "polytope" else "map"), where="input arrow " + name)
        claimed = record(cert["arrows"][name], ("source", "target", "kind", "matrix", "offset"), where="certificate arrow " + name)
        require(claimed["source"] == source and claimed["target"] == target, "certificate arrow endpoints differ")
        native_kind = {"abelian": "modular", "poset": "order", "polytope": "affine"}[kind]
        require(claimed["kind"] == native_kind, "certificate arrow native kind differs")
        parse = rational if kind == "polytope" else integer
        coefficients = matrix(claimed["matrix"], dst["dimension"], src["dimension"], parse, "native arrow matrix")
        offset = vector(claimed["offset"], dst["dimension"], parse, "native arrow offset")
        arrow = {"source": source, "target": target, "kind": native_kind, "matrix": coefficients, "offset": offset}
        if kind != "polytope":
            mapping = vector(raw["map"], src["n"], lambda v: integer(v, 0, dst["n"]-1), "finite arrow map")
            sraw, traw = spec["objects"][source], spec["objects"][target]
            if kind == "abelian":
                require(mapping[sraw["zero"]] == traw["zero"], "arrow does not preserve zero")
                require(("multiply" in sraw) == ("multiply" in traw), "ring arrow must have two ring endpoints")
                require(offset == [0] * dst["dimension"], "modular arrow has nonzero offset")
                for row, modulus in zip(coefficients, dst["moduli"]):
                    require(all((entry * period) % modulus == 0 for entry, period in zip(row, src["moduli"])), "modular matrix is not well-defined on residue classes")
                for x in range(src["n"]):
                    for y in range(src["n"]):
                        require(mapping[sraw["add"][x][y]] == traw["add"][mapping[x]][mapping[y]], "arrow does not preserve addition")
                        if "multiply" in sraw:
                            require(mapping[sraw["multiply"][x][y]] == traw["multiply"][mapping[x]][mapping[y]], "arrow does not preserve multiplication")
                if "one" in sraw:
                    require(mapping[sraw["one"]] == traw["one"], "ring arrow does not preserve one")
            else:
                for x in range(src["n"]):
                    for y in range(src["n"]):
                        require(not sraw["leq"][x][y] or traw["leq"][mapping[x]][mapping[y]], "arrow is not monotone")
                expected_matrix, expected_offset = [], []
                for upset in dst["upsets"]:
                    preimage = [i for i, y in enumerate(mapping) if y in upset]
                    row = [0] * src["dimension"]
                    constant = 0
                    if len(preimage) == src["n"]:
                        constant = 1
                    elif preimage:
                        require(preimage in src["upsets"], "inverse image is not a proper upset")
                        row[src["upsets"].index(preimage)] = 1
                    expected_matrix.append(row)
                    expected_offset.append(constant)
                require(coefficients == expected_matrix and offset == expected_offset, "native order map differs from inverse-image coordinate selection")
            for i, point in enumerate(src["points"]):
                require(apply_native(arrow, point, dst) == dst["points"][mapping[i]], "native arrow does not intertwine its semantic map")
        else:
            images = matrix(raw["images"], src["n"], dst["original_dimension"], rational, "polytope images")
            source_rows = [[1] + p for p in src["original"]]
            require(rank([[1] + p + q for p, q in zip(src["original"], images)]) == rank(source_rows), "polytope arrow violates affine dependencies")
            require(all(hull_member(p, dst["original"]) for p in images), "polytope arrow image lies outside the target hull")
            to_native, native_offset = affine_coefficients(dst["points"], dst["original"])
            for point, original_image in zip(src["points"], images):
                native_image = apply_native(arrow, point, dst)
                recovered = [sum((v*x for v, x in zip(row, native_image)), Fraction(0)) + b for row, b in zip(to_native, native_offset)]
                require(recovered == original_image, "native affine arrow does not intertwine its semantic prescription")
                require(hull_member(native_image, dst["points"]), "native affine arrow leaves the target hull")
        arrows[name] = arrow
    return arrows


def compose_path(source, path, objects, arrows):
    require(type(source) is str and source in objects, "equation source does not exist")
    array(path, "path")
    dimension = objects[source]["dimension"]
    coefficients = [[Fraction(int(i == j)) for j in range(dimension)] for i in range(dimension)]
    offset = [Fraction(0)] * dimension
    current = source
    for name in path:
        require(type(name) is str and name in arrows, "path arrow does not exist")
        arrow = arrows[name]
        require(arrow["source"] == current, "path arrow endpoints do not compose")
        next_matrix = [[sum((arrow["matrix"][i][k] * coefficients[k][j] for k in range(len(coefficients))), Fraction(0))
                        for j in range(dimension)] for i in range(len(arrow["matrix"]))]
        next_offset = [sum((v*x for v, x in zip(row, offset)), Fraction(0)) + b for row, b in zip(arrow["matrix"], arrow["offset"])]
        current = arrow["target"]
        if objects[current]["kind"] == "abelian":
            next_matrix = [[v % modulus for v in row] for row, modulus in zip(next_matrix, objects[current]["moduli"])]
            next_offset = [v % modulus for v, modulus in zip(next_offset, objects[current]["moduli"])]
        coefficients, offset = next_matrix, next_offset
    return {"source": source, "target": current, "matrix": coefficients, "offset": offset}


def obligation_records(spec, cert, key):
    wanted = array(spec.get(key, []), "input " + key)
    supplied = array(cert[key if key != "dimension_claims" else "dimensions"], "certificate " + key)
    require(len(wanted) == len(supplied), key + " record count differs")
    seen = set()
    for item in wanted:
        require(type(item) is dict and type(item.get("id")) is str, "obligation requires a string id")
        require(item["id"] not in seen, "duplicate obligation id")
        seen.add(item["id"])
    return zip(wanted, supplied)


def verify_equations(spec, cert, objects, arrows):
    records, observations = [], []
    for obligation, claimed in obligation_records(spec, cert, "equations"):
        record(obligation, ("id", "source", "left", "right"), ("role",), "equation")
        if "role" in obligation:
            require(obligation["role"] == "naturality", "unsupported equation role")
        record(claimed, ("id", "valid", "scope", "left_matrix", "left_offset", "right_matrix", "right_offset", "witness"), where="equation certificate")
        source = obligation["source"]
        left = compose_path(source, obligation["left"], objects, arrows)
        right = compose_path(source, obligation["right"], objects, arrows)
        require(left["target"] == right["target"], "equation path targets differ")
        target = objects[left["target"]]
        valid = left["matrix"] == right["matrix"] and left["offset"] == right["offset"]
        witness = None
        results = []
        for index, point in enumerate(objects[source]["points"]):
            lvalue, rvalue = apply_native(left, point, target), apply_native(right, point, target)
            equal = lvalue == rvalue
            results.append({"index": index, "left": lvalue, "right": rvalue, "equal": equal})
            if not equal and witness is None:
                witness = {"index": index, "left": lvalue, "right": rvalue}
        require(valid == (witness is None), "path identity is not faithfully determined by the certified points")
        expected = {"id": obligation["id"], "valid": valid,
                    "scope": "order_envelope" if objects[source]["kind"] == "poset" else "full_native_domain",
                    "left_matrix": left["matrix"], "left_offset": left["offset"], "right_matrix": right["matrix"], "right_offset": right["offset"], "witness": witness}
        matches(claimed, expected, "equation " + obligation["id"])
        records.append(emit(expected))
        observations.append(emit({"id": obligation["id"], "source": source, "left": obligation["left"], "right": obligation["right"], "results": results}))
    return records, observations


def group_multiple(raw, element, count):
    result = raw["zero"]
    while count:
        if count & 1:
            result = raw["add"][result][element]
        element = raw["add"][element][element]
        count //= 2
    return result


def section_exists(graw, qraw, quotient, projection):
    """Exhaust the images of all declared cyclic generators of the quotient."""
    index_by_point = {tuple(point): i for i, point in enumerate(quotient["points"])}
    candidate_lifts = []
    for axis, modulus in enumerate(quotient["moduli"]):
        generator = [0] * quotient["dimension"]
        generator[axis] = 1
        qindex = index_by_point[tuple(generator)]
        candidates = [g for g, q in enumerate(projection) if q == qindex and group_multiple(graw, g, modulus) == graw["zero"]]
        if not candidates:
            return False
        candidate_lifts.append(candidates)
    for generator_images in itertools.product(*candidate_lifts):
        values = []
        for point in quotient["points"]:
            value = graw["zero"]
            for coordinate, image in zip(point, generator_images):
                value = graw["add"][value][group_multiple(graw, image, coordinate)]
            values.append(value)
        if all(projection[g] == q for q, g in enumerate(values)):
            # The generator order conditions and commutativity prove this is
            # additive, but checking its finite table gives a second test.
            if all(values[qraw["add"][x][y]] == graw["add"][values[x]][values[y]]
                   for x in range(len(values)) for y in range(len(values))):
                return True
    return False


def validate_section(section, graw, qraw, middle, quotient, projection):
    record(section, ("map", "matrix"), where="section")
    mapping = vector(section["map"], quotient["n"], lambda x: integer(x, 0, middle["n"]-1), "section map")
    coefficients = matrix(section["matrix"], middle["dimension"], quotient["dimension"], integer, "section matrix")
    require(mapping[qraw["zero"]] == graw["zero"], "section does not preserve zero")
    require(all(projection[g] == q for q, g in enumerate(mapping)), "section is not a right inverse")
    for q in range(quotient["n"]):
        for r in range(quotient["n"]):
            require(mapping[qraw["add"][q][r]] == graw["add"][mapping[q]][mapping[r]], "section is not additive")
    for row, modulus in zip(coefficients, middle["moduli"]):
        require(all((a*m) % modulus == 0 for a, m in zip(row, quotient["moduli"])), "section matrix is not well-defined")
    native = {"matrix": coefficients, "offset": [0] * middle["dimension"]}
    for q, point in enumerate(quotient["points"]):
        require(apply_native(native, point, middle) == middle["points"][mapping[q]], "section matrix does not realize its map")
    return {"map": mapping, "matrix": coefficients}


def verify_sequences(spec, cert, objects):
    records = []
    for obligation, claimed in obligation_records(spec, cert, "exact_sequences"):
        record(obligation, ("id", "kernel", "middle", "quotient", "inclusion", "projection"), where="exact sequence")
        record(claimed, ("id", "valid", "injective", "surjective", "image", "kernel", "fibers", "split", "section", "transversal", "cocycle", "twist_verified"), where="exact sequence certificate")
        names = [obligation[key] for key in ("kernel", "middle", "quotient")]
        require(all(type(name) is str and name in objects and objects[name]["kind"] == "abelian" for name in names), "exact sequence requires group endpoints")
        kname, gname, qname = names
        inclusion_name, projection_name = obligation["inclusion"], obligation["projection"]
        require(type(inclusion_name) is str and inclusion_name in spec["arrows"] and type(projection_name) is str and projection_name in spec["arrows"], "exact sequence arrows do not exist")
        inclusion_raw, projection_raw = spec["arrows"][inclusion_name], spec["arrows"][projection_name]
        require(inclusion_raw["source"] == kname and inclusion_raw["target"] == gname and projection_raw["source"] == gname and projection_raw["target"] == qname, "exact sequence arrow endpoints differ")
        inclusion, projection = inclusion_raw["map"], projection_raw["map"]
        kraw, graw, qraw = (spec["objects"][name] for name in names)
        require(all("multiply" not in raw for raw in (kraw, graw, qraw)),
                "exact sequence obligations use the additive group profile, not unital rings")
        kernel_obj, middle, quotient = (objects[name] for name in names)
        image = sorted(set(inclusion))
        kernel = [g for g, q in enumerate(projection) if q == qraw["zero"]]
        fibers = [[g for g, value in enumerate(projection) if value == q] for q in range(quotient["n"])]
        injective = len(image) == kernel_obj["n"]
        surjective = all(bool(fiber) for fiber in fibers)
        valid = injective and surjective and image == kernel
        split, section, transversal, cocycle, twist = None, None, None, None, False
        if valid:
            split = section_exists(graw, qraw, quotient, projection)
            if split:
                require(claimed["section"] is not None, "a splitting certificate requires a section")
                section = validate_section(claimed["section"], graw, qraw, middle, quotient, projection)
            else:
                require(claimed["section"] is None, "a nonsplit sequence cannot supply a section")
            transversal = [min(fiber) for fiber in fibers]
            transversal[qraw["zero"]] = graw["zero"]
            preimage = {g: k for k, g in enumerate(inclusion)}
            cocycle = []
            for q in range(quotient["n"]):
                row = []
                for r in range(quotient["n"]):
                    combined = graw["add"][transversal[q]][transversal[r]]
                    difference = graw["add"][combined][middle["inverse"][transversal[qraw["add"][q][r]]]]
                    require(difference in preimage, "transversal difference does not lie in the kernel")
                    row.append(preimage[difference])
                cocycle.append(row)
            reconstruction = {(k, q): graw["add"][inclusion[k]][transversal[q]] for k in range(kernel_obj["n"]) for q in range(quotient["n"])}
            twist = len(reconstruction) == middle["n"] and len(set(reconstruction.values())) == middle["n"]
            for q, r, s in itertools.product(range(quotient["n"]), repeat=3):
                lhs = kraw["add"][cocycle[q][r]][cocycle[qraw["add"][q][r]][s]]
                rhs = kraw["add"][cocycle[r][s]][cocycle[q][qraw["add"][r][s]]]
                twist = twist and lhs == rhs
            for (k, q), g in reconstruction.items():
                for (l, r), h in reconstruction.items():
                    twisted_k = kraw["add"][kraw["add"][k][l]][cocycle[q][r]]
                    twist = twist and reconstruction[(twisted_k, qraw["add"][q][r])] == graw["add"][g][h]
            require(twist, "twisted product reconstruction failed")
        expected = {"id": obligation["id"], "valid": valid, "injective": injective, "surjective": surjective,
                    "image": image, "kernel": kernel, "fibers": fibers, "split": split, "section": section,
                    "transversal": transversal, "cocycle": cocycle, "twist_verified": twist}
        matches(claimed, expected, "exact sequence " + obligation["id"])
        records.append(emit(expected))
    return records


def verify_adjunctions(spec, cert, objects):
    records = []
    for obligation, claimed in obligation_records(spec, cert, "adjunctions"):
        record(obligation, ("id", "left", "right"), where="adjunction")
        record(claimed, ("id", "valid", "witness", "closure", "interior", "fixed_source", "fixed_target", "image_right", "image_left"), where="adjunction certificate")
        left_name, right_name = obligation["left"], obligation["right"]
        require(type(left_name) is str and left_name in spec["arrows"] and type(right_name) is str and right_name in spec["arrows"], "adjunction arrows do not exist")
        left, right = spec["arrows"][left_name], spec["arrows"][right_name]
        require(left["source"] == right["target"] and left["target"] == right["source"], "adjunction endpoints do not reverse")
        src, dst = objects[left["source"]], objects[left["target"]]
        require(src["kind"] == "poset", "adjunction requires posets")
        sleq, tleq = spec["objects"][left["source"]]["leq"], spec["objects"][left["target"]]["leq"]
        lmap, rmap = left["map"], right["map"]
        witness = None
        for x in range(src["n"]):
            for y in range(dst["n"]):
                ltruth, rtruth = tleq[lmap[x]][y], sleq[x][rmap[y]]
                if ltruth != rtruth and witness is None:
                    witness = {"x": x, "y": y, "left_leq": ltruth, "right_leq": rtruth}
        valid = witness is None
        closure = [rmap[lmap[x]] for x in range(src["n"])]
        interior = [lmap[rmap[y]] for y in range(dst["n"])]
        fixed_source = [x for x, value in enumerate(closure) if x == value]
        fixed_target = [y for y, value in enumerate(interior) if y == value]
        image_right, image_left = sorted(set(rmap)), sorted(set(lmap))
        if valid:
            require(all(closure[closure[x]] == closure[x] for x in range(src["n"])), "closure is not idempotent")
            require(all(interior[interior[y]] == interior[y] for y in range(dst["n"])), "interior is not idempotent")
            require(fixed_source == image_right and fixed_target == image_left, "adjoint fixed sets differ from their images")
            for upset in src["upsets"]:
                inverse = {x for x in range(src["n"]) if closure[x] in upset}
                require(set(upset) <= inverse, "unit fails on the full inclusion-order envelope")
            for upset in dst["upsets"]:
                inverse = {y for y in range(dst["n"]) if interior[y] in upset}
                require(inverse <= set(upset), "counit fails on the full inclusion-order envelope")
        expected = {"id": obligation["id"], "valid": valid, "witness": witness, "closure": closure, "interior": interior,
                    "fixed_source": fixed_source, "fixed_target": fixed_target, "image_right": image_right, "image_left": image_left}
        matches(claimed, expected, "adjunction " + obligation["id"])
        records.append(expected)
    return records


def fiber_generators(left_points, right_points, left_images, right_images):
    nl, nr = len(left_points), len(right_points)
    a = [[Fraction(1)] * nl + [Fraction(0)] * nr,
         [Fraction(0)] * nl + [Fraction(1)] * nr]
    for coord in range(len(left_images[0])):
        a.append([p[coord] for p in left_images] + [-p[coord] for p in right_images])
    b = [Fraction(1), Fraction(1)] + [Fraction(0)] * (len(a) - 2)
    support_size = rank(a)
    generated = set()
    for support in itertools.combinations(range(nl + nr), support_size):
        solution = unique_solution([[row[j] for j in support] for row in a], b)
        if solution is None or any(coefficient < 0 for coefficient in solution):
            continue
        weights = [Fraction(0)] * (nl + nr)
        for index, coefficient in zip(support, solution):
            weights[index] = coefficient
        left = [sum((weights[i] * p[j] for i, p in enumerate(left_points)), Fraction(0)) for j in range(len(left_points[0]))]
        right = [sum((weights[nl+i] * p[j] for i, p in enumerate(right_points)), Fraction(0)) for j in range(len(right_points[0]))]
        generated.add(tuple(left + right))
    return [list(point) for point in sorted(generated)]


def verify_pullbacks(spec, cert, objects, arrows):
    records = []
    for obligation, claimed in obligation_records(spec, cert, "pullbacks"):
        record(obligation, ("id", "apex", "left", "right", "base", "to_left", "to_right", "left_to_base", "right_to_base"), where="pullback")
        record(claimed, ("id", "valid", "commutes", "injective", "onto", "fiber_generators", "comparison_rank"), where="pullback certificate")
        names = [obligation[key] for key in ("apex", "left", "right", "base")]
        require(all(type(name) is str and name in objects and objects[name]["kind"] == "polytope" for name in names), "pullback requires polytope endpoints")
        aname, lname, rname, bname = names
        arrow_names = [obligation[key] for key in ("to_left", "to_right", "left_to_base", "right_to_base")]
        require(all(type(name) is str and name in arrows for name in arrow_names), "pullback arrow does not exist")
        al, ar, lb, rb = [arrows[name] for name in arrow_names]
        for arrow, pair in zip((al, ar, lb, rb), ((aname, lname), (aname, rname), (lname, bname), (rname, bname))):
            require((arrow["source"], arrow["target"]) == pair, "pullback arrow endpoints differ")
        apex, left, right, base = [objects[name] for name in names]
        lp = [apply_native(al, p, left) for p in apex["points"]]
        rp = [apply_native(ar, p, right) for p in apex["points"]]
        comparison = [p + q for p, q in zip(lp, rp)]
        commutes = all(apply_native(lb, p, base) == apply_native(rb, q, base) for p, q in zip(lp, rp))
        comparison_rank = affine_rank(comparison)
        injective = comparison_rank == apex["dimension"]
        limages = [apply_native(lb, p, base) for p in left["points"]]
        rimages = [apply_native(rb, p, base) for p in right["points"]]
        generators = fiber_generators(left["points"], right["points"], limages, rimages)
        onto = all(hull_member(p, generators) for p in comparison) and all(hull_member(p, comparison) for p in generators)
        expected = {"id": obligation["id"], "valid": commutes and injective and onto, "commutes": commutes,
                    "injective": injective, "onto": onto, "fiber_generators": generators, "comparison_rank": comparison_rank}
        matches(claimed, expected, "pullback " + obligation["id"])
        records.append(emit(expected))
    return records


def chain_order(spec, name, objects):
    require(type(name) is str and name in objects and objects[name]["kind"] == "poset", "dimension proof requires a poset")
    raw, obj = spec["objects"][name], objects[name]
    leq = raw["leq"]
    require(all(leq[x][y] or leq[y][x] for x in range(obj["n"]) for y in range(obj["n"])), "dimension proof requires a chain")
    return sorted(range(obj["n"]), key=lambda x: sum(leq[y][x] for y in range(obj["n"])))


def verify_dimensions(spec, cert, objects):
    records = []
    for obligation, claimed in obligation_records(spec, cert, "dimension_claims"):
        kind = obligation.get("kind")
        if kind == "threshold_family":
            record(obligation, ("id", "kind", "source", "arrows"), where="threshold dimension claim")
            record(claimed, ("id", "kind", "lower", "upper", "optimal", "individual_max", "source", "thresholds"), where="threshold dimension certificate")
            source = obligation["source"]
            order = chain_order(spec, source, objects)
            for object_name in objects:
                chain_order(spec, object_name, objects)
            require(len(order) >= 2, "threshold family needs at least two chain elements")
            family = array(obligation["arrows"], "threshold family")
            require(len(family) == len(order) - 1, "threshold family must list every proper threshold")
            for cut, arrow_name in enumerate(family, 1):
                require(type(arrow_name) is str and arrow_name in spec["arrows"], "threshold arrow does not exist")
                arrow = spec["arrows"][arrow_name]
                require(arrow["source"] == source, "threshold arrow has the wrong source")
                target_order = chain_order(spec, arrow["target"], objects)
                require(len(target_order) == 2, "threshold target must be a two-element chain")
                require([arrow["map"][i] for i in order] == [target_order[0]] * cut + [target_order[1]] * (len(order) - cut), "arrow family is not in proper threshold order")
            lower = len(order) - 1
            upper = max((obj["dimension"] for obj in objects.values()), default=0)
            require(upper >= lower, "certified dimensions contradict the threshold lower bound")
            expected = {"id": obligation["id"], "kind": kind, "lower": lower, "upper": upper,
                        "optimal": lower == upper, "individual_max": 1, "source": source, "thresholds": lower}
        elif kind == "affine_collision":
            record(obligation, ("id", "kind", "arrow"), where="collision dimension claim")
            record(claimed, ("id", "kind", "lower", "upper", "optimal", "individual_max", "arrow"), where="collision dimension certificate")
            arrow_name = obligation["arrow"]
            require(type(arrow_name) is str and arrow_name in spec["arrows"], "collision arrow does not exist")
            arrow = spec["arrows"][arrow_name]
            source_order = chain_order(spec, arrow["source"], objects)
            chain_order(spec, arrow["target"], objects)
            image_count = len(set(arrow["map"]))
            require(1 < image_count < len(source_order), "collision proof requires a nonconstant noninjective chain map")
            upper = objects[arrow["source"]]["dimension"]
            require(upper >= 2, "certified dimensions contradict the affine collision bound")
            expected = {"id": obligation["id"], "kind": kind, "lower": 2, "upper": upper,
                        "optimal": upper == 2, "individual_max": 1, "arrow": arrow_name}
        else:
            fail("unsupported dimension proof kind")
        matches(claimed, expected, "dimension proof " + obligation["id"])
        records.append(expected)
    return records


def verify(spec, cert):
    """Return independent observations, or raise ValueError on any invalid input."""
    json_types(spec)
    json_types(cert)
    record(spec, ("schema", "id", "title", "objects", "arrows"),
           ("equations", "exact_sequences", "adjunctions", "pullbacks", "dimension_claims"), "input")
    record(cert, ("schema", "input_sha256", "id", "status", "objects", "arrows", "equations", "exact_sequences", "adjunctions", "pullbacks", "dimensions"), where="certificate")
    require(spec["schema"] == "Q77/1", "unsupported input schema")
    require(cert["schema"] == "Q77/certificate/1", "unsupported certificate schema")
    text(spec["id"], "input id")
    text(spec["title"], "input title")
    require(cert["id"] == spec["id"], "certificate id differs from input id")
    bound_hash = hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
    require(cert["input_sha256"] == bound_hash, "certificate input hash differs")
    objects = validate_objects(spec, cert)
    arrows = validate_arrows(spec, cert, objects)
    equations, paths = verify_equations(spec, cert, objects, arrows)
    sequences = verify_sequences(spec, cert, objects)
    adjunctions = verify_adjunctions(spec, cert, objects)
    pullbacks = verify_pullbacks(spec, cert, objects, arrows)
    verify_dimensions(spec, cert, objects)
    status = "realized" if all(item["valid"] for item in equations + sequences + adjunctions + pullbacks) else "obstructed"
    require(cert["status"] == status, "certificate status differs from independently verified obligations")
    return {"id": spec["id"], "status": status, "paths": paths, "exact_sequences": sequences, "adjunctions": adjunctions}


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def read_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=reject_duplicate_keys,
                         parse_constant=lambda value: fail("nonfinite JSON number: " + value))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("certificate")
    parser.add_argument("--observations")
    arguments = parser.parse_args(argv)
    try:
        observations = verify(read_json(arguments.input), read_json(arguments.certificate))
        if arguments.observations:
            with open(arguments.observations, "w", encoding="utf-8") as handle:
                json.dump(observations, handle, ensure_ascii=False, sort_keys=True, indent=2)
                handle.write("\n")
        print(json.dumps({"valid": True, "id": observations["id"], "status": observations["status"]}, ensure_ascii=False, sort_keys=True))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OSError, OverflowError, RecursionError) as error:
        print(json.dumps({"valid": False, "error": str(error)}, ensure_ascii=False, sort_keys=True))
        return 1


if __name__ == "__main__":
    sys.exit(main())
