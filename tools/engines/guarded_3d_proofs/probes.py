#!/usr/bin/env python3
"""Compact symbolic requests and a reproducible, independently checked catalogue.

Fixture labels are never passed to the constructor engine as dispatch keys.
The Desargues proof is an explicit supplied-DAG audit; the smaller constructive
probes use exhaustive bounded synthesis. The incidence countermodel is audited
in arbitrary projective-plane semantics, not Cartesian-coordinate semantics.
"""
from copy import deepcopy
from fractions import Fraction
from itertools import combinations
import argparse
import json
from pathlib import Path

from model import Term, serialize_dag


def parameter(name):
    return {"param": name}


def equal(left, right=0):
    return {"op": "=", "lhs": left, "rhs": right}


def conjunction(*args):
    return {"op": "and", "args": list(args)}


def point(*coordinates):
    return {"sort": "Point" if len(coordinates) == 2 else "Point3",
            "coordinates": list(coordinates)}


def axis_proportional(name, coefficients):
    return conjunction(*(equal(["-", ["*", ["entry", name, i], coefficients[j]],
                                      ["*", ["entry", name, j], coefficients[i]]])
                         for i, j in combinations(range(3), 2)))


def homogeneous_cross(left, right):
    """Polynomial exterior product; all entries are native scalar expressions."""
    return [["-", ["*", left[i], right[j]], ["*", left[j], right[i]]]
            for i, j in ((1, 2), (2, 0), (0, 1))]


def side_intersection_incidence(axis, a, b, aa, bb):
    def homogeneous(name):
        return [["coord", name, 0], ["coord", name, 1], 1]
    left = homogeneous_cross(homogeneous(a), homogeneous(b))
    right = homogeneous_cross(homogeneous(aa), homogeneous(bb))
    intersection = homogeneous_cross(left, right)
    return conjunction(
        {"op": "!=", "lhs": ["+", *(["square", x] for x in intersection)], "rhs": 0},
        equal(["+", *(["*", ["entry", axis, i], intersection[i]] for i in range(3))]))


def reciprocal_request(branches=2, guards=True):
    t = parameter("t")
    x = ["coord", "X", 0]
    return {
        "version": "Q107/1", "base_dimension": 2, "parameters": ["t"], "domain": True,
        "premises": {"O": point(0, 0), "L": {"sort": "Line", "coefficients": [0, 1, 0]},
                     "M": {"sort": "Line", "coefficients": [t, 1, -1]}},
        "guard_vocabulary": {"zero": equal(t)} if guards else {},
        "policy": {"constructors": ["meet"], "max_depth": 1, "max_branches": branches},
        "claim": {"binders": [{"name": "X", "sort": "Point"}],
                  "predicate": conjunction(equal(["coord", "X", 1]),
                      {"op": "or", "args": [conjunction(equal(t), equal(x)),
                          conjunction({"op": "!=", "lhs": t, "rhs": 0}, equal(["*", t, x], 1))]})}}


# Kept as an explicit alias for earlier test fixtures and command examples.
inverse_request = reciprocal_request


def leakage_control():
    spec = reciprocal_request()
    spec["guard_vocabulary"] = {"answer": deepcopy(spec["claim"]["predicate"])}
    cover = [{"guard": {"cells": [[True]]},
              "dag": serialize_dag({"X": Term("premise", (), "O")})}]
    return spec, cover


def _chart(chart):
    if chart is None:
        chart = (((1, 0), (0, 1)), (0, 0))
    matrix, offset = chart
    a, b = map(Fraction, matrix[0])
    c, d = map(Fraction, matrix[1])
    h, k = map(Fraction, offset)
    determinant = a*d-b*c
    if not determinant:
        raise ValueError("affine chart must have nonzero determinant")
    inverse = ((d/determinant, -b/determinant), (-c/determinant, a/determinant))
    return ((a, b), (c, d)), (h, k), inverse


def _literal(value):
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else str(value)


def _transform_point(coordinates, chart):
    matrix, offset, _ = _chart(chart)
    if matrix == ((1, 0), (0, 1)) and offset == (0, 0):
        return list(coordinates)
    return [["+", ["*", _literal(matrix[i][0]), coordinates[0]],
                   ["*", _literal(matrix[i][1]), coordinates[1]], _literal(offset[i])]
            for i in range(2)]


