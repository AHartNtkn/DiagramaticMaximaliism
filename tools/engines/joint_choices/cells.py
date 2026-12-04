#!/usr/bin/env python3
"""Derive and certify joint circle-mark selections from native cells.

Python 3.10+, standard library only.
The accepted native data are finite polygonal 2-CW complexes with a free,
orientation-preserving cyclic cellular action.  No quotient, transition,
individual selection, or obstruction is supplied to solve().
"""

from __future__ import annotations

import copy
from fractions import Fraction
from math import cos, gcd, lcm, pi, sin
from typing import Any


class NativeError(ValueError):
    """The native input does not meet the declared hypotheses."""


def require(test: bool, message: str) -> None:
    if not test:
        raise NativeError(message)


def _ids(records: list[Any], kind: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for rec in records:
        require(kind == "vertices" or isinstance(rec, dict), f"{kind}: cell records must be objects")
        key = rec if kind == "vertices" else rec.get("id")
        require(isinstance(key, str) and bool(key), f"{kind}: IDs must be nonempty strings")
        require(key not in result, f"{kind}: duplicate ID {key}")
        result[key] = rec
    return result


def _orbit_table(ids: dict[str, Any], action: dict[str, str], m: int,
                 kind: str) -> tuple[list[str], dict[str, tuple[str, int]]]:
    require(all(isinstance(key, str) and isinstance(value, str) for key, value in action.items()),
            f"{kind}: action IDs must be strings")
    require(set(action) == set(ids), f"{kind}: action domain must equal cell IDs")
    require(set(action.values()) == set(ids), f"{kind}: action must be a permutation")
    table: dict[str, tuple[str, int]] = {}
    reps: list[str] = []
    for key in sorted(ids):
        if key in table:
            continue
        orbit: list[str] = []
        current = key
        while current not in orbit:
            require(current not in table, f"{kind}: overlapping orbits")
            orbit.append(current)
            current = action[current]
        require(current == key and len(orbit) == m,
                f"{kind}: every cell orbit must have length m={m}")
        reps.append(key)
        for exponent, cell in enumerate(orbit):
            table[cell] = (key, exponent)
    return reps, table


def validate_native(data: dict[str, Any]) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    m = data.get("m")
    r = data.get("r")
    require(type(m) is int and m >= 1, "m must be a positive integer")
    require(type(r) is int, "r must be an integer")
    for kind in ("vertices", "edges", "faces"):
        require(isinstance(data.get(kind), list), f"{kind} must be a list")
    vertices = _ids(data["vertices"], "vertices")
    edges = _ids(data["edges"], "edges")
    faces = _ids(data["faces"], "faces")
    require(bool(vertices), "at least one vertex is required")
    for edge in edges.values():
        require(edge.get("src") in vertices and edge.get("dst") in vertices,
                f"edge {edge['id']}: unknown endpoint")
    for face in faces.values():
        boundary = face.get("boundary")
        require(isinstance(boundary, list) and bool(boundary),
                f"face {face['id']}: a nonempty boundary word is required")
        endpoints: list[tuple[str, str]] = []
        for item in boundary:
            require(isinstance(item, list) and len(item) == 2,
                    f"face {face['id']}: boundary entries must be [edge, sign]")
            edge_id, sign = item
            require(edge_id in edges and type(sign) is int and sign in (-1, 1),
                    f"face {face['id']}: invalid oriented boundary edge")
            edge = edges[edge_id]
            endpoints.append((edge["src"], edge["dst"]) if sign == 1
                             else (edge["dst"], edge["src"]))
        for i, (_, dst) in enumerate(endpoints):
            require(dst == endpoints[(i + 1) % len(endpoints)][0],
                    f"face {face['id']}: boundary is not a closed edge walk")
    action = data.get("action")
    require(isinstance(action, dict), "action must be a dictionary")
    reps: dict[str, list[str]] = {}
    tables: dict[str, dict[str, tuple[str, int]]] = {}
    for kind, records in (("vertices", vertices), ("edges", edges), ("faces", faces)):
        require(isinstance(action.get(kind), dict), f"action.{kind} must be a dictionary")
        reps[kind], tables[kind] = _orbit_table(records, action[kind], m, kind)
    for edge_id, edge in edges.items():
        image = edges[action["edges"][edge_id]]
        require(image["src"] == action["vertices"][edge["src"]]
                and image["dst"] == action["vertices"][edge["dst"]],
                f"action fails edge incidence at {edge_id}")
    for face_id, face in faces.items():
        image = faces[action["faces"][face_id]]
        expected = [[action["edges"][edge], sign] for edge, sign in face["boundary"]]
        require(image["boundary"] == expected,
                f"action fails the parameterized boundary word at {face_id}")
    neighbours: dict[str, set[str]] = {v: set() for v in vertices}
    for edge in edges.values():
        neighbours[edge["src"]].add(edge["dst"])
        neighbours[edge["dst"]].add(edge["src"])
    seen = {next(iter(vertices))}
    queue = list(seen)
    for vertex in queue:
        for neighbour in neighbours[vertex]:
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append(neighbour)
    require(len(seen) == len(vertices), "the native 1-skeleton must be connected")
    return {"m": m, "r": r % m, "vertices": vertices, "edges": edges,
            "faces": faces, "action": action, "reps": reps, "tables": tables}


def _advance(cell: str, exponent: int, action: dict[str, str], m: int) -> str:
    for _ in range(exponent % m):
        cell = action[cell]
    return cell


def compile_native(data: dict[str, Any]) -> dict[str, Any]:
    """Derive quotient incidences and the integral obstruction from native cells."""
    native = validate_native(data)
    m, r = native["m"], native["r"]
    vreps, ereps, freps = (native["reps"][kind] for kind in ("vertices", "edges", "faces"))
    vtable, etable, ftable = (native["tables"][kind] for kind in ("vertices", "edges", "faces"))
    eindex = {edge: i for i, edge in enumerate(ereps)}
    quotient_edges: list[dict[str, Any]] = []
    for rep in ereps:
        edge = native["edges"][rep]
        src_rep, src_exponent = vtable[edge["src"]]
        normalized = _advance(rep, -src_exponent, native["action"]["edges"], m)
        normal_edge = native["edges"][normalized]
        require(normal_edge["src"] == src_rep, "internal edge normalization failure")
        dst_rep, shift = vtable[normal_edge["dst"]]
        quotient_edges.append({"id": rep, "src": src_rep, "dst": dst_rep,
                               "native_lift": normalized, "shift": shift})
    matrix: list[list[int]] = []
    quotient_faces: list[dict[str, Any]] = []
    for rep in freps:
        word = [[etable[e][0], sign] for e, sign in native["faces"][rep]["boundary"]]
        row = [0] * len(ereps)
        for edge, sign in word:
            row[eindex[edge]] += sign
        matrix.append(row)
        quotient_faces.append({"id": rep, "boundary": word})
    shifts = [edge["shift"] for edge in quotient_edges]
    phase_numerators = [r * shift for shift in shifts]
    boundary_sums = [sum(value * a for value, a in zip(row, phase_numerators))
                     for row in matrix]
    require(all(value % m == 0 for value in boundary_sums),
            "native face lift did not close modulo m")
    obstruction = [value // m for value in boundary_sums]
    return {"m": m, "r": r, "vertices": vreps, "edges": quotient_edges,
            "faces": quotient_faces, "D": matrix, "a": phase_numerators,
            "c": obstruction,
            "native_cell_counts": {kind: len(native[kind]) for kind in ("vertices", "edges", "faces")}}


def _identity(n: int) -> list[list[int]]:
    return [[int(i == j) for j in range(n)] for i in range(n)]


def diagonalize(matrix: list[list[int]], ncols: int | None = None
                ) -> tuple[list[list[int]], list[list[int]], list[list[int]]]:
    """Return integer U,A',V with U A V=A' diagonal; U,V unimodular.

    The positive diagonal entries need not be in divisibility order.  Euclidean
    row and column operations suffice for solving the lattice membership problem.
    """
    nrows = len(matrix)
    ncols = len(matrix[0]) if nrows else (ncols or 0)
    require(all(len(row) == ncols and all(type(x) is int for x in row) for row in matrix),
            "integer matrix must be rectangular")
    a = copy.deepcopy(matrix)
    u, v = _identity(nrows), _identity(ncols)

    def swap_rows(i: int, j: int) -> None:
        a[i], a[j] = a[j], a[i]
        u[i], u[j] = u[j], u[i]

    def add_row(i: int, j: int, factor: int) -> None:
        a[i] = [x + factor * y for x, y in zip(a[i], a[j])]
        u[i] = [x + factor * y for x, y in zip(u[i], u[j])]

    def swap_cols(i: int, j: int) -> None:
        for row in a:
            row[i], row[j] = row[j], row[i]
        for row in v:
            row[i], row[j] = row[j], row[i]

    def add_col(i: int, j: int, factor: int) -> None:
        for row in a:
            row[i] += factor * row[j]
        for row in v:
            row[i] += factor * row[j]

    for k in range(min(nrows, ncols)):
        candidates = [(abs(a[i][j]), i, j) for i in range(k, nrows)
                      for j in range(k, ncols) if a[i][j]]
        if not candidates:
            break
        _, i, j = min(candidates)
        swap_rows(k, i)
        swap_cols(k, j)
        while True:
            below = next((i for i in range(k + 1, nrows) if a[i][k]), None)
            if below is not None:
                add_row(below, k, -(a[below][k] // a[k][k]))
                if a[below][k]:
                    swap_rows(below, k)
                continue
            right = next((j for j in range(k + 1, ncols) if a[k][j]), None)
            if right is not None:
                add_col(right, k, -(a[k][right] // a[k][k]))
                if a[k][right]:
                    swap_cols(right, k)
                continue
            break
        if a[k][k] < 0:
            a[k] = [-x for x in a[k]]
            u[k] = [-x for x in u[k]]
    return u, a, v


def _matvec(matrix: list[list[int]], vector: list[int]) -> list[int]:
    return [sum(a * b for a, b in zip(row, vector)) for row in matrix]


def _certificate_fraction(value: Any) -> Fraction:
    require(type(value) in (str, int), "certificate rationals must be strings or exact integers")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise NativeError("invalid rational in certificate") from error


def solve(data: dict[str, Any]) -> dict[str, Any]:
    quotient = compile_native(data)
    matrix, obstruction = quotient["D"], quotient["c"]
    ncols = len(quotient["edges"])
    u, diagonal, v = diagonalize(matrix, ncols)
    transformed = _matvec(u, obstruction)
    rank = sum(1 for i in range(min(len(matrix), ncols)) if diagonal[i][i])
    require(all(value == 0 for value in transformed[rank:]),
            "internal error: a Bockstein obstruction cannot have a free part")
    minimum = 1
    characters: list[dict[str, Any]] = []
    for i in range(rank):
        d = diagonal[i][i]
        evaluation = Fraction(transformed[i], d)
        minimum = lcm(minimum, evaluation.denominator)
        if evaluation.denominator != 1:
            characters.append({"coefficients": [str(Fraction(value, d)) for value in u[i]],
                               "evaluation": str(evaluation),
                               "order": evaluation.denominator})
    require(quotient["m"] % minimum == 0, "internal error: obstruction order must divide m")
    w = [0] * ncols
    for i in range(rank):
        numerator = -minimum * transformed[i]
        require(numerator % diagonal[i][i] == 0, "internal integer-solution failure")
        w[i] = numerator // diagonal[i][i]
    corrections = _matvec(v, w)
    certificate = {"format": "circle-selection-v1", "quotient": quotient,
                   "singleton": minimum == 1, "minimum_distinct_marks": minimum,
                   "edge_corrections": corrections, "dual_characters": characters,
                   "scope": "continuous equivariant exact-k distinct circle marks"}
    check_certificate(data, certificate)
    return certificate


def check_certificate(data: dict[str, Any], certificate: dict[str, Any]) -> dict[str, Any]:
    """Verify native derivation, a construction, and dual lower bounds exactly.

    This checker does not call diagonalize() or solve().
    """
    require(isinstance(certificate, dict), "certificate must be an object")
    quotient = compile_native(data)
    require(certificate.get("format") == "circle-selection-v1", "unknown certificate format")
    require(certificate.get("quotient") == quotient, "derived quotient differs from certificate")
    minimum = certificate.get("minimum_distinct_marks")
    require(type(minimum) is int and minimum >= 1, "invalid minimum")
    require(certificate.get("singleton") is (minimum == 1), "incorrect singleton verdict")
    corrections = certificate.get("edge_corrections")
    require(isinstance(corrections, list) and len(corrections) == len(quotient["edges"])
            and all(type(x) is int for x in corrections), "invalid edge corrections")
    require(_matvec(quotient["D"], corrections) == [-minimum * value for value in quotient["c"]],
            "construction fails a face winding equation")
    characters = certificate.get("dual_characters")
    require(isinstance(characters, list), "dual_characters must be a list")
    lower = 1
    for character in characters:
        require(isinstance(character, dict), "dual character must be an object")
        raw_coefficients = character.get("coefficients")
        require(isinstance(raw_coefficients, list), "dual character coefficients must be a list")
        coefficients = [_certificate_fraction(value) for value in raw_coefficients]
        require(len(coefficients) == len(quotient["faces"]), "dual character has wrong length")
        for col in range(len(quotient["edges"])):
            value = sum((coef * row[col] for coef, row in zip(coefficients, quotient["D"])), Fraction())
            require(value.denominator == 1, "dual character does not annihilate integral edge changes")
        evaluation = sum((coef * value for coef, value in zip(coefficients, quotient["c"])), Fraction())
        require(evaluation == _certificate_fraction(character.get("evaluation")), "incorrect character evaluation")
        require(type(character.get("order")) is int and character["order"] == evaluation.denominator,
                "incorrect character order")
        lower = lcm(lower, evaluation.denominator)
    require(lower == minimum, "dual lower bound and constructive upper bound differ")
    native_checks = check_native_section(data, certificate)
    return {"valid": True, "minimum_distinct_marks": minimum, "singleton": minimum == 1,
            "dual_lower_bound": lower, "native_checks": native_checks}


def _section_context(data: dict[str, Any], certificate: dict[str, Any]) -> dict[str, Any]:
    native = validate_native(data)
    quotient = certificate["quotient"]
    index = {edge["id"]: i for i, edge in enumerate(quotient["edges"])}
    qedges = {edge["id"]: edge for edge in quotient["edges"]}
    return {"native": native, "quotient": quotient, "index": index, "qedges": qedges,
            "k": certificate["minimum_distinct_marks"], "n": certificate["edge_corrections"]}


def _vertex_phase(context: dict[str, Any], vertex: str) -> Fraction:
    native = context["native"]
    require(vertex in native["vertices"], "unknown native vertex")
    exponent = native["tables"]["vertices"][vertex][1]
    return Fraction(context["k"] * native["r"] * exponent, native["m"])


def _edge_increment(context: dict[str, Any], edge_id: str) -> Fraction:
    native = context["native"]
    rep = native["tables"]["edges"][edge_id][0]
    shift = context["qedges"][rep]["shift"]
    correction = context["n"][context["index"][rep]]
    return Fraction(context["k"] * native["r"] * shift, native["m"]) + correction


def _edge_phase(context: dict[str, Any], edge_id: str, t: Fraction) -> Fraction:
    native = context["native"]
    require(edge_id in native["edges"] and 0 <= t <= 1, "invalid native edge coordinate")
    return _vertex_phase(context, native["edges"][edge_id]["src"]) + t * _edge_increment(context, edge_id)


def _face_phase(context: dict[str, Any], face_id: str, rho: Fraction, t: Fraction) -> Fraction:
    native = context["native"]
    require(face_id in native["faces"] and 0 <= rho <= 1 and 0 <= t <= 1,
            "invalid native disk coordinate")
    rep, exponent = native["tables"]["faces"][face_id]
    boundary = native["faces"][rep]["boundary"]
    first_edge, first_sign = boundary[0]
    start_vertex = native["edges"][first_edge]["src" if first_sign == 1 else "dst"]
    initial = _vertex_phase(context, start_vertex)
    position = t * len(boundary)
    index = min(position.numerator // position.denominator, len(boundary) - 1)
    local = position - index
    accumulated = sum((sign * _edge_increment(context, edge) for edge, sign in boundary[:index]), Fraction())
    edge, sign = boundary[index]
    boundary_phase = initial + accumulated + local * sign * _edge_increment(context, edge)
    translated = Fraction(context["k"] * native["r"] * exponent, native["m"])
    return initial + rho * (boundary_phase - initial) + translated


def native_readback(data: dict[str, Any], certificate: dict[str, Any],
                    kind: str, cell: str, coordinates: list[str] | None = None) -> dict[str, Any]:
    """Return exact phase fractions and numerical positions for a native point.

    Vertex: no coordinate. Edge: t in [0,1]. Face: rho,t in [0,1], with
    rho=0 the disk centre and rho=1 the boundary, equally timed boundary edges.
    For an untrusted certificate, call check_certificate() first; the CLI does so.
    """
    context = _section_context(data, certificate)
    coords = [Fraction(value) for value in (coordinates or [])]
    if kind == "vertex":
        require(not coords, "vertex coordinates must be empty")
        phase = _vertex_phase(context, cell)
    elif kind == "edge":
        require(len(coords) == 1, "edge requires t")
        phase = _edge_phase(context, cell, coords[0])
    elif kind == "face":
        require(len(coords) == 2, "face requires rho,t")
        phase = _face_phase(context, cell, coords[0], coords[1])
    else:
        raise NativeError("kind must be vertex, edge, or face")
    k = context["k"]
    angles = sorted(((phase + j) / k) % 1 for j in range(k))
    return {"kind": kind, "cell": cell, "coordinates": [str(x) for x in coords],
            "power_phase": str(phase % 1), "mark_phases": [str(angle) for angle in angles],
            "marks": [[cos(2 * pi * float(angle)), sin(2 * pi * float(angle))] for angle in angles]}


def check_native_section(data: dict[str, Any], certificate: dict[str, Any]) -> dict[str, int]:
    """Check affine phase formulas against every original edge and disk boundary."""
    context = _section_context(data, certificate)
    native = context["native"]
    weight = Fraction(context["k"] * native["r"], native["m"])
    for vertex in native["vertices"]:
        difference = _vertex_phase(context, native["action"]["vertices"][vertex]) - _vertex_phase(context, vertex) - weight
        require(difference.denominator == 1, "vertex equivariance fails")
    for edge_id, edge in native["edges"].items():
        require((_edge_phase(context, edge_id, Fraction(1)) - _vertex_phase(context, edge["dst"])).denominator == 1,
                "native edge endpoint fails")
        image = native["action"]["edges"][edge_id]
        require(_edge_increment(context, edge_id) == _edge_increment(context, image),
                "native edge equivariance slope fails")
        difference = _edge_phase(context, image, Fraction(0)) - _edge_phase(context, edge_id, Fraction(0)) - weight
        require(difference.denominator == 1, "native edge equivariance intercept fails")
    for face_id, face in native["faces"].items():
        winding = sum((sign * _edge_increment(context, edge) for edge, sign in face["boundary"]), Fraction())
        require(winding == 0, "native face has nonzero winding")
        length = len(face["boundary"])
        centre = _face_phase(context, face_id, Fraction(0), Fraction(0))
        require(_face_phase(context, face_id, Fraction(1), Fraction(0))
                == _face_phase(context, face_id, Fraction(1), Fraction(1)),
                "native disk has a nonzero real phase jump at its angular seam")
        for i, (edge_id, sign) in enumerate(face["boundary"]):
            start = _face_phase(context, face_id, Fraction(1), Fraction(i, length))
            end = _face_phase(context, face_id, Fraction(1), Fraction(i + 1, length))
            edge_start = _edge_phase(context, edge_id, Fraction(0 if sign == 1 else 1))
            require((start - edge_start).denominator == 1,
                    "native face/edge phase intercepts disagree")
            require(end - start == sign * _edge_increment(context, edge_id),
                    "native face/edge real phase slopes disagree")
            require(_face_phase(context, face_id, Fraction(0), Fraction(i, length)) == centre
                    and _face_phase(context, face_id, Fraction(0), Fraction(i + 1, length)) == centre,
                    "native disk centre depends on its angular coordinate")
        image = native["action"]["faces"][face_id]
        difference = _face_phase(context, image, Fraction(0), Fraction(0)) - centre - weight
        require(difference.denominator == 1, "native face equivariance centre phase fails")
        for i in range(length + 1):
            t = Fraction(i, length)
            boundary_difference = (_face_phase(context, image, Fraction(1), t)
                                   - _face_phase(context, face_id, Fraction(1), t) - weight)
            require(boundary_difference == difference,
                    "native face equivariance real phase coefficients differ")
        # On each boundary interval the phases are affine in t; radially they
        # are affine in rho.  The exact corner equalities above therefore prove
        # equal bilinear coefficients, not merely equality of sampled values
        # modulo one.  The seam and centre equalities prove disk continuity.
    return {"vertices": len(native["vertices"]), "edges": len(native["edges"]), "faces": len(native["faces"])}


def trace_selected_mark(data: dict[str, Any], certificate: dict[str, Any], start_vertex: str,
                        mark_index: int, operations: list[dict[str, Any]]) -> dict[str, Any]:
    """Track one prior choice through native edge paths and coordinate renamings.

    An operation is {"edge": ID, "sign": 1 or -1} or {"rename": integer}.
    mark_index uses native_readback()'s initial ascending phase order only;
    later steps follow that actual mark rather than sorting it again.
    The trace exposes when a closed mixed sequence changes the selected mark.
    """
    context = _section_context(data, certificate)
    native, k = context["native"], context["k"]
    require(start_vertex in native["vertices"], "unknown starting vertex")
    require(type(mark_index) is int and 0 <= mark_index < k, "mark_index must lie in 0..k-1")
    initial_marks = sorted(((_vertex_phase(context, start_vertex) + j) / k) % 1 for j in range(k))
    phase = initial_marks[mark_index]
    initial_phase = phase
    current = start_vertex
    states = [{"vertex": current, "selected_phase": str(phase), "operation": "initial"}]
    for operation in operations:
        require(isinstance(operation, dict), "operation must be an object")
        if "edge" in operation:
            require("rename" not in operation, "choose edge or rename")
            edge_id = operation["edge"]
            sign = operation.get("sign", 1)
            require(edge_id in native["edges"] and type(sign) is int and sign in (-1, 1), "invalid edge operation")
            edge = native["edges"][edge_id]
            src, dst = (edge["src"], edge["dst"]) if sign == 1 else (edge["dst"], edge["src"])
            require(current == src, "trace edge does not start at current native vertex")
            phase = (phase + sign * _edge_increment(context, edge_id) / k) % 1
            current = dst
        elif "rename" in operation:
            exponent = operation["rename"]
            require(type(exponent) is int, "rename exponent must be an integer")
            phase = (phase + Fraction(native["r"] * exponent, native["m"])) % 1
            current = _advance(current, exponent, native["action"]["vertices"], native["m"])
        else:
            raise NativeError("operation needs edge or rename")
        require((k * phase - _vertex_phase(context, current)).denominator == 1,
                "tracked mark left the certified repair")
        states.append({"vertex": current, "selected_phase": str(phase), "operation": operation})
    return {"states": states, "same_native_point": current == start_vertex,
            "same_selected_mark": phase == initial_phase,
            "history_needed_at_return": current == start_vertex and phase != initial_phase}