def _transform_line(coefficients, chart):
    _, offset, inverse = _chart(chart)
    a, b, c = coefficients
    new_a = ["+", ["*", _literal(inverse[0][0]), a], ["*", _literal(inverse[1][0]), b]]
    new_b = ["+", ["*", _literal(inverse[0][1]), a], ["*", _literal(inverse[1][1]), b]]
    new_c = ["-", ["-", c, ["*", new_a, _literal(offset[0])]],
               ["*", new_b, _literal(offset[1])]]
    return [new_a, new_b, new_c]


def _transported_metric(chart):
    _, _, inverse = _chart(chart)
    u, v = inverse[0]
    w, z = inverse[1]
    return [_literal(u*u+w*w), _literal(u*v+w*z), _literal(v*v+z*z)]


def desargues_request(chart=None):
    """A supplied spatial proof including repeated and ideal intersections.

    Its domain is t!=0 and t!=6/5. The claim tests incidence with actual
    homogeneous intersections of the declared triangle-side lines; no answer
    axis coefficients are supplied to the goal or construction.
    """
    t = parameter("t")
    _, offset, _ = _chart(chart)
    planar = {"A": [1, 0], "B": [0, 1], "C": [1, 1],
              "Ap": [2, 0], "Bp": [0, 3], "Cp": [t, t]}
    spec = {
        "version": "Q107/1", "base_dimension": 2, "parameters": ["t"],
        "domain": conjunction({"op": "!=", "lhs": t, "rhs": 0},
                              {"op": "!=", "lhs": t, "rhs": "6/5"}),
        "premises": {name: point(*_transform_point(xy, chart)) for name, xy in planar.items()},
        "ambient_constants": {"T": point(_literal(offset[0]), _literal(offset[1]), 1),
                              "H": {"sort": "Plane", "coefficients": [0, 0, 1, 0]}},
        "guard_vocabulary": {},
        "policy": {"constructors": ["lift", "join3", "perpendicular3", "meet_line_line3",
                                    "join_plane", "restrict_plane"],
                   "max_depth": 5, "max_branches": 1},
        "claim": {"binders": [{"name": "axis", "sort": "Line"}],
                  "predicate": conjunction(
                      side_intersection_incidence("axis", "A", "B", "Ap", "Bp"),
                      side_intersection_incidence("axis", "A", "C", "Ap", "Cp"),
                      side_intersection_incidence("axis", "B", "C", "Bp", "Cp"))}}
    seed = lambda name: Term("premise", (), name)
    lifted = []
    for name, image in (("A", "Ap"), ("B", "Bp"), ("C", "Cp")):
        vertical = Term("perpendicular3", (Term("lift", (seed(name),)), seed("H")))
        ray = Term("join3", (seed("T"), Term("lift", (seed(image),))))
        lifted.append(Term("meet_line_line3", (vertical, ray)))
    spatial_plane = Term("join_plane", tuple(lifted))
    axis = Term("restrict_plane", (spatial_plane,))
    cover = [{"guard": {"cells": [[]]}, "dag": serialize_dag({"axis": axis})}]
    return spec, cover


def paraboloid_request(lifted=True):
    t = parameter("t")
    policy = ({"constructors": ["paraboloid", "project_xz"], "max_depth": 2, "max_branches": 2}
              if lifted else {"constructors": ["midpoint", "affine"], "affine_weights": ["1/3", 2],
                              "max_depth": 4, "max_branches": 2})
    return {"version": "Q107/1", "base_dimension": 2, "parameters": ["t"], "domain": True,
            "premises": {"P": point(t, 0), "O": point(0, 0), "E": point(1, 0)},
            "guard_vocabulary": {}, "policy": policy,
            "claim": {"binders": [{"name": "X", "sort": "Point"}],
                      "predicate": conjunction(equal(["coord", "X", 0], t),
                                                equal(["coord", "X", 1], ["square", t]))}}


def power_axis_request(chart=None, depth=3):
    t = parameter("t")
    expected = [["*", 2, t], 2, ["-", 2, ["square", t]]]
    return {
        "version": "Q107/1", "base_dimension": 2, "parameters": ["t"], "domain": True,
        "metric": _transported_metric(chart),
        "premises": {"C1": {"sort": "Circle", "center": _transform_point([0, 0], chart), "radius_squared": 1},
                     "C2": {"sort": "Circle", "center": _transform_point([t, 1], chart), "radius_squared": 4}},
        "guard_vocabulary": {},
        "policy": {"constructors": ["power_plane", "meet_plane_plane", "project_line_base"],
                   "max_depth": depth, "max_branches": 1},
        "claim": {"binders": [{"name": "axis", "sort": "Line"}],
                  "predicate": axis_proportional("axis", _transform_line(expected, chart))}}


def support_request(m=2, split=False):
    """Genuine parameter equations; all 2m axioms have a common model.

    The target forces each returned first coordinate to equal a stated product
    and to equal zero. Returning a zero point never bypasses that equation.
    """
    if type(m) is not int or m < 1 or split and m < 2:
        raise ValueError("m must be positive, and split reduction needs m>=2")
    t = parameter("t")
    parameters = ["t"]
    axioms, binders, clauses = {}, [], []
    for j in range(m):
        a, b, name = "a"+str(j), "b"+str(j), "U"+str(j)
        parameters.extend((a, b))
        axioms["A"+str(j)] = equal(parameter(a))
        axioms["B"+str(j)] = equal(parameter(b))
        weight = ["-", 1, t] if split and j < m//2 else t
        binders.append({"name": name, "sort": "Point"})
        clauses.extend((equal(["coord", name, 0], ["*", weight, parameter(a), parameter(b)]),
                        equal(["coord", name, 0]), equal(["coord", name, 1])))
    return {"version": "Q107/1", "base_dimension": 2, "parameters": parameters,
            "domain": equal(["*", t, ["-", t, 1]]) if split else True,
            "premises": {"O": point(0, 0)}, "axioms": axioms,
            "guard_vocabulary": {"zero": equal(t)},
            "policy": {"constructors": [], "max_depth": 0, "max_branches": 2},
            "claim": {"binders": binders, "predicate": conjunction(*clauses)}}


def cubic_request():
    return {"version": "Q107/1", "base_dimension": 2, "parameters": [], "domain": True,
            "premises": {"O": point(0, 0), "L": {"sort": "Line", "coefficients": [0, 1, 0]},
                         "C": {"sort": "Circle", "center": [0, 0], "radius_squared": 2}},
            "ambient_constants": {"T": point(0, 0, 1),
                                  "H": {"sort": "Plane", "coefficients": [0, 0, 1, 0]}},
            "guard_vocabulary": {},
            "policy": {"constructors": ["midpoint", "join", "meet", "line_circle", "circle_circle",
                                        "lift", "paraboloid", "project_base", "project_xz", "join3",
                                        "join_plane", "meet_plane_plane", "meet_line_plane", "midpoint3",
                                        "perpendicular3"], "max_depth": 5, "max_branches": 4},
            "claim": {"binders": [{"name": "X", "sort": "Point"}],
                      "predicate": conjunction(equal(["pow", ["coord", "X", 0], 3], 2),
                                                equal(["coord", "X", 1]))}}


def curved_guard_request():
    t = parameter("t")
    q = ["-", ["square", t], 2]
    spec = reciprocal_request()
    spec["premises"]["M"]["coefficients"][0] = q
    spec["guard_vocabulary"] = {"wall": equal(q)}
    spec["claim"]["predicate"] = conjunction(equal(["coord", "X", 1]),
        {"op": "or", "args": [conjunction(equal(q), equal(["coord", "X", 0])),
            conjunction({"op": "!=", "lhs": q, "rhs": 0}, equal(["*", q, ["coord", "X", 0]], 1))]})
    return spec


def quadratic_request():
    return {"version": "Q107/1", "base_dimension": 2, "parameters": [], "domain": True,
            "premises": {"L": {"sort": "Line", "coefficients": [0, 1, 0]},
                         "C": {"sort": "Circle", "center": [0, 0], "radius_squared": 2}},
            "guard_vocabulary": {},
            "policy": {"constructors": ["line_circle"], "max_depth": 1, "max_branches": 1},
            "claim": {"binders": [{"name": "X", "sort": "Point"}],
                      "predicate": conjunction(equal(["square", ["coord", "X", 0]], 2),
                                                equal(["coord", "X", 1]),
                                                {"op": ">", "lhs": ["coord", "X", 0], "rhs": 0})}}


def make_nearfield_plane():
    """Generate an explicit incidence table; its validity is checked exhaustively."""
    def add(x, y):
        return (x % 3 + y % 3) % 3 + 3 * ((x // 3 + y // 3) % 3)
    def multiply(x, y):
        a, b, c, d = x % 3, x // 3, y % 3, y // 3
        return (a*c + 2*b*d) % 3 + 3 * ((a*d+b*c) % 3)
    def near_multiply(x, y):
        return multiply(x, y) if y in {0, 1, 2, 3, 6} else multiply(multiply(multiply(x, x), x), y)
    lines = [[9*x+add(near_multiply(x, m), b) for x in range(9)] + [81+m]
             for m in range(9) for b in range(9)]
    lines += [[9*a+y for y in range(9)] + [90] for a in range(9)]
    lines += [list(range(81, 91))]
    return {"sorts": {"point": list(range(91)), "line": list(range(91))},
            "relations": {"I": {"sorts": ["point", "line"],
                                "tuples": [[p, l] for l, points in enumerate(lines) for p in points]}}}


def make_desargues_countermodel_spec():
    def col(a, b, c):
        return ["exists", "l", "line", ["and", ["incidence", a, "l"],
                ["incidence", b, "l"], ["incidence", c, "l"]]]
    def different(*names):
        return [["not", ["eq", a, b]] for a, b in combinations(names, 2)]
    def meet(p, a, b, aa, bb):
        return ["and", col(p, a, b), col(p, aa, bb),
                ["not", col(a, b, aa)], ["not", col(a, b, bb)]]
    names = ["O", "A", "B", "C", "Ap", "Bp", "Cp", "P", "Q", "R"]
    return {"mode": "incidence_countermodel",
            "geometry": {"point_sort": "point", "line_sort": "line", "incidence_relation": "I"},
            "variables": {name: "point" for name in names},
            "premises": ["and", *different("O", "A", "B", "C", "Ap", "Bp", "Cp"),
                ["not", col("A", "B", "C")], ["not", col("Ap", "Bp", "Cp")],
                col("O", "A", "Ap"), col("O", "B", "Bp"), col("O", "C", "Cp"),
                meet("P", "A", "B", "Ap", "Bp"), meet("Q", "A", "C", "Ap", "Cp"),
                meet("R", "B", "C", "Bp", "Cp"), *different("P", "Q", "R")],
            "conclusion": col("P", "Q", "R")}


def countermodel_assignment():
    return {"O": 0, "A": 61, "B": 19, "C": 24, "Ap": 17, "Bp": 76, "Cp": 41,
            "P": 27, "Q": 30, "R": 20}


def incidence_countermodel():
    return make_desargues_countermodel_spec(), make_nearfield_plane(), countermodel_assignment()


def rename_request(data, names):
    """Bijectively rename the supplied declaration names and their references.

    This fixture helper uses mappings of variable/reference names only; it must
    not be used to rename schema keys, constructor labels, or numeric literals.
    """
    if len(set(names.values())) != len(names):
        raise ValueError("renaming must be injective")
    if isinstance(data, dict):
        return {names.get(k, k): rename_request(v, names) for k, v in data.items()}
    if isinstance(data, list):
        return [rename_request(v, names) for v in data]
    return names.get(data, data) if isinstance(data, str) else data


def catalogue():
    from depth_probe import request as depth_request, planar_cover
    desargues, cover = desargues_request()
    leak, leak_cover = leakage_control()
    incidence, model, assignment = incidence_countermodel()
    return [
        {"name": "reciprocal_guarded", "method": "synthesis", "input": reciprocal_request(), "expected": "PROVED"},
        {"name": "reciprocal_single", "method": "synthesis", "input": reciprocal_request(1), "expected": "OBSTRUCTED"},
        {"name": "guard_nonseparation", "method": "synthesis", "input": reciprocal_request(guards=False), "expected": "OBSTRUCTED"},
        {"name": "conclusion_guard_rejection", "method": "leakage-control", "input": leak, "cover": leak_cover,
         "expected": "REJECTED_GUARD_LEAKAGE"},
        {"name": "spatial_desargues", "method": "supplied-DAG-audit", "input": desargues, "cover": cover, "expected": "PROVED"},
        {"name": "paraboloid_graph", "method": "synthesis", "input": paraboloid_request(), "expected": "PROVED"},
        {"name": "affine_graph_obstruction", "method": "synthesis", "input": paraboloid_request(False), "expected": "OBSTRUCTED"},
        {"name": "planar_graph_depth_two", "method": "synthesis", "input": depth_request(depth=2), "expected": "NO_COVER_WITHIN_BUDGET"},
        {"name": "planar_graph_depth_eight", "method": "supplied-DAG-audit", "input": depth_request(depth=8),
         "cover": planar_cover(), "expected": "PROVED"},
        {"name": "power_axis", "method": "synthesis", "input": power_axis_request(), "expected": "PROVED"},
        {"name": "power_axis_depth_two", "method": "synthesis", "input": power_axis_request(depth=2), "expected": "NO_COVER_WITHIN_BUDGET"},
        {"name": "guarded_supports", "method": "synthesis", "input": support_request(2), "expected": "PROVED"},
        {"name": "strict_branch_supports", "method": "synthesis", "input": support_request(2, True), "expected": "PROVED"},
        {"name": "persistent_cubic", "method": "synthesis", "input": cubic_request(), "expected": "OBSTRUCTED"},
        {"name": "curved_guard_wall", "method": "synthesis", "input": curved_guard_request(), "expected": "PROVED"},
        {"name": "quadratic_root", "method": "synthesis", "input": quadratic_request(), "expected": "PROVED"},
        {"name": "incidence_countermodel", "method": "finite-countermodel-audit", "input": incidence,
         "model": model, "assignment": assignment, "expected": "COUNTERMODEL"},
    ]


def run_probe(probe):
    import checker
    import engine
    method, spec = probe["method"], probe["input"]
    if method == "synthesis":
        certificate = engine.solve(spec)
    elif method in ("supplied-DAG-audit", "leakage-control"):
        certificate = engine.audit(spec, probe["cover"])
    elif method == "finite-countermodel-audit":
        certificate = engine.countermodel(spec, probe["model"], probe["assignment"])
    else:
        raise ValueError("unknown probe method")
    if certificate["status"] != probe["expected"]:
        raise AssertionError((probe["name"], certificate))
    if method == "leakage-control":
        if checker.verify(certificate) is not True:
            raise AssertionError("independent checker did not verify the leakage rejection receipt")
        candidate = {"version": "Q107-certificate/1", "status": "PROVED", "input": spec,
                     "cover": probe["cover"], "supports": {}}
        try:
            checker.verify(candidate)
        except ValueError:
            verification = "rejected-as-required"
        else:
            raise AssertionError("independent checker accepted a conclusion-dependent guard")
    else:
        if checker.verify(certificate) is not True:
            raise AssertionError("independent verification did not succeed")
        verification = "verified"
    summary = {"name": probe["name"], "method": method, "status": certificate["status"],
               "independent_check": verification}
    if certificate["status"] == "PROVED":
        summary["branches"] = len(certificate["cover"])
        summary["global_minimal_supports"] = certificate["supports"]["global"]["minimal"]
        summary["branch_minimal_supports"] = [b["minimal"] for b in certificate["supports"]["branches"]]
    return certificate, summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", help="write complete requests and certificates to this directory")
    parser.add_argument("--only", action="append", help="run a named catalogue entry; repeat to select several")
    args = parser.parse_args(argv)
    rows = catalogue()
    if args.only:
        known = {row["name"] for row in rows}
        if set(args.only) - known:
            parser.error("unknown probe name")
        rows = [row for row in rows if row["name"] in args.only]
    destination = Path(args.output_dir) if args.output_dir else None
    if destination:
        destination.mkdir(parents=True, exist_ok=True)
    results = []
    for row in rows:
        certificate, summary = run_probe(row)
        results.append(summary)
        if destination:
            (destination / (row["name"] + ".request.json")).write_text(json.dumps(row["input"], indent=2)+"\n")
            (destination / (row["name"] + ".certificate.json")).write_text(json.dumps(certificate, indent=2)+"\n")
            if "cover" in row:
                (destination / (row["name"] + ".candidate.json")).write_text(json.dumps(row["cover"], indent=2)+"\n")
        print(json.dumps(summary, sort_keys=True), flush=True)
    if destination:
        (destination / "results.json").write_text(json.dumps(results, indent=2)+"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
